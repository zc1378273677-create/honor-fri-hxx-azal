"""Synthetic DNF5 policy, BLS files, RPM rows and sealed GRUB simulator only."""
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from hfl import audit, bls, fedora, probe, repair, retention, stable
from hfl.changes import StableChoice
from hfl.selection import SelectionError
from hfl.tests import test_fresh, test_startup
from hfl.tests.test_entries import BLOB, MID, K, NEXT
from hfl.tests.test_grub_menu import MenuHost, block, BASE
from hfl.tests.test_initramfs import TOOLS
from hfl.tests.test_repair import session


MARK, BACK, DROP, STOCK = 'mark-stable', 'rollback-stable', 'unpin-stable', 'boot-stock'


def request(action, running=K, target=K, confirm=lambda *_: True):
    with session() as channel:
        return repair.converse(channel, action, running, target, confirm)


def synthetic(disk):
    h = disk.h
    test_startup.resumed(disk)
    real = fedora._run
    disk.policy = retention.POLICY
    disk.effective = h.enterContext(patch.object(retention, '_effective'))
    disk.mod = {}
    for v in h.packages:
        modules = []
        for name in retention.PACKAGES[2:]:
            p = h.modules / v / 'kernel' / (name + '.ko.xz')
            p.parent.mkdir(exist_ok=True)
            p.write_bytes(BLOB)
            modules.append(p)
        disk.mod[v] = modules

    def tool(*args, **kw):
        if args[0] != '/usr/bin/rpm':
            return real(*args, **kw)
        assert args[1:3] == ('-q', '--qf')
        release = args[-1].removeprefix('kernel-modules-extra-')
        names = retention.PACKAGES[2:] if 'FILENAMES' in args[3] else retention.PACKAGES
        assert args[4:] == tuple(f'{name}-{release}' for name in names)
        digest = sha256(BLOB).hexdigest()
        if names == retention.PACKAGES:
            return [f'{n}-{release}\t0\t{digest}' for n in names]
        return [f'{n}\t/lib/modules/{release}/kernel/{n}.ko.xz\t{digest}' for n in names]
    h.enterContext(patch.object(fedora, '_run', side_effect=tool))
    return disk


def update_legacy(disk, *, damaged=False):
    """Emulate the *result* of an update. Never run the legacy plugin."""
    h = disk.h
    raw = (h.bls / f'{MID}-{NEXT}.conf').read_bytes()
    entry, = audit._renderings(raw, NEXT, '0.5.0', h.profile)
    (h.bls / f'honor-050-{MID}-{NEXT}.conf').write_bytes(entry)
    (h.boot / f'honor-050-{NEXT}.cpio').write_bytes(b'broken' if damaged else BLOB)
    h.env.write_bytes(block(BASE.replace(K, NEXT)))
    fedora.os.uname.return_value.release = NEXT


@unittest.skipUnless(all(Path(t).is_file() for t in TOOLS), 'requires Fedora archive tools')
class StableTest(unittest.TestCase):
    def setUp(self):
        self.disk = MenuHost()
        self.h = self.disk.h
        self.addCleanup(self.h.doCleanups)
        synthetic(self.disk)
        self.policy = self.disk.policy
        self.before = self.h.snapshot()
        self.approve = Mock(return_value=True)

    def protected(self):
        self.assertEqual(request(MARK, confirm=self.approve), 'applied')
        self.assertEqual(self.h.snapshot(), self.before | {self.policy: self.policy.read_bytes()})
        return self.policy.read_bytes()

    def test_trial_confirmed_not_inferred_exact_rules_no_sensitive_fields_or_second_write(self):
        raw = self.protected()
        scope = self.approve.call_args.args[1]
        self.assertIn('HFL 0.6.0', scope.describe(MARK)[1])
        self.assertNotIn(MID.encode(), raw)
        self.assertNotIn(NEXT.encode(), raw)
        self.assertNotIn(b'*', raw)
        self.assertNotIn(b'installonly_limit', raw)
        self.assertEqual(raw.count(K.encode()), 6)
        self.assertEqual(self.policy.stat().st_mode & 0o777, 0o644)
        self.assertEqual(request(MARK, confirm=self.approve), 'unchanged')
        self.approve.assert_called_once()
        self.assertEqual(self.disk.execute(self.approve), 'pinned')
        self.assertFalse(self.disk.edits)
        self.assertEqual(request(DROP), 'applied')
        self.assertEqual(self.h.snapshot(), self.before)

    def test_legacy_update_bad_new_repair_and_sleep_fail_still_recovers_previous_exact_id(self):
        policy = self.protected()
        self.assertEqual(request('restore'), 'applied')
        self.assertEqual(probe.hook(), '0.5.0')
        self.assertEqual(request('replace'), 'pinned')
        update_legacy(self.disk, damaged=True)
        self.disk.counts.update(fail='1', success='0')
        before = self.h.snapshot()
        self.assertEqual(request(BACK, NEXT, K, self.approve), 'applied')
        self.assertEqual(self.approve.call_args.args[1], StableChoice(BACK, NEXT, K, 'HONOR 0.5.0', True))
        self.assertEqual(self.h.snapshot(), before | {self.h.env: block(BASE)})
        self.assertEqual(request(BACK, NEXT, K), 'unchanged')
        self.assertEqual(request(STOCK, NEXT, NEXT), 'applied')
        self.assertEqual(self.h.env.read_bytes(), block(test_startup.STOCK.replace(K, NEXT)))
        self.assertEqual(self.policy.read_bytes(), policy)

    def test_manual_old_boot_with_new_default_and_parked_plugin(self):
        self.protected()
        self.h.env.write_bytes(block(test_startup.STOCK.replace(K, NEXT)))
        self.assertEqual(request(BACK), 'applied')
        self.assertEqual(self.h.env.read_bytes(), block(BASE))
        self.assertEqual(request('restore'), 'applied')

    def test_two_confirmations_keep_both_and_previous_can_be_selected(self):
        self.protected()
        self.assertEqual(request('restore'), 'applied')
        update_legacy(self.disk)
        self.assertEqual(request(MARK, NEXT, NEXT, self.approve), 'applied')
        self.assertEqual(self.approve.call_args.args[1].kept, K)
        self.assertEqual([v.release for v in retention.read()[1]], [NEXT, K])
        self.assertEqual(request(BACK, NEXT, K), 'applied')
        self.assertEqual(self.h.env.read_bytes(), block(BASE))
        self.assertEqual(request(DROP, NEXT, NEXT), 'applied')
        self.assertEqual([v.release for v in retention.read()[1]], [K])
        self.assertEqual(request(BACK, NEXT, NEXT), 'pin_missing')

    def test_damaged_previous_pair_module_or_rescue_never_promoted(self):
        self.protected()
        self.h.env.write_bytes(block(test_startup.STOCK.replace(K, NEXT)))
        for path in [self.h.image, self.disk.trial.entry, self.disk.trial.archive, self.disk.trial.backup,
                     self.h.boot / f'initramfs-{K}.img', self.h.boot / f'vmlinuz-0-rescue-{MID}',
                     *self.disk.mod[K]]:
            with self.subTest(path=path.name):
                original = path.read_bytes()
                path.write_bytes(b'broken')
                before = self.h.snapshot()
                self.assertNotIn(request(BACK, confirm=self.approve), ('applied', 'unchanged'))
                self.assertEqual(self.h.snapshot(), before)
                path.write_bytes(original)
        self.approve.assert_called_once()

    def test_sleep_or_grub_conflict_or_no_record_no_confirmation(self):
        self.assertEqual(request(BACK, K, NEXT, self.approve), 'pin_missing')
        self.disk.counts['success'] = '0'
        self.assertEqual(request(MARK, confirm=self.approve), 'not_tested')
        self.disk.counts.update(success='1', fail='1')
        self.assertEqual(request(MARK, confirm=self.approve), 'not_tested')
        self.disk.counts['fail'] = '0'
        self.h.host['log'] = None
        self.assertEqual(request(MARK, confirm=self.approve), 'not_tested')
        test_startup.resumed(self.disk)
        for change in (BASE + 'menu_auto_hide=1\n', BASE + 'next_entry=x\n', BASE.replace('honor-050-', '').replace(K, '0-rescue')):
            self.h.env.write_bytes(block(change))
            self.assertNotIn(request(MARK, confirm=self.approve), ('applied', 'unchanged'))
        self.approve.assert_not_called()
        self.assertFalse(self.policy.exists())

    def test_cancel_and_digest_races_leave_no_config(self):
        self.assertEqual(request(MARK, confirm=lambda *_: False), 'cancelled')
        self.assertEqual(self.h.snapshot(), self.before)
        def race(*_):
            p = self.disk.mod[K][0]
            p.write_bytes(p.read_bytes())
            return True
        self.assertEqual(request(MARK, confirm=race), 'failed')
        self.assertFalse(self.disk.edits)
        self.assertEqual(self.h.snapshot(), self.before)

    def test_effective_policy_or_grub_failure_rolls_back_both_resources(self):
        self.h.env.write_bytes(block(test_startup.STOCK))
        before = self.h.snapshot()
        self.disk.effective.side_effect = [None, SelectionError('masked')]
        self.assertEqual(request(MARK), 'failed')
        self.assertEqual(self.h.snapshot(), before)
        self.assertFalse(self.disk.edits)
        self.disk.effective.side_effect = None
        self.disk.tamper = True
        self.assertEqual(request(MARK), 'failed')
        self.assertEqual(self.h.snapshot(), before)
        self.disk.tamper = False
        self.assertEqual(request(MARK), 'applied')
        self.assertEqual(self.h.env.read_bytes(), block(BASE))

    def test_after_exchange_label_error_restores_env_and_protection(self):
        self.h.env.write_bytes(block(test_startup.STOCK))
        before, inode = self.h.snapshot(), self.h.env.stat().st_ino
        def fail(path):
            if path == self.h.env and path.read_bytes() != before[path]:
                raise OSError('synthetic label')
        self.disk.trial.verify.side_effect = fail
        self.assertEqual(request(MARK), 'failed')
        self.assertEqual(self.h.env.stat().st_ino, inode)
        self.assertEqual(self.h.snapshot(), before)

    def test_foreign_dropin_link_external_edit_and_changed_fingerprint(self):
        self.policy.symlink_to(self.h.image)
        self.assertEqual(request(MARK), 'pin_policy')
        self.policy.unlink()
        self.policy.write_bytes(b'[main]\nexcludepkgs=unrelated\n')
        self.assertEqual(request(MARK), 'pin_policy')
        self.assertEqual(request(DROP), 'pin_policy')
        self.policy.unlink()
        self.protected()
        record, = retention.read()[1]
        self.policy.write_bytes(retention.render((retention.Record(K, record.family, 'f' * 64),)))
        self.assertEqual(request(BACK), 'pin_changed')
        self.assertEqual(request(MARK), 'pin_changed')
        def tamper(*_):
            self.policy.write_bytes(b'private')
            return True
        self.assertEqual(request(DROP, confirm=tamper), 'failed')
        self.assertEqual(self.policy.read_bytes(), b'private')

    def test_independent_install_old_pair_survives_new_archive_loss_and_manual_old_boot(self):
        # Simulate a clean standalone install, not an in-place trial. Remove
        # only fixture files from the synthetic private tree before the test.
        self.assertEqual(request('restore'), 'applied')
        t = self.disk.trial
        for p in (t.entry, t.archive, self.h.hook):
            p.unlink()
        self.h.env.write_bytes(block(test_startup.STOCK))
        self.assertEqual(request('update'), 'applied')
        self.assertEqual(request(MARK), 'applied')
        protected = {p: (p.read_bytes(), p.stat().st_ino) for p in
                     (self.h.image, self.h.conf, self.h.boot / f'vmlinuz-{K}', self.h.boot / f'initramfs-{K}.img')}
        original = self.h.env.read_bytes()
        self.h.env.write_bytes(block(test_startup.STOCK.replace(K, NEXT)))
        self.assertEqual(request('update', K, NEXT), 'applied')
        new = self.h.boot / bls.archive_name(NEXT)
        new.unlink()
        fedora.os.uname.return_value.release = NEXT
        self.assertEqual(request('remove', NEXT, K), 'pinned')
        self.assertEqual(request(BACK, NEXT, K), 'applied')
        self.assertEqual(self.h.env.read_bytes(), original)
        for path, (raw, ino) in protected.items():
            self.assertEqual((path.read_bytes(), path.stat().st_ino), (raw, ino))
        self.assertFalse(new.exists())

    def test_replacing_existing_rules_rolls_back_original_inode_and_order(self):
        first = self.protected()
        inode = self.policy.stat().st_ino
        self.assertEqual(request('restore'), 'applied')
        update_legacy(self.disk)
        self.h.env.write_bytes(block(test_startup.STOCK.replace(K, NEXT)))
        before = self.h.snapshot()
        self.disk.tamper = True
        self.assertEqual(request(MARK, NEXT, NEXT), 'failed')
        self.assertEqual(self.policy.stat().st_ino, inode)
        self.assertEqual(self.policy.read_bytes(), first)
        self.assertEqual(self.h.snapshot(), before)

    def test_third_confirmation_identifies_exact_retiring_release_and_can_cancel(self):
        self.protected()
        initial, = retention.read()[1]
        older = retention.Record('7.3.9-300.fc45.x86_64', 'hfl', '1'*64)
        self.policy.write_bytes(retention.render((initial, older)))
        self.assertEqual(request('restore'), 'applied')
        update_legacy(self.disk)
        before = self.h.snapshot()
        reject = Mock(return_value=False)
        self.assertEqual(request(MARK, NEXT, NEXT, reject), 'cancelled')
        scope = reject.call_args.args[1]
        self.assertEqual((scope.kept, scope.retired), (K, older.release))
        self.assertIn('解除保护：' + older.release, scope.describe(MARK)[1])
        self.assertEqual(self.h.snapshot(), before)
        self.assertEqual(request(MARK, NEXT, NEXT), 'applied')
        self.assertEqual([r.release for r in retention.read()[1]], [NEXT, K])
        self.assertEqual(self.h.snapshot().keys(), before.keys())

    def test_recorded_stable_is_not_a_license_to_overwrite_another_dropin(self):
        retention.VENDOR.write_bytes(b'[main]\n')
        self.assertEqual(request(MARK), 'pin_policy')
        self.assertFalse(self.policy.exists())
        self.assertEqual(retention.VENDOR.read_bytes(), b'[main]\n')

    def test_scope_strict_and_no_auto_rollback_without_confirmation(self):
        with self.assertRaises(ValueError):
            repair._validate(MARK, K, NEXT)
        fields = asdict(StableChoice(BACK, NEXT, K, 'HFL', True))
        for changes in (dict(target=NEXT), dict(kept=K), dict(kind='private'), dict(change_default=1), dict(id='x')):
            with self.assertRaises(ValueError):
                repair._prompt(dict(scope=fields | changes, nonce='0'*32, step=BACK), BACK, NEXT, K, None)
        self.approve.assert_not_called()


@unittest.skipUnless(all(Path(t).is_file() for t in TOOLS), 'requires Fedora archive tools')
class NativeTest(unittest.TestCase):
    def test_fresh_pair_parameter_receipts_protected_until_explicit_release(self):
        disk = test_fresh.Workstation(hidden=False)
        h = disk.h
        self.addCleanup(h.doCleanups)
        self.assertEqual(request('install'), 'applied')
        synthetic(disk)
        h.enterContext(patch.object(fedora, '_verify_label'))
        installed = h.snapshot()
        self.assertEqual(request(MARK), 'applied')
        self.assertEqual(h.env.read_bytes(), block(test_fresh.BASE.replace('saved_entry=', 'saved_entry=hfl-')))
        self.assertEqual(request(STOCK), 'applied')
        self.assertEqual(request('uninstall-all'), 'pinned')
        self.assertEqual(request(DROP), 'applied')
        self.assertEqual(h.snapshot(), installed)


class PolicyTest(unittest.TestCase):
    def test_ui_ignores_non_standard_policy_files_without_opening_them(self):
        from stat import S_IFIFO, S_IFREG
        with patch.object(retention, 'POLICY') as policy, patch.object(retention.menu, 'read_file') as read:
            for mode, links in ((S_IFIFO | 0o644, 1), (S_IFREG | 0o666, 1), (S_IFREG | 0o644, 2)):
                policy.lstat.return_value = Mock(st_uid=0, st_mode=mode, st_nlink=links)
                self.assertIsNone(retention.observe())
            read.assert_not_called()

    def test_only_full_canonical_machine_independent_rules_are_accepted(self):
        row = retention.Record(K, 'honor-050', 'd' * 64)
        raw = retention.render((row,))
        self.assertEqual(retention._parse(raw), (row,))
        for bad in (raw.replace(b'kernel-', b'kernel*-', 1), raw + b'excludepkgs=kernel*\n',
                    raw.replace(b'\n[main]', b'\n[repo]'), raw.replace(b'7.3.10', b'7.3.11', 1)):
            with self.assertRaises(ValueError):
                retention._parse(bad)
        with self.assertRaises(ValueError):
            retention.render((row, row))
        with self.assertRaises(ValueError):
            retention.Record(K + '\nexclude=*', 'hfl', 'f'*64)

    def test_bypassed_dnf_settings_and_ignored_dropin_fail_closed(self):
        from types import SimpleNamespace
        row = retention.Record(K, 'hfl', 'd'*64)
        values = dict(installroot='/', protect_running_kernel=True, disable_excludes=(),
                      installonly_limit=3, excludepkgs=row.packages)
        lib = Mock()
        base = lib.base.Base.return_value
        with patch.dict('sys.modules', {'libdnf5': lib}):
            base.get_config.return_value = SimpleNamespace(**values)
            retention._effective((row,))
            for change in (dict(protect_running_kernel=False), dict(disable_excludes=['main']),
                           dict(installonly_limit=2), dict(excludepkgs=row.packages[:-1]), dict(installroot='/other')):
                base.get_config.return_value = SimpleNamespace(**(values | change))
                with self.assertRaises(SelectionError):
                    retention._effective((row,))
            base.setup.assert_not_called()
