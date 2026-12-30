"""Use the actual transaction and a sealed fd; never execute a system boot or labelling tool."""
import fcntl
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

from hfl import acpi, boot, entries, fedora, initramfs, kernels, matcher, menu, persistence, probe, sources
from hfl import patch as core
from hfl.selection import SelectionError
from hfl.changes import Scope
from hfl.config import ROOT, read_toml
from .test_entries import BLOB, EntryFiles, FIX, K, MID, NEXT
from .test_initramfs import TOOLS, archive
from .test_kernels import kernel_files
from .test_live import host_data


@unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora cpio, dracut and util-linux')
class FedoraTest(EntryFiles):
    def setUp(self):
        super().setUp()
        from hfl import retention
        self.enterContext(patch.multiple(retention, POLICY=self.boot / '90-hfl-stable.conf', VENDOR=self.boot / 'vendor.conf'))
        self.hook = self.boot / 'old-plugin'
        self.defaults = self.boot / 'defaults'
        self.defaults.write_text('GRUB_DEFAULT=saved\nGRUB_ENABLE_BLSCFG=true\n'
                                 'GRUB_CMDLINE_LINUX="rhgb quiet iommu=pt"\n')
        self.cmdline = self.boot / 'cmdline'
        self.cmdline.write_text(read_toml(FIX / 'update.toml')['kernel_cmdline'] + '\n')
        self.modules = self.boot / 'modules'
        self.packages = {}
        for release in (K, NEXT):
            folder = self.modules / release
            folder.mkdir(parents=True)
            self.packages[release] = {}
            for name, data in kernel_files().items():
                (folder / name).write_bytes(data)
                self.packages[release][name] = sha256(data).hexdigest()
                if name in kernels.BOOT_FILES:
                    (self.boot / f'{name}-{release}').write_bytes(data)
            image = archive(self.boot / 'scratch', 'init', f'usr/lib/modules/{release}/test.ko')
            (self.boot / f'initramfs-{release}.img').write_bytes(image)
        (self.boot / f'vmlinuz-0-rescue-{MID}').write_bytes(b'rescue')
        (self.boot / f'initramfs-0-rescue-{MID}.img').write_bytes(b'rescue')
        mid = self.boot / 'machine-id'
        mid.write_text(MID + '\n')
        self.grub = self.boot / 'grub2'
        self.grub.mkdir(mode=0o700)
        self.cfg = self.grub / 'grub.cfg'
        self.cfg.write_text('set default="${saved_entry}"\nblscfg\n')
        self.env = self.grub / 'grubenv'
        self.select(K)
        self.enterContext(patch.multiple(fedora, BOOT=self.boot, MACHINE_ID=mid, DEFAULTS=self.defaults,
                                         LEGACY_HOOKS=(self.hook,), MODULES=self.modules, CMDLINE=self.cmdline))
        self.enterContext(patch.object(fedora, '_require_host'))
        self.enterContext(patch.object(fedora.os, 'uname', return_value=SimpleNamespace(release=K)))
        self.host = host_data(self.profile) | {'platform': matcher.FEDORA_SYSTEM | {'mem_sleep': 's2idle'}}
        self.layout = {'efi_loader': 'GRUB', 'efi_markers': [], 'boot_image_matches_release': True,
                       'bootctl_types': {K: 'pe', NEXT: 'pe'}}
        self.enterContext(patch.object(probe, 'host', return_value=self.host))
        self.cmd = self.enterContext(patch.object(probe, 'read', return_value='iommu=pt'))
        self.enterContext(patch.object(boot, 'observe', return_value=self.layout))
        self.enterContext(patch.object(kernels, 'installed', return_value=self.packages))
        self.build = core.running_archive
        self.archive = self.enterContext(patch.object(core, 'running_archive', return_value=BLOB))
        self.run = Mock(side_effect=self.tool)
        tools = SimpleNamespace(run=self.run, DEVNULL=subprocess.DEVNULL, SubprocessError=subprocess.SubprocessError)
        self.enterContext(patch.object(fedora, 'subprocess', tools))
        self.approve = Mock(return_value=True)
        self.extra_id = ''
        self.on_label = lambda path: None
        self.source_check = Mock()

    def select(self, release, *, prefix='', extra=''):
        self.env.write_text(f'saved_entry={prefix}{MID}-{release}\n' + extra)

    def apply(self, action='install', release=K):
        return fedora.apply_entry(release, action=action, confirm=self.approve)

    def expected(self, action='install', release=K, *, parameter=None, affected=None):
        return Scope(action, K, release, (release,) if affected is None else affected, 'stock', parameter)

    def tool(self, args, **kwargs):
        command, *params = args
        self.assertTrue(kwargs['check'])
        self.assertEqual(kwargs['cwd'], '/')
        if command in ('/usr/bin/restorecon', '/usr/bin/matchpathcon'):
            path = Path(params[-1])
            if path in (self.defaults, self.cmdline):
                self.assertEqual((command, params[:-1]), ('/usr/bin/matchpathcon', ['-V']))
                self.source_check(path)
                return subprocess.CompletedProcess(args, 0, stdout='')
            self.assertTrue(path.is_relative_to(self.boot) and path.name.startswith('hfl-'))
            self.assertEqual(params[:-1], [] if command.endswith('restorecon') else ['-V'])
            self.labels.append((command, path))
            if command.endswith('matchpathcon'):
                self.on_label(path)
            return subprocess.CompletedProcess(args, 0, stdout='')

        fd, = kwargs['pass_fds']
        self.assertTrue(fcntl.fcntl(fd, fcntl.F_GET_SEALS) & fcntl.F_SEAL_WRITE)
        source = f'/proc/self/fd/{fd}'
        data = Path(source).read_text()
        if command == '/usr/bin/grub2-editenv':
            self.assertEqual(params, [source, 'list'])
            return subprocess.CompletedProcess(args, 0, stdout=data)
        self.assertEqual(command, '/usr/bin/grubby')
        self.assertEqual(params[0], '--env=' + source)
        self.assertIn(params[1], ('--info=DEFAULT', '--info=ALL'))
        saved = data.splitlines()[0].partition('=')[2]
        ids = [saved] if params[1] == '--info=DEFAULT' else [p.stem for p in self.bls.glob('*.conf')]
        text = ''.join(f'args="private"\nid="{key}"\n' for key in ids) + self.extra_id
        return subprocess.CompletedProcess(args, 0, stdout=text)

    def test_install_and_repeat_preserve_selection_and_only_label_new_files(self):
        before = self.env.read_bytes()
        self.assertTrue(self.apply())
        self.archive.assert_called_once_with(self.profile, self.refs, update=False, host=self.host)
        self.assertFalse(self.apply())
        self.approve.assert_called_once_with('install', self.expected())
        self.assertEqual(self.env.read_bytes(), before)
        self.assertEqual(self.labels, [(cmd, path) for path in (self.image, self.conf)
                                       for cmd in ('/usr/bin/restorecon', '/usr/bin/matchpathcon')])

    def test_legacy_hook_or_mask_stops_before_any_boot_tool(self):
        self.hook.write_bytes(b'0.5.0')
        with self.assertRaises(SelectionError):
            self.apply()
        self.hook.unlink()
        self.hook.symlink_to('missing')
        with self.assertRaises(SelectionError):
            self.apply('update', NEXT)
        self.run.assert_not_called()
        self.archive.assert_not_called()
        self.approve.assert_not_called()

    def test_no_implicit_env_creation_or_ambiguous_configuration(self):
        self.env.unlink()
        with self.assertRaises(OSError):
            self.apply()
        self.assertFalse(self.env.exists())
        self.select(K)
        defaults = self.defaults.read_text()
        for extra in ('GRUB_SAVEDEFAULT=true', 'GRUB_SAVEDEFAULT=$value', 'GRUB_DEFAULT=0'):
            self.defaults.write_text(defaults + extra + '\n')
            with self.assertRaises(SelectionError):
                self.apply()
        self.defaults.write_text(defaults)
        standard = self.cfg.read_text()
        for cfg in ('blscfg\n', standard + 'savedefault\n', standard + 'set default=0\n'):
            self.cfg.write_text(cfg)
            with self.assertRaises(SelectionError):
                self.apply()
        self.run.assert_not_called()

    def test_wrong_default_pending_choice_or_grubby_disagreement_never_publish(self):
        for extra in ('next_entry=private', 'saved_entry=private', 'tuned_params=private', 'early_initrd=private'):
            self.select(K, extra=extra + '\n')
            with self.assertRaises(SelectionError) as error:
                self.apply()
            self.assertNotIn('private', str(error.exception))
        self.select(K, prefix='honor-050-')
        with self.assertRaises(SelectionError):
            self.apply()
        self.select(K)
        self.extra_id = 'id="private"\n'
        with self.assertRaises(SelectionError):
            self.apply()
        self.archive.assert_not_called()
        self.assertFalse(self.image.exists())

    def test_remove_only_nonrunning_kernel_under_current_stock_default(self):
        self.select(NEXT)
        self.assertTrue(self.apply('update', NEXT))
        self.archive.assert_called_once_with(self.profile, self.refs, update=True, host=self.host)
        with self.assertRaises(SelectionError):
            self.apply('remove', NEXT)
        self.select(K)
        self.assertTrue(self.apply('remove', NEXT))
        self.assertTrue(self.apply())
        with self.assertRaises(SelectionError):
            self.apply('remove')
        self.assertTrue(self.conf.exists())

    def test_changed_default_even_to_valid_hfl_is_not_rolled_back_by_force(self):
        def switch(path):
            if path == self.conf:
                self.select(K, prefix='hfl-')
        self.on_label = switch
        with self.assertRaisesRegex(SelectionError, '持久默认项变化'):
            self.apply()
        self.assertTrue(self.conf.is_file() and self.image.is_file())
        self.assertTrue(self.env.read_text().startswith('saved_entry=hfl-'))

    def test_label_verification_failure_rolls_back_in_reverse(self):
        def fail(path):
            if path == self.conf:
                raise subprocess.CalledProcessError(1, 'private')
        self.on_label = fail
        before = self.snapshot()
        with self.assertRaises(SelectionError) as error:
            self.apply()
        self.assertNotIn('private', str(error.exception))
        self.assertEqual(self.snapshot(), before)

    def test_policy_is_rechecked_before_publication(self):
        self.approve.return_value = False
        with self.assertRaisesRegex(menu.MenuError, '未获'):
            self.apply()
        self.assertFalse(self.image.exists())

        def change(action, scope):
            self.select(K, extra='next_entry=private\n')
            return True
        self.approve.side_effect = change
        with self.assertRaises(SelectionError):
            self.apply()
        self.assertFalse(self.image.exists())
        self.assertFalse(self.labels)

    def test_consent_cannot_override_machine_platform_or_loader_conflicts(self):
        for obj, key, value in ((self.host['machine'], 'cpu_model', 'different'),
                                (self.host['firmware'], 'bios_version', 'new'),
                                (self.host['platform'], 'secure_boot', True),
                                (self.host['platform'], 'lockdown', 'integrity'),
                                (self.layout, 'efi_markers', ['StubInfo']),
                                (self.layout, 'boot_image_matches_release', None),
                                (self.layout['bootctl_types'], K, 'uki')):
            with self.subTest(key=key), patch.dict(obj, {key: value}), self.assertRaises(SelectionError):
                self.apply()
        self.archive.assert_not_called()
        self.approve.assert_not_called()
        self.assertFalse(self.labels)

    def test_update_checks_both_releases_not_just_the_running_kernel(self):
        self.select(NEXT)
        for version in (NEXT, K):
            with self.subTest(version=version):
                manifest = self.packages.pop(version)
                with self.assertRaisesRegex(SelectionError, 'kernel-core'):
                    self.apply('update', NEXT)
                self.packages[version] = manifest
                with patch.dict(manifest, {'System.map': '0' * 64}), self.assertRaises(SelectionError):
                    self.apply('update', NEXT)
                image = self.boot / f'initramfs-{version}.img'
                data = image.read_bytes()
                other = K if version == NEXT else NEXT
                image.write_bytes((self.boot / f'initramfs-{other}.img').read_bytes())
                with self.assertRaisesRegex(initramfs.ImageError, '其他内核'):
                    self.apply('update', NEXT)
                image.write_bytes(data)
        self.archive.assert_not_called()
        self.approve.assert_not_called()

    def test_mismatched_or_newer_persistent_sources_do_not_mutate_files(self):
        original = self.defaults.read_text()
        cmd = self.cmdline.read_text()
        for extra in ('GRUB_CMDLINE_LINUX_DEFAULT=iommu=pt', 'GRUB_CMDLINE_LINUX_DEFAULT=$private',
                      'GRUB_CMDLINE_LINUX_DEFAULT="initrd=/private"'):
            self.defaults.write_text(original + extra + '\n')
            self.cmdline.write_text(cmd)
            with self.assertRaises(sources.SourceError) as error:
                self.apply()
            self.assertNotIn('private', str(error.exception))
        self.defaults.write_text(original)
        self.cmdline.write_text(cmd.replace('11111111', '00000000'))
        with self.assertRaisesRegex(sources.SourceError, '不一致'):
            self.apply()
        self.cmdline.write_text(cmd)
        stamp = self.cmdline.stat().st_mtime_ns + 2_000_000_000
        os.utime(self.defaults, ns=(stamp, stamp))
        before = self.snapshot()
        with self.assertRaisesRegex(sources.SourceError, '较新'):
            self.apply()
        self.assertEqual(self.snapshot(), before)
        self.archive.assert_not_called()
        self.approve.assert_not_called()

    def test_missing_rescue_image_or_late_changes_stop_before_publication(self):
        recovery = self.boot / f'initramfs-0-rescue-{MID}.img'
        recovery.unlink()
        with self.assertRaises(OSError):
            self.apply()
        self.approve.assert_not_called()
        recovery.write_bytes(b'restored')
        for path in (self.cmdline, self.boot / f'initramfs-{K}.img', self.modules / K / 'vmlinuz', recovery):
            def change(action, scope):
                replacement = self.boot / 'replacement'
                replacement.write_bytes(path.read_bytes())
                replacement.replace(path)
                return True
            self.approve.side_effect = change
            with self.subTest(path=path.name), self.assertRaisesRegex(SelectionError, '文件发生变化'):
                self.apply()
        self.assertFalse(self.image.exists())
        self.assertFalse(self.labels)

    @unittest.skipUnless((ROOT.parent / 'acpi-dump/dsdt.dat').is_file(), 'requires historical dump')
    def test_update_uses_one_firmware_read_and_never_publishes_real_aml(self):
        tables, dsdt = acpi.read_tables(ROOT.parent / 'acpi-dump', dump=True)

        def build(*args, **kwargs):
            archive_bytes = self.build(*args, **kwargs)
            self.assertEqual(sha256(archive_bytes).hexdigest(), core.H56_CPIO_SHA256)
            return BLOB  # Replace the validated candidate before any publication.

        self.select(NEXT)
        self.archive.side_effect = build
        with patch.object(acpi, 'read_tables', return_value=(tables, dsdt)) as read:
            self.assertTrue(self.apply('update', NEXT))
        read.assert_called_once_with(Path('/sys/firmware/acpi/tables'))
        self.approve.assert_called_once_with('update', self.expected('update', NEXT))
        self.assertEqual((self.boot / f'hfl-{NEXT}.cpio').read_bytes(), BLOB)
        self.assertIn(f'/hfl-{NEXT}.cpio', (self.bls / f'hfl-{MID}-{NEXT}.conf').read_text())

    def fresh(self):
        self.cmd.return_value = 'quiet'
        self.host['args'] = []
        self.defaults.write_text("# kept\nGRUB_ENABLE_BLSCFG=true\nGRUB_DEFAULT=saved\n"
                                 "GRUB_CMDLINE_LINUX='rhgb  quiet'  \nGRUB_CMDLINE_LINUX_DEFAULT=\"\"\n")
        self.defaults.chmod(0o640)
        self.cmdline.write_text(read_toml(FIX / 'install.toml')['kernel_cmdline'])
        self.cmdline.chmod(0o600)
        (self.bls / f'{MID}-{K}.conf').write_bytes((FIX / 'fedora-45.conf').read_bytes())
        return self.snapshot()

    def test_fresh_install_repeat_and_uninstall_preserve_fallback_and_exact_source_bytes(self):
        before = self.fresh()
        self.assertTrue(self.apply())
        scope = self.expected(parameter='add-iommu-pt')
        self.assertEqual(self.approve.call_args_list, [call('install', scope), call('add-iommu-pt', scope)])
        self.assertEqual(self.defaults.read_bytes(), before[self.defaults].replace(b"quiet'", b"quiet iommu=pt'"))
        self.assertEqual(self.cmdline.read_bytes(), before[self.cmdline] + b' iommu=pt')
        self.assertLessEqual(self.defaults.stat().st_mtime_ns, self.cmdline.stat().st_mtime_ns)
        for path, mode in ((self.defaults, 0o640), (self.cmdline, 0o600)):
            self.assertEqual(path.stat().st_mode & 0o777, mode)
            mark = os.getxattr(path, persistence.MARK)
            self.assertRegex(mark, rb'^1:[0-9a-f]{64}:[0-9a-f]{64}$')
        self.assertEqual(os.getxattr(self.defaults, persistence.MARK), os.getxattr(self.cmdline, persistence.MARK))
        self.assertEqual(self.conf.read_bytes().count(b'iommu=pt'), 1)
        self.assertIn(b'quiet iommu=pt $tuned_params', self.conf.read_bytes())
        for path in before.keys() - {self.defaults, self.cmdline}:
            self.assertEqual(path.read_bytes(), before[path])
        self.assertFalse(self.apply())
        self.assertEqual(self.approve.call_count, 2)
        self.assertTrue(self.apply('uninstall'))
        scope = self.expected('uninstall', parameter='revert-iommu-pt')
        self.assertEqual(self.approve.call_args_list[-2:], [call('uninstall', scope), call('revert-iommu-pt', scope)])
        self.assertFalse(self.apply('uninstall'))
        self.assertEqual(self.snapshot(), before)
        for path in (self.defaults, self.cmdline):
            self.assertNotIn(persistence.MARK, os.listxattr(path))

    def test_existing_user_parameter_never_claimed_or_removed(self):
        before = self.snapshot()
        identity = [(p.stat().st_ino, p.stat().st_ctime_ns) for p in (self.defaults, self.cmdline)]
        self.assertTrue(self.apply())
        self.assertTrue(self.apply('uninstall'))
        self.source_check.assert_not_called()
        self.assertEqual(self.approve.call_args_list, [call('install', self.expected()),
                                                      call('uninstall', self.expected('uninstall'))])
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(identity, [(p.stat().st_ino, p.stat().st_ctime_ns) for p in (self.defaults, self.cmdline)])

    def test_reject_system_change_separately_from_pair_confirmation(self):
        before = self.fresh()
        self.approve.side_effect = lambda operation, scope: operation != 'add-iommu-pt'
        with self.assertRaisesRegex(sources.SourceError, '单独确认'):
            self.apply()
        self.assertEqual(self.snapshot(), before)
        self.approve.side_effect = None
        self.assertTrue(self.apply())
        installed = self.snapshot()
        self.approve.side_effect = lambda operation, scope: operation != 'revert-iommu-pt'
        with self.assertRaisesRegex(sources.SourceError, '单独确认'):
            self.apply('uninstall')
        self.assertEqual(self.snapshot(), installed)

    def test_failed_label_after_persistence_restores_original_inodes_and_both_files(self):
        before = self.fresh()
        old = [p.stat().st_ino for p in (self.defaults, self.cmdline)]

        def fail(path):
            if path == self.conf:
                self.assertIn('iommu=pt', self.cmdline.read_text())
                raise subprocess.CalledProcessError(1, 'mock')

        self.on_label = fail
        with self.assertRaises(SelectionError):
            self.apply()
        self.assertEqual(old, [p.stat().st_ino for p in (self.defaults, self.cmdline)])
        self.assertEqual(self.snapshot(), before)

    def test_second_exchange_failure_rolls_back_first_and_publishes_nothing(self):
        before = self.fresh()
        exchange = persistence._exchange

        def fail(path, temp):
            if path == self.defaults:
                raise OSError('test')
            exchange(path, temp)

        with patch.object(persistence, '_exchange', side_effect=fail), self.assertRaises(OSError):
            self.apply()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.labels)

    def test_uninstall_refuses_config_drift_or_one_missing_marker(self):
        self.fresh()
        self.apply()
        mark = os.getxattr(self.cmdline, persistence.MARK)
        os.removexattr(self.cmdline, persistence.MARK)
        with self.assertRaisesRegex(sources.SourceError, '归属'):
            self.apply('uninstall')
        os.setxattr(self.cmdline, persistence.MARK, mark)
        self.cmdline.write_bytes(self.cmdline.read_bytes() + b' private')
        changed = self.snapshot()
        with self.assertRaisesRegex(sources.SourceError, '归属') as error:
            self.apply('uninstall')
        self.assertNotIn('private', str(error.exception))
        self.assertEqual(self.snapshot(), changed)

    def test_update_requires_real_inheritance_and_preserves_global_option_until_last_pair(self):
        self.fresh()
        self.apply()
        self.select(NEXT)
        stock = self.bls / f'{MID}-{NEXT}.conf'
        inherited = stock.read_bytes()
        stock.write_bytes(inherited.replace(b' iommu=pt', b''))
        with self.assertRaises(sources.SourceError):
            self.apply('update', NEXT)
        stock.write_bytes(inherited)
        self.assertTrue(self.apply('update', NEXT))
        self.select(K)
        with self.assertRaisesRegex(SelectionError, '其他 HFL'):
            self.apply('uninstall')
        self.assertTrue(self.apply('remove', NEXT))
        self.assertIn('iommu=pt', self.cmdline.read_text())
        self.assertTrue(self.apply('uninstall'))
        self.assertNotIn('iommu=pt', self.cmdline.read_text())
        self.assertEqual(stock.read_bytes(), inherited)

    def test_per_kernel_wake_fix_persists_only_missing_sources_and_keeps_original_on_uninstall(self):
        self.fresh()
        path = self.bls / f'{MID}-{K}.conf'
        self.defaults.write_text('GRUB_DEFAULT=saved\nGRUB_ENABLE_BLSCFG=true\nGRUB_CMDLINE_LINUX="rhgb quiet"\n')
        self.cmdline.write_text(self.cmdline.read_text() + '\n')
        self.host['args'] = ['iommu=pt']
        self.cmd.return_value = 'quiet iommu=pt'
        for suffix in (b' iommu=pt', b' iommu=pt $tuned_params', b' $tuned_params iommu=pt'):
            path.write_bytes((FIX / 'fedora-45.conf').read_bytes().replace(b' $tuned_params', suffix))
            before = self.snapshot()
            with self.subTest(suffix=suffix):
                self.assertTrue(self.apply())
                self.assertFalse(self.apply())
                self.assertEqual(path.read_bytes(), before[path])
                self.assertIn(b'quiet' + suffix + b'\n', self.conf.read_bytes())
                for p in (self.defaults, self.cmdline, self.conf):
                    self.assertEqual(p.read_bytes().count(b'iommu=pt'), 1)
                self.assertTrue(self.apply('uninstall'))
                self.assertEqual(self.snapshot(), before)

    def test_incomplete_sources_or_stale_bls_cannot_claim_existing_option(self):
        self.fresh()
        self.defaults.write_text(self.defaults.read_text().replace('rhgb  quiet', 'rhgb quiet iommu=pt'))
        self.cmdline.touch()
        with self.assertRaises(sources.SourceError):
            self.apply()
        self.fresh()
        self.apply()
        stock = self.bls / f'{MID}-{K}.conf'
        stock.write_bytes(stock.read_bytes() + b'# external change\n')
        before = self.snapshot()
        with self.assertRaises(sources.SourceError):
            self.apply('uninstall')
        self.assertEqual(self.snapshot(), before)

    def test_failed_last_pair_removal_restores_pair_and_parameter_receipts(self):
        self.fresh()
        self.apply()
        before = self.snapshot()
        marks = {p: os.getxattr(p, persistence.MARK) for p in (self.defaults, self.cmdline)}
        discard = entries._discard

        def fail(path, data):
            if path == self.image:
                self.assertNotIn(b'iommu=pt', self.cmdline.read_bytes())
                raise OSError('test')
            discard(path, data)

        with patch.object(entries, '_discard', side_effect=fail), self.assertRaises(OSError):
            self.apply('uninstall')
        self.assertEqual(before, self.snapshot())
        for path, mark in marks.items():
            self.assertEqual(os.getxattr(path, persistence.MARK), mark)
        self.assertTrue(self.apply('uninstall'))

    def test_persistence_requires_supported_files_and_both_receipts_before_swap(self):
        before = self.fresh()
        with patch.object(persistence.os, 'setxattr', side_effect=OSError('no xattrs')), self.assertRaises(OSError):
            self.apply()
        self.assertEqual(before, self.snapshot())
        os.setxattr(self.cmdline, 'user.private', b'do not remove')
        with self.assertRaisesRegex(sources.SourceError, '扩展属性'):
            self.apply()
        self.assertEqual(os.getxattr(self.cmdline, 'user.private'), b'do not remove')
        self.assertEqual(before, self.snapshot())

    def install_both(self):
        before = self.fresh()
        self.apply()
        self.select(NEXT)
        self.apply('update', NEXT)
        self.select(K)
        self.approve.reset_mock()
        self.archive.reset_mock()
        return before

    def test_all_uninstall_confirms_exact_set_once_and_never_removes_kernel_or_legacy_files(self):
        before = self.install_both()
        removed = []
        discard = entries._discard

        def track(path, data):
            removed.append(path.suffix)
            discard(path, data)

        with patch.object(entries, '_discard', side_effect=track):
            self.assertTrue(self.apply('uninstall-all'))
        self.assertEqual(removed, ['.conf', '.conf', '.cpio', '.cpio'])
        scope = self.expected('uninstall-all', parameter='revert-iommu-pt', affected=(K, NEXT))
        self.assertEqual(self.approve.call_args_list, [call('uninstall-all', scope), call('revert-iommu-pt', scope)])
        self.archive.assert_called_once()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.apply('uninstall-all'))

    def test_all_uninstall_checks_every_pair_orphan_and_reference_before_consent(self):
        self.install_both()
        for path, data in [(self.bls / f'hfl-{MID}-{NEXT}.conf', b'changed'),
                           (self.boot / f'hfl-{NEXT}.cpio', b'changed'),
                           (self.boot / 'hfl-7.3.8-300.fc45.x86_64.cpio', b'orphan'),
                           (self.bls / 'foreign.conf', f'initrd /hfl-{NEXT}.cpio'.encode())]:
            original = path.read_bytes() if path.exists() else None
            path.write_bytes(data)
            before = self.snapshot()
            with self.subTest(name=path.name), self.assertRaises(menu.MenuError):
                self.apply('uninstall-all')
            self.assertEqual(self.snapshot(), before)
            if original is None:
                path.unlink()
            else:
                path.write_bytes(original)
        self.approve.assert_not_called()

    def test_all_uninstall_late_archive_error_restores_earlier_pairs_before_bls(self):
        self.install_both()
        before = self.snapshot()
        discard = entries._discard
        restored = []

        def fail(path, data):
            if path.name == f'hfl-{NEXT}.cpio':
                self.assertFalse(self.image.exists())
                self.assertFalse(any(self.bls.glob('hfl-*.conf')))
                raise OSError('test')
            discard(path, data)

        self.on_label = lambda path: restored.append(path.suffix)
        with patch.object(entries, '_discard', side_effect=fail), self.assertRaises(OSError):
            self.apply('uninstall-all')
        self.assertEqual(restored, ['.cpio', '.conf', '.conf'])
        self.assertEqual(self.snapshot(), before)
        self.assertTrue(self.apply('uninstall-all'))

    def test_locked_inspection_has_no_publish_stage_or_reusable_approval(self):
        before = self.fresh()
        with (patch.object(persistence, '_stage', side_effect=AssertionError('staging')),
              patch.object(entries, '_publish', side_effect=AssertionError('publishing')),
              patch.object(entries, '_discard', side_effect=AssertionError('discarding'))):
            scope = fedora.inspect_entry(K, action='install')
            self.assertEqual(scope, self.expected(parameter='add-iommu-pt'))
            self.assertEqual(scope.files, 4)
            self.assertEqual(scope.default_release, K)
            self.assertFalse(self.labels)
            self.source_check.assert_not_called()
            self.approve.assert_not_called()
            self.assertEqual(before, self.snapshot())
            text = str(scope) + str(scope.describe('install')) + str(scope.describe('add-iommu-pt'))
            for private in (MID, 'UUID', 'root=', 'private', str(self.boot), BLOB.decode()):
                self.assertNotIn(private, text)
            with self.assertRaises(SelectionError):
                fedora.apply_entry(K, action='install', confirm=scope)
            with self.assertRaises(menu.MenuError):
                fedora.apply_entry(K, action='install', confirm=lambda *_: scope)
        self.assertTrue(self.apply())
        first, second = self.approve.call_args_list
        self.assertIsNot(first.args[1], scope)
        self.assertIs(first.args[1], second.args[1])
        self.assertEqual(first.args[1], scope)
        self.assertEqual(self.archive.call_count, 3)  # inspect, invalid reply, fresh commit

    def test_inspect_empty_and_matching_pairs_have_no_confirmable_changes(self):
        self.assertEqual(fedora.inspect_entry(K, action='uninstall-all').affected, ())
        self.apply()
        self.select(K, prefix='hfl-')
        before = self.snapshot()
        matching = fedora.inspect_entry(K, action='install')
        self.assertEqual(matching.default_kind, 'hfl')
        self.assertEqual(matching.files, 0)
        self.assertIn('无需', matching.outcome)
        with self.assertRaises(ValueError):
            matching.describe('install')
        self.assertEqual(self.snapshot(), before)

    def test_batch_inspection_counts_real_pairs_and_rebuilds_after_change(self):
        self.install_both()
        before = self.snapshot()
        scope = fedora.inspect_entry(K, action='uninstall-all')
        self.assertEqual(scope.files, 6)
        self.assertEqual(scope.affected, (K, NEXT))
        self.assertEqual(scope.parameter_change, 'revert-iommu-pt')
        self.assertEqual(self.snapshot(), before)
        self.approve.assert_not_called()
        self.apply('remove', NEXT)
        self.assertTrue(self.apply('uninstall-all'))
        last = self.approve.call_args.args[1]
        self.assertEqual(last.affected, (K,))
        self.assertEqual(last.files, 4)

    def test_approval_rechecks_same_byte_replacement_and_rpm_before_first_write(self):
        before = self.fresh()
        stock = self.bls / f'{MID}-{K}.conf'
        for change in ('entry', 'rpm'):
            def accept(step, scope):
                if step != 'add-iommu-pt':
                    return True
                if change == 'entry':
                    duplicate = self.boot / 'external'
                    duplicate.write_bytes(stock.read_bytes())
                    duplicate.replace(stock)
                else:
                    self.packages[K]['vmlinuz'] = '0' * 64
                return True

            with self.subTest(change=change), patch.object(persistence, '_stage') as stage:
                with self.assertRaisesRegex(ValueError, '被替换|清单变化'):
                    fedora.apply_entry(K, action='install', confirm=accept)
                stage.assert_not_called()
                self.assertEqual(before, self.snapshot())
