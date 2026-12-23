"""Run as an ordinary user. Only disposable files and fake package/boot managers."""
import contextlib
from dataclasses import replace
from hashlib import sha256
import io
import json
import os
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

import cleanup as c


MID = 'a' * 32
OLD = '7.2.11-300.fc45.x86_64'
NEXT = '7.3.10-300.fc45.x86_64'
LEGACY = ['azal', 'scmd', '0.4.1-pre.1', '0.4.1.5']


def stock(k):
    title = 'Budgie' if k == c.K9 else 'Workstation Edition'
    return (f'title Fedora Linux ({k}) 45 ({title})\nversion {k}\nlinux /vmlinuz-{k}\n'
            f'initrd /initramfs-{k}.img $tuned_initrd\noptions root=UUID={"b"*36} ro '
            'rootflags=subvol=root rhgb quiet iommu=pt $tuned_params\n'
            'grub_users $grub_users\ngrub_arg --unrestricted\ngrub_class fedora\n').encode()


class Boot(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='honor-test-')
        self.addCleanup(temp.cleanup)
        self.boot = Path(temp.name).resolve()
        self.bls = self.boot / 'loader/entries'
        self.bls.mkdir(parents=True)
        self.kernels = [c.K9, c.K8]
        self.env = ['saved_entry=' + MID + '-' + c.K9]
        self.logs = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.logs))
        profiles = {key: replace(p, digest=sha256(p.digest.encode()).hexdigest())
                    for key, p in c.PROFILES.items()}
        self.blobs = {p.image: p.digest.encode() for p in c.PROFILES.values()}
        self.enterContext(patch.multiple(c, BOOT=self.boot, BLS=self.bls, OWNER=os.getuid(), PROFILES=profiles))
        self.enterContext(patch.object(c, 'run', side_effect=self.run_fake))
        self.enterContext(patch.object(c, 'require_stock'))
        self.enterContext(patch.object(c.subprocess, 'run', side_effect=AssertionError('no real DNF')))
        for k in self.kernels:
            self.add_kernel(k)
        self.images('0-rescue-' + MID)
        c.original(MID, '0-rescue').write_text(f'linux /vmlinuz-0-rescue-{MID}\ninitrd /initramfs-0-rescue-{MID}.img\n')
        self.add_profile('0.4.2-pre.1')
        self.add_profile('0.4.2')

    def run_fake(self, tool, *args):
        if tool == '/usr/bin/rpm':
            if args[-1] == 'kernel-core':
                return list(reversed(self.kernels))
            if args == ('-qa',):
                return ['kernel-core-' + k for k in self.kernels]
            self.assertEqual(args[0], '-q')
            return list(args[1:])
        if tool == '/usr/bin/grub2-editenv':
            return self.env
        if tool == '/usr/bin/grubby':
            if args == ('--info=DEFAULT',):
                return [f'id="{MID}-{self.kernels[0]}"']
            return [f'id="{p.stem}"' for p in self.bls.iterdir()]
        if tool == '/usr/bin/restorecon':
            self.assertTrue(Path(args[0]).is_relative_to(self.boot))
            return []
        self.fail('unexpected command: ' + tool)

    def images(self, k):
        for name in ('vmlinuz-' + k, 'initramfs-' + k + '.img'):
            (self.boot / name).write_bytes(b'image')

    def add_kernel(self, k):
        self.images(k)
        c.original(MID, k).write_bytes(stock(k))

    def add_profile(self, key, tdx=None):
        p = c.PROFILES[key]
        if tdx is None:
            tdx = True in p.modes
        raw = stock(p.kernel).decode().replace('\nversion ', f' [{p.title}{" TDX" if tdx else ""} TEST]\nversion ')
        raw = raw.replace('initrd /initramfs-', f'initrd /{p.image} /initramfs-')
        if tdx:
            raw = raw.replace('options root=', 'options initcall_blacklist=tdx_enable root=')
        p.entry(MID).write_text(raw)
        (self.boot / p.image).write_bytes(self.blobs[p.image])

    def state(self):
        return {p: p.read_bytes() if p.is_file() else None for p in self.boot.rglob('*')}

    def maintain(self, profiles=None, kernel=None, restore=None, apply=False):
        args = SimpleNamespace(profiles=profiles, kernel=kernel, restore=restore, apply=apply)
        c.maintain(args, self.kernels, self.kernels[0], MID)

    def backup(self):
        return next(d for d in self.boot.iterdir() if c.BACKUP.fullmatch(d.name))

    def test_current_five_and_read_only(self):
        before = self.state()
        self.maintain()
        self.maintain(['0.4.2-pre.1'])
        self.assertEqual(before, self.state())
        self.assertIn('5 个启动项', self.logs.getvalue())
        self.assertIn('0.4.2 TDX', self.logs.getvalue())
        self.assertNotIn(MID, self.logs.getvalue())
        self.assertNotIn('b'*36, self.logs.getvalue())

    def test_gpio18_isolated_install_and_reversal(self):
        import gpio18 as g
        self.kernels.insert(0, NEXT)
        self.env = ['saved_entry=' + MID + '-' + NEXT]
        self.add_kernel(NEXT)
        before = c.snapshot(MID, self.kernels, NEXT)
        p = c.PROFILES[g.VERSION]
        items = g.plan(before, MID, self.kernels, self.blobs[p.image])
        self.assertEqual(c.snapshot(MID, self.kernels, NEXT), before)
        self.assertEqual(c.fields(items[p.entry(MID)])['options'].split()[:2], [c.TDX, c.GPIO18])
        def fail():
            raise ValueError('postcheck')
        with self.assertRaisesRegex(ValueError, 'postcheck'):
            g.publish(items, fail)
        self.assertEqual(c.snapshot(MID, self.kernels, NEXT), before)
        g.publish(items, lambda: self.assertEqual(c.snapshot(MID, self.kernels, NEXT), before | items))
        with self.assertRaises(ValueError):
            g.plan(before | items, MID, self.kernels, self.blobs[p.image])
        self.maintain([g.VERSION], apply=True)
        self.assertEqual(c.snapshot(MID, self.kernels, NEXT), before)
        self.maintain(restore=self.backup().name, apply=True)
        self.assertEqual(c.snapshot(MID, self.kernels, NEXT), before | items)

    def test_gpio18_refuses_missing_fallback_or_existing_policy(self):
        import gpio18 as g
        self.kernels.insert(0, NEXT)
        self.env = ['saved_entry=' + MID + '-' + NEXT]
        self.add_kernel(NEXT)
        before = c.snapshot(MID, self.kernels, NEXT)
        stock_path = c.original(MID, NEXT)
        blob = self.blobs[c.PROFILES[g.VERSION].image]
        for policy in ('acpi.ec_no_wakeup=1', c.GPIO18, 'gpiolib_acpi.ignore_interrupt=AMDI0030:00@18'):
            bad = before | {stock_path: before[stock_path].replace(b'quiet', b'quiet ' + policy.encode())}
            with self.assertRaises(ValueError):
                g.plan(bad, MID, self.kernels, blob)
        _, missing = c.profile_plan(before, MID, self.kernels, ['0.4.2'])
        with self.assertRaises(ValueError):
            g.plan(missing, MID, self.kernels, blob)

    def test_previous_backup_with_dnf_plan(self):
        for key in LEGACY:
            self.add_profile(key)
        before = self.state()
        self.maintain(LEGACY, apply=True)
        backup = self.backup()
        self.assertEqual(len(list(backup.iterdir())), 7)
        self.assertEqual(len(c.bls_files()), 5)
        (backup/'plan').mkdir()
        (backup/'plan/transaction.json').write_bytes(b'never replay')
        interim = self.state()
        self.maintain(restore=backup.name)
        self.assertEqual(interim, self.state())
        self.maintain(restore=backup.name, apply=True)
        self.assertEqual(before, {p: b for p, b in self.state().items() if not p.is_relative_to(backup)})
        self.assertEqual((backup/'plan/transaction.json').read_bytes(), b'never replay')

    def test_shared_archive_and_dependency_order(self):
        for key in LEGACY[-2:]:
            self.add_profile(key)
        with self.assertRaisesRegex(ValueError, '依赖'):
            self.maintain(['0.4.1-pre.1'], apply=True)
        self.maintain(['0.4.1.5'], apply=True)
        self.assertTrue((self.boot/c.PROFILES['0.4.1.5'].image).exists())
        self.assertEqual(len(list(self.backup().iterdir())), 1)
        self.maintain(restore=self.backup().name, apply=True)
        self.assertTrue(c.PROFILES['0.4.1.5'].entry(MID).exists())

    def test_same_bytes_different_images_and_base_profile(self):
        self.add_profile('0.4.2', False)
        self.maintain(['0.4.2-pre.1'], apply=True)
        self.assertTrue((self.boot/f'honor-042-{c.K9}.cpio').exists())
        self.assertFalse((self.boot/f'honor-042pre1-{c.K8}.cpio').exists())
        with self.assertRaises(ValueError):
            self.maintain(['0.4.2-pre.1'], apply=True)

    def test_rollback_both_directions(self):
        before = self.state()
        with patch.object(c, 'snapshot', side_effect=[c.snapshot(MID, self.kernels, c.K9)]*2 + [ValueError('verify')]):
            with self.assertRaisesRegex(ValueError, 'verify'):
                self.maintain(['0.4.2'], apply=True)
        self.assertEqual(before, {k:v for k,v in self.state().items() if k != self.backup()})
        self.maintain(['0.4.2'], apply=True)
        backup = next(d for d in self.boot.iterdir() if c.BACKUP.fullmatch(d.name) and any(d.iterdir()))
        before = self.state()
        with patch.object(c, 'snapshot', side_effect=[c.snapshot(MID, self.kernels, c.K9)]*2 + [ValueError('verify')]):
            with self.assertRaisesRegex(ValueError, 'verify'):
                self.maintain(restore=backup.name, apply=True)
        self.assertEqual(before, self.state())

    def test_foreign_reference_or_unknown_bls(self):
        (self.bls/'foreign.conf').write_text('initrd /' + c.PROFILES['0.4.2'].image)
        before = self.state()
        with self.assertRaises(ValueError):
            self.maintain(['0.4.2'], apply=True)
        self.assertEqual(before, self.state())

    def test_changed_bls_and_archive(self):
        p = c.PROFILES['0.4.2']
        p.entry(MID).write_bytes(p.entry(MID).read_bytes().replace(b'iommu=pt', b'iommu=off'))
        with self.assertRaisesRegex(ValueError, '不匹配'):
            self.maintain(['0.4.2'], apply=True)
        self.add_profile('0.4.2')
        (self.boot/p.image).write_bytes(b'foreign')
        with self.assertRaisesRegex(ValueError, '归档'):
            self.maintain(['0.4.2'], apply=True)

    def test_pending_or_nonstock_default(self):
        for env in ([*self.env, 'next_entry=test'], ['saved_entry=other']):
            self.env = env
            with self.assertRaisesRegex(ValueError, 'saved_entry'):
                self.maintain(['0.4.2'], apply=True)

    def test_symlinks_hardlinks_and_missing_rescue(self):
        entry = c.PROFILES['0.4.2'].entry(MID)
        (self.boot/'alias').hardlink_to(entry)
        with self.assertRaisesRegex(ValueError, '硬链接'):
            self.maintain(['0.4.2'], apply=True)
        (self.bls/'foreign.conf').symlink_to(entry)
        with self.assertRaisesRegex(ValueError, '符号链接'):
            self.maintain()
        files = {k:v for k,v in self.state().items() if k != c.original(MID, '0-rescue')}
        with self.assertRaisesRegex(ValueError, 'Rescue'):
            c.validate(files, MID, self.kernels)

    def test_restore_refuses_path_escape_tamper_and_collision(self):
        with self.assertRaisesRegex(ValueError, '短名'):
            self.maintain(restore='../backup', apply=True)
        self.maintain(['0.4.2'], apply=True)
        backup = self.backup()
        (backup / c.PROFILES['0.4.2'].image).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, '归档'):
            self.maintain(restore=backup.name, apply=True)
        self.add_profile('0.4.2')
        with self.assertRaisesRegex(ValueError, '已存在'):
            self.maintain(restore=backup.name, apply=True)

    def test_version_order_and_retention(self):
        self.kernels.insert(0, NEXT)
        self.add_kernel(NEXT)
        self.env = [f'saved_entry={MID}-{NEXT}']
        self.assertEqual(c.kernel_versions(), [NEXT, c.K9, c.K8])
        for k in [NEXT, c.K9, '7.3.8', '*', '0-rescue']:
            with self.assertRaisesRegex(ValueError, '保护'):
                self.maintain(kernel=k, apply=True)
        with self.assertRaisesRegex(ValueError, '引用'):
            self.maintain(kernel=c.K8, apply=True)
        with self.assertRaisesRegex(ValueError, '保护'):
            c.kernel_plan({}, MID, self.kernels, c.K8, c.K8)

    def test_kernel_preview_and_transaction_gates(self):
        self.kernels.append(OLD)
        self.add_kernel(OLD)
        before = self.state()
        self.maintain(kernel=OLD)
        self.assertEqual(before, self.state())
        files = c.snapshot(MID, self.kernels, c.K9)
        packages, kept, after = c.kernel_plan(files, MID, self.kernels, c.K9, OLD)
        self.assertEqual(kept, [c.K9, c.K8])
        self.assertEqual(files.keys()-after.keys(), {c.original(MID, OLD)})
        self.assertEqual(len(packages), 5)
        self.assertTrue(all(n.endswith('-' + OLD) for n in packages))
        plan = {'version':'1.0', 'rpms':[dict(action='Remove', nevra=n, reason='User', repo_id='@System') for n in packages]}
        c.check_transaction(plan, packages)
        for bad in [dict(plan, groups=[]), dict(plan, rpms=plan['rpms'][:-1]),
                    dict(plan, rpms=plan['rpms'] + [dict(plan['rpms'][0], nevra='kernel-' + c.K9)])]:
            with self.assertRaises(ValueError):
                c.check_transaction(bad, packages)
        self.simulate_dnf(plan, packages)

    def simulate_dnf(self, plan, packages):
        tempdir = tempfile.TemporaryDirectory
        def store(tool, *args):
            if tool != '/usr/bin/dnf5':
                return self.run_fake(tool, *args)
            self.assertIn('--no-autoremove', args)
            folder = Path(next(v.split('=', 1)[1] for v in args if v.startswith('--store=')))
            self.assertTrue(folder.is_relative_to(self.boot))
            folder.mkdir()
            (folder/'transaction.json').write_text(json.dumps(plan))
        with patch.object(c.tempfile, 'TemporaryDirectory', side_effect=lambda **kw: tempdir(dir=self.boot)), \
                patch.object(c, 'run', side_effect=store), patch.object(c.subprocess, 'run') as replay:
            def stop():
                raise ValueError('menu changed')
            with self.assertRaisesRegex(ValueError, 'menu changed'):
                c.uninstall(packages, stop)
            replay.assert_not_called()
            self.kernels = [c.K9, c.K8]
            c.uninstall(packages, lambda: None)
            replay.assert_called_once()
            self.assertEqual(replay.call_args.args[0][-2], 'replay')
            plan['rpms'].pop()
            with self.assertRaisesRegex(ValueError, 'DNF'):
                c.uninstall(packages, lambda: None)
            replay.assert_called_once()


if __name__ == '__main__':
    unittest.main()
