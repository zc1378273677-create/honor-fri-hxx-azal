import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cleanup as c
import persist as p
from test_cleanup import MID, NEXT, stock

NEW = '7.3.11-300.fc45.x86_64'
BLOB = b'fixture'
SOURCE = b'plugin'


class Persistent(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.boot = self.root / 'boot'
        self.bls = self.boot / 'loader/entries'
        self.bls.mkdir(parents=True)
        self.hook = self.root / '99-honor-fri.install'
        self.enterContext(patch.multiple(p, BOOT=self.boot, BLS=self.bls, HOOK=self.hook,
                                        OWNER=os.getuid(), CPIO=p.sha(BLOB), TABLES=self.root,
                                        MODULES=self.root / 'modules', STOCK=p.sha(b'stock')))
        self.enterContext(patch.object(p, 'run', side_effect=self.run_fake))
        self.enterContext(patch.object(p, 'check_target'))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        (self.root / 'DSDT').write_bytes(b'stock')
        (self.bls / (MID + '-0-rescue.conf')).write_text('title Fedora rescue\n')
        (self.bls / (MID + '-' + c.K9 + '.conf')).write_bytes(stock(c.K9))
        old = c.PROFILES['0.4.2']
        (self.bls / old.entry(MID).name).write_bytes(stock(c.K9).replace(
            b'\nversion ', b' [HONOR 0.4.2 TDX TEST]\nversion ').replace(
            b'initrd /', ('initrd /' + old.image + ' /').encode()).replace(
            b'options ', ('options ' + c.TDX + ' ').encode()))
        (self.boot / old.image).write_bytes(BLOB)
        for n in ('vmlinuz-' + c.K9, 'initramfs-' + c.K9 + '.img'):
            (self.boot / n).write_bytes(b'fallback')
        self.pending = []
        self.fail = False
        self.fedora(NEXT)

    def fedora(self, k):
        source = p.targets(MID, k)[0]
        source.write_bytes(stock(k))
        self.default = source.stem
        for n in ('vmlinuz-' + k, 'initramfs-' + k + '.img'):
            (self.boot / n).write_bytes(b'kernel')

    def run_fake(self, tool, *args):
        if tool == '/usr/bin/grub2-editenv':
            if args == ('-', 'list'):
                return ['saved_entry=' + self.default, *self.pending]
            self.assertEqual(args[:2], ('-', 'set'))
            self.default = args[2].split('=', 1)[1]
        elif tool == '/usr/bin/grubby':
            if args == ('--info=DEFAULT',):
                if self.fail and self.default.startswith(p.TAG):
                    return []
                return [f'id="{self.default}"']
            return [f'id="{q.stem}"' for q in p.menu()]
        elif tool == '/usr/bin/restorecon':
            self.assertTrue(Path(args[0]).is_relative_to(self.root))
        else:
            self.fail_unexpected(tool)
        return []

    def fail_unexpected(self, tool):
        raise AssertionError(tool)

    def test_preview_upgrade_repeat_remove(self):
        initial = p.menu()
        p.add(MID, NEXT, BLOB, SOURCE, preview=True)
        self.assertEqual(initial, p.menu())
        self.assertFalse(self.hook.exists())
        p.add(MID, NEXT, BLOB, SOURCE)
        self.assertEqual(self.hook.stat().st_mode & 0o777, 0o755)
        self.fedora(NEW)
        p.add(MID, NEW, BLOB)
        p.add(MID, NEW, BLOB)
        src, image, entry = p.targets(MID, NEW)
        self.assertEqual(self.default, entry.stem)
        self.assertEqual(src.read_bytes(), stock(NEW))
        self.assertEqual(image.read_bytes(), BLOB)
        self.assertTrue(c.profile_matches(c.managed([NEW])['0.4.3:' + NEW],
                                          c.fields(stock(NEW)), c.fields(entry.read_bytes())))
        self.assertNotIn(b'gpio', entry.read_bytes())
        self.assertNotIn(b'ec_no_wakeup', entry.read_bytes())
        old, old_image, old_entry = p.targets(MID, NEXT)
        self.assertTrue(old.is_relative_to(self.root))
        old.unlink()  # simulate Fedora removing its own BLS first
        with patch.object(p.os, 'uname', return_value=type('U', (), {'release': NEW})):
            p.remove_kernel(MID, NEXT)
        self.assertFalse(old_image.exists() or old_entry.exists())
        self.assertTrue(entry.exists() and image.exists())

    def test_failed_default_check_rolls_back(self):
        before = p.menu()
        self.fail = True
        with self.assertRaises(ValueError):
            p.add(MID, NEXT, BLOB, SOURCE)
        self.assertEqual(self.default, MID + '-' + NEXT)
        self.assertEqual(before, p.menu())
        self.assertFalse(self.hook.exists() or p.targets(MID, NEXT)[1].exists())

    def test_pending_and_foreign_default(self):
        self.pending = ['next_entry=other']
        with self.assertRaises(ValueError):
            p.add(MID, NEXT, BLOB)
        self.pending = []
        self.default = MID + '-' + c.K9
        with self.assertRaises(ValueError):
            p.add(MID, NEXT, BLOB)
        self.assertEqual(self.default, MID + '-' + c.K9)

    def test_uninstall_and_tamper(self):
        before = p.menu()
        p.add(MID, NEXT, BLOB, SOURCE)
        with patch.object(p.os, 'uname', return_value=type('U', (), {'release': NEXT})):
            p.uninstall(MID, SOURCE, False)
            image = p.targets(MID, NEXT)[1]
            image.write_bytes(b'foreign')
            with self.assertRaises(ValueError):
                p.uninstall(MID, SOURCE, True)
            self.assertTrue(self.hook.exists())
            image.write_bytes(BLOB)
            p.uninstall(MID, SOURCE, True)
            self.assertEqual(before, p.menu())
            self.assertEqual(self.default, MID + '-' + NEXT)
            self.assertFalse(self.hook.exists() or image.exists())

    def test_conflicts(self):
        for k in ('../other', c.K9, NEW.replace('fc45', 'fc46')):
            with self.assertRaises(ValueError):
                p.targets(MID, k)
        for opt in ('acpi.ec_no_wakeup=1', c.GPIO18, c.TDX, 'iommu=off'):
            with self.assertRaises(ValueError):
                p.render(stock(NEXT).replace(b'quiet', opt.encode()), NEXT)
        with self.assertRaises(ValueError):
            p.render(stock(NEXT).replace(b'initrd /', b'initrd /extra.cpio /'), NEXT)
        with self.assertRaises(ValueError):
            p.archive(b'other')

    def test_fedora_esp_and_reject_uki(self):
        with patch.dict(os.environ, {'KERNEL_INSTALL_MACHINE_ID': MID, 'KERNEL_INSTALL_LAYOUT': 'other',
                                     'KERNEL_INSTALL_BOOT_ROOT': '/boot/efi'}, clear=True):
            p.check_env(MID)
            for key, val in [('KERNEL_INSTALL_LAYOUT', 'uki'), ('KERNEL_INSTALL_BOOT_ENTRY_TYPE', 'type2'),
                             ('KERNEL_INSTALL_BOOT_ROOT', '/tmp'), ('KERNEL_INSTALL_MACHINE_ID', 'other')]:
                with patch.dict(os.environ, {key: val}), self.assertRaises(ValueError):
                    p.check_env(MID)

    def test_missing_fallback_blocks_deployment(self):
        (self.boot / c.PROFILES['0.4.2'].image).write_bytes(b'changed')
        with self.assertRaises(ValueError):
            p.add(MID, NEXT, BLOB, SOURCE)
        self.assertFalse(self.hook.exists())
