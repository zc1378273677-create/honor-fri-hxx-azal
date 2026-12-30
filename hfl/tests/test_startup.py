"""Daily boot preference: both trial IDs and standalone installs, no host GRUB access."""
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from hfl import acpi, probe, repair
from hfl import patch as core
from hfl.changes import DefaultChoice
from hfl.tests import test_fresh, test_grub_menu, test_live
from hfl.tests.test_entries import BLOB, K, MID, NEXT
from hfl.tests.test_grub_menu import BASE, block
from hfl.tests.test_initramfs import TOOLS
from hfl.tests.test_repair import session


STOCK = BASE.replace('honor-050-', '')
HFL = 'prefer-hfl'
FACTORY = 'prefer-stock'


def resumed(host):
    h = host.h
    h.host.update(test_live.host_data(h.profile, overlay=True))
    host.counts = {'success': '1', 'fail': '0'}
    h.cmd.side_effect = lambda path: (host.counts[Path(path).name] if path.startswith('/sys/power/suspend_stats/')
                                      else 'iommu=pt')


def choose(action, confirm):
    with session() as channel:
        return repair.converse(channel, action, K, K, confirm)


@unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
class StartupTest(unittest.TestCase):
    def setUp(self):
        self.approve = Mock(return_value=True)

    def trial(self):
        host = test_grub_menu.MenuHost()
        self.addCleanup(host.h.doCleanups)
        resumed(host)
        return host

    def test_existing_hfl_default_requires_no_repromotion_and_roundtrips_by_old_id(self):
        host = self.trial()
        h = host.h
        self.assertEqual(choose(HFL, self.approve), 'unchanged')
        self.approve.assert_not_called()
        self.assertEqual(h.snapshot(), host.before)
        self.assertEqual(choose(FACTORY, self.approve), 'applied')
        self.assertEqual(h.snapshot(), host.before | {h.env: block(STOCK)})
        self.assertEqual(choose(HFL, self.approve), 'applied')
        self.assertEqual(h.snapshot(), host.before)
        self.assertEqual(probe.hook(), 'replaced')
        self.assertEqual(len(host.edits), 2)
        for call, action in zip(self.approve.call_args_list, (FACTORY, HFL), strict=True):
            step, scope = call.args
            self.assertEqual(step, action)
            self.assertEqual(scope, DefaultChoice(action, K, True))
            text = str(scope.describe(step))
            self.assertIn('插件仍暂停', text)
            self.assertNotIn(MID, text)
        self.assertEqual(choose('restore', self.approve), 'applied')
        self.assertEqual(probe.hook(), '0.5.0')
        self.assertEqual(h.env.read_bytes(), block(BASE))
        self.assertEqual(choose(HFL, self.approve), 'platform')

    def test_native_fresh_parameter_receipt_preserved_then_can_uninstall_from_stock(self):
        host = test_fresh.Workstation(hidden=False)
        h = host.h
        self.addCleanup(h.doCleanups)
        self.assertEqual(choose('install', self.approve), 'applied')
        installed = h.snapshot()
        old = h.host.copy()
        self.assertEqual(choose(HFL, self.approve), 'not_tested')
        resumed(host)
        self.assertEqual(choose(HFL, self.approve), 'applied')
        self.assertEqual(self.approve.call_args.args[1], DefaultChoice(HFL, K, False))
        target = test_fresh.BASE.replace('saved_entry=', 'saved_entry=hfl-')
        self.assertEqual(h.snapshot(), installed | {h.env: block(target)})
        h.host.update(old)
        self.assertEqual(choose(FACTORY, self.approve), 'applied')
        self.assertEqual(h.snapshot(), installed)
        self.assertEqual(choose('uninstall-all', self.approve), 'applied')
        self.assertEqual(h.snapshot(), host.before)

    def test_no_sleep_failures_or_unknown_success_cannot_promote(self):
        host = self.trial()
        host.h.env.write_bytes(block(STOCK))
        before = host.h.snapshot()
        for success, fail in [('1', None), ('1', '1'), ('0', '0'), (None, '0')]:
            host.counts.update(success=success, fail=fail)
            self.assertEqual(choose(HFL, self.approve), 'not_tested')
        host.h.host.update(test_live.host_data(host.h.profile))
        host.counts.update(success='1', fail='0')
        self.assertEqual(choose(HFL, self.approve), 'not_tested')
        self.assertEqual(host.h.snapshot(), before)
        self.approve.assert_not_called()
        self.assertFalse(host.edits)

    def test_not_flipping_defaults_on_cancel_or_sleep_failure_during_prompt(self):
        host = self.trial()
        h = host.h
        self.assertEqual(choose(FACTORY, lambda *_: False), 'cancelled')
        self.assertEqual(h.snapshot(), host.before)
        h.env.write_bytes(block(STOCK))
        before = h.snapshot()
        self.assertEqual(choose(HFL, lambda *_: False), 'cancelled')

        def failed(*_):
            host.counts['fail'] = '1'
            return True

        self.assertEqual(choose(HFL, failed), 'failed')
        self.assertEqual(h.snapshot(), before)
        self.assertFalse(host.edits)

    def test_incomplete_or_foreign_trial_is_never_selected(self):
        host = self.trial()
        h = host.h
        for path in (host.trial.parked, host.trial.backup, host.trial.archive, host.trial.entry, h.image,
                     host.trial.stock, h.bls / (MID + '-0-rescue.conf')):
            with self.subTest(file=path.suffix):
                path.write_bytes(b'foreign')
                before = h.snapshot()
                self.assertNotIn(choose(FACTORY, self.approve), ('applied', 'unchanged'))
                self.assertEqual(h.snapshot(), before)
                path.write_bytes(host.before[path])
        self.approve.assert_not_called()
        self.assertFalse(host.edits)

    def test_conflicting_default_hidden_menu_or_boot_arrangements_are_protected(self):
        host = self.trial()
        h = host.h
        for extra in ['menu_auto_hide=1', 'fastboot=1', 'menu_show_once=1', 'menu_show_once_timeout=5',
                      'env_block=private', 'boot_counter=-1', 'next_entry=private', 'tmp_saved_entry=private',
                      'blsdir=private', 'tuned_params=private', 'save_default=true']:
            h.env.write_bytes(block(STOCK + extra + '\n'))
            before = h.snapshot()
            self.assertNotIn(choose(HFL, self.approve), ('applied', 'unchanged'))
            self.assertEqual(h.snapshot(), before)
        h.env.write_bytes(block(STOCK.replace(K, NEXT)))
        self.assertEqual(choose(HFL, self.approve), 'default')
        self.approve.assert_not_called()
        self.assertFalse(host.edits)

    def test_untouched_saved_entry_if_editor_or_environment_changes(self):
        host = self.trial()
        h = host.h
        host.tamper = 'saved_entry'
        self.assertEqual(choose(FACTORY, self.approve), 'failed')
        self.assertEqual(h.snapshot(), host.before)
        host.tamper = ''
        other = block(BASE + 'boot_counter=1\n')

        def race(*_):
            h.env.write_bytes(other)
            return True

        self.assertEqual(choose(FACTORY, race), 'failed')
        self.assertEqual(h.snapshot(), host.before | {h.env: other})
        self.assertEqual(len(host.edits), 1)

    def test_post_exchange_grubby_disagreement_reverts_grubenv_inode(self):
        host = self.trial()
        h = host.h
        origin = h.env.stat().st_ino
        tool = host.tool

        def disagree(args, **kw):
            result = tool(args, **kw)
            if '--info=DEFAULT' in args and h.env.stat().st_ino != origin:
                result.stdout = 'id="other"\n'
            return result

        h.run.side_effect = disagree
        self.assertEqual(choose(FACTORY, self.approve), 'failed')
        self.assertEqual(h.snapshot(), host.before)
        self.assertEqual(h.env.stat().st_ino, origin)
        self.assertEqual(len(host.edits), 1)

    def test_extra_old_version_or_overridden_saved_entry_keeps_recovery(self):
        host = self.trial()
        h = host.h
        for line in ('set saved_entry=private', 'set timeout=0'):
            h.cfg.write_bytes(host.before[h.cfg] + line.encode() + b'\n')
            self.assertIn(choose(FACTORY, self.approve), ('menu_layout', 'grub_selectors'))
        h.cfg.write_bytes(host.before[h.cfg])
        extra = h.boot / f'honor-050-{NEXT}.cpio'
        extra.write_bytes(BLOB)
        self.assertEqual(choose(FACTORY, self.approve), 'legacy')
        self.approve.assert_not_called()
        self.assertEqual(h.snapshot(), host.before | {extra: BLOB})

    @unittest.skipUnless((test_fresh.HISTORY / 'dsdt.dat').is_file(), 'requires historical data')
    def test_full_verified_overlay_in_memory_before_promotion_without_any_aml_output(self):
        host = test_fresh.Workstation(hidden=False)
        h = host.h
        self.addCleanup(h.doCleanups)
        host.check_firmware_in_memory()
        self.assertEqual(choose('install', self.approve), 'applied')
        resumed(host)
        tables, original = acpi.read_tables(test_fresh.HISTORY, dump=True)
        dsdt = core._scmd_azal(original)
        tables['dsdt_oem_revision'] = 4
        for name, raw in (('DSDT', dsdt), ('SSDT26', core.FAN)):
            tables['headers'][name] = acpi.OVERLAY[name]['header']
            tables['sizes'][name] = len(raw)
            tables['sha256'][name] = sha256(raw).hexdigest()
        self.assertEqual(len(tables['sha256']), 28)

        def compare(*args, **kwargs):
            with patch.object(acpi, 'read_tables', return_value=(tables, dsdt)):
                archive = h.build(*args, **kwargs)
                self.assertEqual(sha256(archive).hexdigest(), core.H56_CPIO_SHA256)
            return BLOB

        h.archive.side_effect = compare
        before = h.snapshot()
        ok = tables['sha256']['SSDT23']
        tables['sha256']['SSDT23'] = '0'*64
        self.assertEqual(choose(HFL, self.approve), 'blocked')
        self.assertEqual(h.snapshot(), before)
        tables['sha256']['SSDT23'] = ok
        self.assertEqual(choose(HFL, self.approve), 'applied')
        self.assertEqual(h.image.read_bytes(), BLOB)
        self.assertEqual(set(p for p, raw in h.snapshot().items() if before.get(p) != raw), {h.env})

    def test_protocol_accepts_only_current_version_and_requested_direction(self):
        plan = DefaultChoice(HFL, K, True)
        msg = dict(scope=asdict(plan), step=HFL, nonce='0'*32)
        self.assertEqual(repair._prompt(msg, HFL, K, K, None), plan)
        for change in ({'running': NEXT}, {'action': FACTORY}, {'paused': 1}, {'saved_entry': 'private'}):
            with self.assertRaises(ValueError):
                repair._prompt(msg | {'scope': asdict(plan) | change}, HFL, K, K, None)
        with self.assertRaises(ValueError):
            repair._validate(HFL, K, NEXT)
        with self.assertRaises(ValueError):
            repair._prompt(msg, HFL, K, K, plan)
