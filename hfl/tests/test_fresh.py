"""Fresh Workstation 45: one kernel + Rescue, no legacy files, no bootable output."""
from dataclasses import asdict, replace
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

from hfl import acpi, bls, boot, catalog, fedora, persistence, probe, repair, review
from hfl import patch as core
from hfl.tests import test_fedora, test_live
from hfl.tests.test_entries import K, MID, NEXT, BLOB
from hfl.tests.test_grub_menu import CONFIG, OTHER_OS, MenuHost, block
from hfl.tests.test_initramfs import TOOLS
from hfl.tests.test_repair import session


HISTORY = Path(__file__).resolve().parents[2] / 'acpi-dump'
BASE = f'saved_entry={MID}-{K}\nboot_success=1\nboot_indeterminate=0\n'
HIDE = 'menu_auto_hide=1\n'
ONCE = 'menu_show_once=1\n'


class Workstation:
    """The boot tree is owned by this test. Only the generated digest leaves memory."""
    def __init__(self, *, hidden=True):
        h = self.h = test_fedora.FedoraTest()
        h.setUp()
        h.fresh()
        h.packages.pop(NEXT)
        # Strip all traces of the upgrade test: original and Rescue only.
        for file in h.boot.rglob('*'):
            if file.is_file() and (NEXT in str(file) or file.name.startswith('honor-')):
                file.unlink()
        h.defaults.write_text('GRUB_TIMEOUT=5\nGRUB_DEFAULT=saved\nGRUB_DISABLE_SUBMENU=true\n'
                              'GRUB_TERMINAL_OUTPUT="console"\nGRUB_CMDLINE_LINUX="rhgb quiet"\n'
                              'GRUB_DISABLE_RECOVERY="true"\nGRUB_ENABLE_BLSCFG=true\n')
        h.cmdline.write_bytes(h.cmdline.read_bytes() + b'\n')
        h.cmd.return_value = h.cmdline.read_text().strip()
        h.host['log'] = probe.parse_log([line for line in test_live.STOCK if line != test_live.DOMAIN], 'example')
        h.cfg.write_text(CONFIG)
        h.env.write_bytes(block(BASE + (HIDE if hidden else '')))
        h.env.chmod(0o600)
        h.enterContext(patch.object(boot, 'loader', return_value='GRUB'))
        h.enterContext(patch.object(probe, 'hook', return_value='absent'))
        self.edits, self.tamper, self.built = [], '', []
        self.verify = Mock()
        h.run.side_effect = self.tool
        self.before = h.snapshot()
        assert set(h.bls.iterdir()) == {h.bls / f'{MID}-{K}.conf', h.bls / f'{MID}-0-rescue.conf'}
        assert not any(p.name.startswith(('honor-', 'hfl-')) for p in self.before)
        self.public = test_live.LiveTest()
        self.public.setUp()
        self.public.complete_kernel()['release'] = K

    def collect(self):
        h = self.h
        layout = h.layout | boot.grub_defaults(h.defaults.read_text()) | {
            'etc_kernel_cmdline': boot.source_args(h.cmdline.read_text().strip())}
        return self.public.data | h.host | {'boot': layout, 'patches': catalog.observe([K], h.boot)}

    def tool(self, args, **kwargs):
        if args[0] in ('/usr/bin/grub2-editenv', '/usr/bin/grubby'):
            return MenuHost.tool(self, args, **kwargs)
        if args == ('/usr/bin/matchpathcon', '-V', str(self.h.env)):
            self.verify()
            return subprocess.CompletedProcess(args, 0, stdout='')
        return self.h.tool(args, **kwargs)

    def check_firmware_in_memory(self):
        tables, dsdt = acpi.read_tables(HISTORY, dump=True)
        assert len(tables['sha256']) == 27
        self.tables = tables

        def build(*args, **kwargs):
            # Substitute only the firmware read. Keep the real patcher, but
            # intercept its output BEFORE either the planner or writer sees it.
            with patch.object(acpi, 'read_tables', return_value=(tables, dsdt)) as reading:
                ram = self.h.build(*args, **kwargs)
                reading.assert_called_once_with(Path('/sys/firmware/acpi/tables'))
            digest = sha256(ram).hexdigest()
            assert digest == core.H56_CPIO_SHA256
            self.built.append((len(ram), digest))
            return BLOB
        self.h.archive.side_effect = build

    def execute(self, confirm, action='install'):
        with session() as channel:
            return repair.converse(channel, action, K, K, confirm)

    def installed(self, *, once=True):
        h = self.h
        after = h.snapshot()
        assert after.keys() - self.before.keys() == {h.conf, h.image}
        assert after[h.image] == BLOB
        assert all(after[p] == self.before[p] for p in self.before.keys() - {h.defaults, h.cmdline, h.env})
        assert after[h.env] == (block(BASE + HIDE + ONCE) if once else self.before[h.env])
        assert after[h.defaults].count(b'iommu=pt') == after[h.cmdline].count(b'iommu=pt') == 1
        entry = bls.fields(after[h.conf])
        assert entry['title'].endswith(bls.TITLE) and entry['initrd'].startswith('/' + h.image.name + ' ')
        for word in ('iommu=pt', 'initcall_blacklist=tdx_enable', 'gpiolib_acpi.ignore_wake=AMDI0030:00@18'):
            assert entry['options'].split().count(word) == 1
        assert os.getxattr(h.defaults, persistence.MARK) == os.getxattr(h.cmdline, persistence.MARK)


@unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
class FreshTest(unittest.TestCase):
    def start(self, **kwargs):
        host = Workstation(**kwargs)
        self.addCleanup(host.h.doCleanups)
        return host

    @unittest.skipUnless((HISTORY / 'dsdt.dat').is_file(), 'requires matched historical inputs')
    def test_workstation_default_full_memory_rebuild_and_original_stock_rollback(self):
        w = self.start()
        w.check_firmware_in_memory()
        w.public.data = w.collect()
        report = w.public.assess()
        self.assertEqual(report['environment'], 'stock_candidate')
        self.assertEqual(report['acpi_comparison']['FRI-H56']['historical_stock']['table_status'], 'incomplete')
        self.assertFalse(review.assess(report, 'install').blocked)
        h = w.h
        self.assertFalse(h.image.exists())
        plan = fedora.inspect_entry(K, action='install')
        self.assertTrue(plan.menu_once)
        self.assertEqual(plan.files, 5)
        self.assertEqual(w.before, h.snapshot())
        self.assertFalse(w.edits)
        approve = Mock(return_value=True)
        self.assertEqual(w.execute(approve), 'applied')
        self.assertEqual([c.args[0] for c in approve.call_args_list], ['install', 'add-iommu-pt'])
        for c in approve.call_args_list:
            self.assertEqual(c.args[1], plan)
            self.assertIn('60 秒', plan.describe(c.args[0])[1])
            self.assertNotIn(MID, str(c))
        w.installed()
        after = h.snapshot()
        self.assertEqual(w.execute(approve), 'unchanged')
        self.assertEqual(h.snapshot(), after)
        self.assertEqual(approve.call_count, 2)
        self.assertEqual(w.edits, [('set', 'menu_show_once=1')])
        self.assertEqual(w.execute(approve, 'uninstall-all'), 'grub_menu')
        # Model GRUB consuming the request, then use the existing, explicit
        # menu setting before rollback. The original stock entry remains default.
        h.env.write_bytes(block(BASE + HIDE))
        self.assertEqual(w.execute(approve, repair.GRUB_MENU), 'applied')
        self.assertEqual(w.execute(approve, 'uninstall-all'), 'applied')
        self.assertEqual(h.snapshot(), w.before | {h.env: block(BASE)})
        self.assertEqual(w.execute(approve, repair.GRUB_MENU), 'applied')
        self.assertEqual(h.snapshot(), w.before)
        self.assertTrue(all(size == 71680 for size, _ in w.built))
        self.assertEqual(len(w.built), 4)

    def test_new_machine_id_and_filesystem_uuid_without_tuned_or_any_prior_data(self):
        w = self.start()
        h = w.h
        machine, volume = uuid4().hex, str(uuid4())
        fedora.MACHINE_ID.write_text(machine + '\n')
        for path in tuple(h.boot.iterdir()):
            if MID in path.name:
                path.rename(path.with_name(path.name.replace(MID, machine)))
        old_root = h.cmdline.read_text().split()[0]
        new_root = 'root=UUID=' + volume
        h.cmdline.write_text(h.cmdline.read_text().replace(old_root, new_root))
        h.cmd.return_value = h.cmdline.read_text().strip()
        for path in h.bls.glob('*.conf'):
            text = path.read_text().replace(MID, machine).replace(old_root, new_root)
            text = text.replace(' $tuned_params', '').replace(' $tuned_initrd', '')
            path.write_text(text)
            path.rename(path.with_name(path.name.replace(MID, machine)))
        env = (BASE + HIDE).replace(MID, machine)
        h.env.write_bytes(block(env))
        approve = Mock(return_value=True)
        self.assertEqual(w.execute(approve), 'applied')
        entry = h.bls / f'hfl-{machine}-{K}.conf'
        self.assertTrue(entry.is_file() and not h.conf.exists())
        self.assertIn(new_root, bls.fields(entry.read_bytes())['options'].split())
        self.assertEqual(h.env.read_bytes(), block(env + ONCE))
        self.assertNotIn(volume, str(approve.call_args_list))
        self.assertNotIn(machine, str(approve.call_args_list))

    def test_no_silent_changes_for_an_unknown_stock_layout(self):
        w = self.start()
        h = w.h
        stock = h.bls / f'{MID}-{K}.conf'
        stock.write_bytes(stock.read_bytes().replace(b'rhgb quiet', b'rd.luks.uuid=private rhgb quiet'))
        h.cmdline.write_bytes(h.cmdline.read_bytes().replace(b'rhgb quiet', b'rd.luks.uuid=private rhgb quiet'))
        before = h.snapshot()
        consent = Mock(return_value=True)
        self.assertNotEqual(w.execute(consent), 'applied')
        consent.assert_not_called()
        self.assertEqual(h.snapshot(), before)
        self.assertFalse(w.edits)

    def test_visible_workstation_never_touches_environment(self):
        w = self.start(hidden=False)
        approve = Mock(return_value=True)
        self.assertEqual(w.execute(approve), 'applied')
        self.assertFalse(approve.call_args.args[1].menu_once)
        w.installed(once=False)
        self.assertEqual(w.execute(approve, 'uninstall-all'), 'applied')
        self.assertEqual(w.h.snapshot(), w.before)
        self.assertFalse(w.edits)

    def test_each_cancel_leaves_exact_original_state(self):
        w = self.start()
        for replies in ([False], [True, False]):
            self.assertEqual(w.execute(Mock(side_effect=replies)), 'cancelled')
            self.assertEqual(w.h.snapshot(), w.before)
            self.assertFalse(w.edits)

    def test_refuse_unrecognized_or_occupied_one_shot_and_preserve_fallback(self):
        w = self.start()
        h = w.h
        consent = Mock(return_value=True)
        for extra, status in [('fastboot=1', 'grub_menu'), ('env_block=private', 'grub_menu'),
                              ('blsdir=private', 'grub_menu'), ('menu_show_once=1', 'grub_menu'),
                              ('menu_show_once_timeout=3', 'grub_menu'), ('next_entry=private', 'grub_pending'),
                              ('boot_counter=2', 'grub_counter'), ('tuned_params=private', 'grub_extra')]:
            h.env.write_bytes(block(BASE + HIDE + extra + '\n'))
            before = h.snapshot()
            self.assertEqual(w.execute(consent), status)
            self.assertEqual(h.snapshot(), before)
        h.env.write_bytes(block(BASE + HIDE))
        for cfg in (CONFIG.replace('set timeout=60', 'set timeout=0'), CONFIG + OTHER_OS, CONFIG + 'set timeout=0\n',
                    CONFIG.replace('save_env menu_show_once', 'save_env next_entry'), CONFIG + 'unset menu_show_once\n'):
            h.cfg.write_text(cfg)
            self.assertIn(w.execute(consent), ('menu_layout', 'grub_menu'))
        consent.assert_not_called()
        self.assertFalse(w.edits)

    def test_security_hardware_missing_rescue_and_missing_parameter_file_stop(self):
        w = self.start()
        h = w.h
        consent = Mock(return_value=True)
        for mapping, values, status in ((h.host['platform'], {'secure_boot': True}, 'platform'),
                                        (h.host['platform'], {'lockdown': 'integrity'}, 'platform'),
                                        (h.host['firmware'], {'bios_version': 'other'}, 'hardware'),
                                        (h.layout, {'efi_loader': 'systemd-boot'}, 'loader')):
            with patch.dict(mapping, values):
                self.assertEqual(w.execute(consent), status)
        self.assertEqual(h.snapshot(), w.before)
        h.cmdline.unlink()
        self.assertNotEqual(w.execute(consent), 'applied')
        self.assertFalse(h.cmdline.exists())
        h.cmdline.write_bytes(w.before[h.cmdline])
        (h.bls / f'{MID}-0-rescue.conf').unlink()
        self.assertNotEqual(w.execute(consent), 'applied')
        consent.assert_not_called()
        self.assertFalse(w.edits)

    @unittest.skipUnless((HISTORY / 'dsdt.dat').is_file(), 'requires matched historical inputs')
    def test_same_model_but_one_table_differs_fails_before_consent(self):
        w = self.start()
        w.check_firmware_in_memory()
        w.tables['sha256']['SSDT2'] = '0'*64
        consent = Mock(return_value=True)
        self.assertEqual(w.execute(consent), 'blocked')
        consent.assert_not_called()
        self.assertEqual(w.h.snapshot(), w.before)
        self.assertFalse(w.edits)

    def test_existing_parameter_requires_only_first_confirmation(self):
        w = self.start()
        h = w.h
        h.defaults.write_bytes(h.defaults.read_bytes().replace(b'quiet"', b'quiet iommu=pt"'))
        h.cmdline.write_bytes(h.cmdline.read_bytes().rstrip() + b' iommu=pt\n')
        stock = h.bls / f'{MID}-{K}.conf'
        stock.write_bytes(stock.read_bytes().replace(b'quiet ', b'quiet iommu=pt '))
        h.host['args'] = ['iommu=pt']
        approve = Mock(return_value=True)
        self.assertEqual(w.execute(approve), 'applied')
        approve.assert_called_once()
        scope = approve.call_args.args[1]
        self.assertTrue(scope.menu_once)
        self.assertIsNone(scope.parameter_change)
        self.assertEqual(scope.files, 3)
        self.assertNotIn(persistence.MARK, os.listxattr(h.cmdline))
        self.assertEqual(h.conf.read_bytes().count(b'iommu=pt'), 1)
        self.assertEqual(h.env.read_bytes(), block(BASE + HIDE + ONCE))

    def test_changed_grubenv_during_second_prompt_never_overwritten(self):
        w = self.start()
        changed = block(BASE + HIDE + 'next_entry=private\n')

        def confirm(step, scope):
            if step == 'add-iommu-pt':
                w.h.env.write_bytes(changed)
            return True

        self.assertEqual(w.execute(confirm), 'failed')
        self.assertEqual(w.h.snapshot(), w.before | {w.h.env: changed})
        self.assertFalse(w.edits)

    def test_no_silent_approval_with_secure_boot(self):
        w = self.start()
        w.h.host['platform'] = w.h.host['platform'] | {'secure_boot': True}
        w.public.data = w.collect()
        result = review.assess(w.public.assess(), 'install')
        self.assertIn('Secure Boot', result.blocked[0])

    def test_late_grub_editor_failure_reverts_pair_and_parameters(self):
        w = self.start()
        w.tamper = 'saved_entry'
        self.assertEqual(w.execute(lambda *_: True), 'failed')
        self.assertEqual(w.h.snapshot(), w.before)
        self.assertTrue(w.edits)
        self.assertNotIn(persistence.MARK, os.listxattr(w.h.cmdline))

    def test_post_exchange_label_error_restores_all_original_inodes(self):
        w = self.start()
        h = w.h
        before = {p: p.stat().st_ino for p in w.before}
        w.verify.side_effect = [None, OSError('private')]
        self.assertEqual(w.execute(lambda *_: True), 'failed')
        self.assertEqual(h.snapshot(), w.before)
        self.assertEqual(before, {p: p.stat().st_ino for p in w.before})
        self.assertEqual(w.verify.call_count, 2)

    def test_authorization_cannot_change_single_display_scope(self):
        w = self.start()
        plan = fedora.inspect_entry(K, action='install')
        for change in ({'menu_once': 1}, {'action': 'update'}, {'default_kind': 'hfl'}, {'affected': ()}):
            with self.assertRaises(ValueError):
                replace(plan, **change)
        for change in ({'menu_once': False}, {'menu_once': 1}, {'menu_auto_hide': '1'}):
            msg = dict(scope=asdict(plan) | {'affected': [K]} | change, step='add-iommu-pt', nonce='1'*32)
            with self.assertRaises((ValueError, TypeError)):
                repair._prompt(msg, 'install', K, K, plan)
