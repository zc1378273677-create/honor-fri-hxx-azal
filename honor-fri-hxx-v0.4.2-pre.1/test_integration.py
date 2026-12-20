"""Synthetic BLS and temporary directories only. No sudo or firmware needed."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import honor as h
from test_honor import K, ID, RAW


class Profiles(unittest.TestCase):
    def test_base_vs_tdx(self):
        for existing in (False, True):
            src = RAW.replace(b'quiet', b'quiet iommu=pt') if existing else RAW
            base, name, policy = h.render(src, K)
            tdx, other, same = h.render(src, K, True)
            self.assertEqual((name, policy), (other, same))
            self.assertEqual(policy, 'preserved' if existing else 'added')
            self.assertEqual(tdx.count(h.TDX.encode()), 1)
            self.assertEqual(tdx.count(b'iommu=pt'), 1)
            self.assertIn(b'options initcall_blacklist=tdx_enable ', tdx)
            self.assertEqual(tdx.replace(b' TDX TEST]', b' TEST]').replace(
                h.TDX.encode() + b' ', b''), base)
            self.assertTrue(name.startswith('honor-042pre1-'))

    def test_reject_ambiguous_source(self):
        for option in ('initcall_blacklist=foo', 'initcall-blacklist=tdx_enable',
                       'initcall_blacklist', 'initrd=/extra', 'root=/other',
                       'x$tuned_params', 'noinitrd', '--', '"iommu=pt"'):
            for mode in (False, True):
                with self.subTest(option=option, mode=mode), self.assertRaises(ValueError):
                    h.render(RAW.replace(b'quiet', option.encode()), K, mode)
        for raw in (RAW.replace(b'initrd /', b'initrd /extra /'),
                    RAW + b'options quiet\n', h.render(RAW, K)[0]):
            with self.assertRaises(ValueError):
                h.render(raw, K, True)

    def test_platform(self):
        cpu = 'vendor_id\t: AuthenticAMD\n'
        cfg = ['CONFIG_ACPI_TABLE_UPGRADE=y', 'CONFIG_KALLSYMS=y']
        sym = ['000 t tdx_enable']
        h.check_platform(K, cpu, cfg, True, sym)
        h.check_platform(K, cpu, cfg[:1], False)
        for symbols in ([], sym * 2, ['000 T tdx_enable'], ['000 t tdx_enable.extra']):
            with self.assertRaises(ValueError):
                h.check_platform(K, cpu, cfg, True, symbols)
        for k, c, config in [(K, cpu, cfg[:1]), (K, cpu, cfg[1:]),
                             (K, 'vendor_id : GenuineIntel', cfg), ('other', cpu, cfg)]:
            with self.assertRaises(ValueError):
                h.check_platform(k, c, config, True, sym)

    def test_native_evidence(self):
        log = 'Linux version test\nCommand line: ' + h.TDX + '\n'
        self.assertIn('unknown', h.evidence(''))
        self.assertIn('skip=False', h.evidence(log + 'blacklisting initcall tdx_enable'))
        self.assertIn('skip=True', h.evidence(log + 'initcall tdx_enable blacklisted'))
        self.assertIn('errors=1', h.evidence(log + 'virt/tdx: TDX not supported by the host platform'))


class Lifecycle(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.boot = Path(tmp.name).resolve()
        self.folder = self.boot / 'loader/entries'
        self.folder.mkdir(parents=True)
        self.src = self.folder / (ID + '.conf')
        self.src.write_bytes(RAW)
        self.old = self.folder / ('honor-0415-' + ID + '.conf')
        self.old.write_bytes(b'legacy')
        _, _, self.img, self.entry, _, _ = h.paths(self.boot, K, ID)
        for mock in (patch.object(h, 'build', return_value=b'fixture'),
                     patch.object(h, 'ARCHIVE', h.sha(h.cpio(b'fixture')))):
            mock.start()
            self.addCleanup(mock.stop)

    def go(self, action, mode=False, callback=lambda _: None):
        h.change(self.boot, K, ID, b'', action, lambda _: None, callback, mode)

    def test_both_modes_and_legacy(self):
        for mode in (False, True):
            self.go('preview', mode)
            self.assertEqual(h.installed(self.boot, K, ID), 'absent')
            self.go('install', mode)
            self.assertEqual(h.installed(self.boot, K, ID), ('TDX' if mode else 'base') + ' (matched)')
            with self.assertRaises(ValueError):
                self.go('install', not mode)
            self.go('remove')
            self.assertEqual(h.installed(self.boot, K, ID), 'absent')
            self.assertEqual(self.src.read_bytes(), RAW)
            self.assertEqual(self.old.read_bytes(), b'legacy')

    def test_foreign_reference(self):
        self.go('install', True)
        self.old.write_text('initrd /' + self.img.name)
        with self.assertRaises(ValueError):
            self.go('remove')
        self.assertTrue(self.entry.exists() and self.img.exists())

    def test_tampered_image(self):
        self.go('install', True)
        self.img.write_bytes(b'foreign')
        self.assertIn('modified', h.installed(self.boot, K, ID))
        with self.assertRaises(ValueError):
            self.go('remove')
        self.assertTrue(self.entry.exists())

    def test_symlink(self):
        self.entry.symlink_to(self.src)
        for action in ('install', 'remove'):
            with self.assertRaises(ValueError):
                self.go(action)
        self.assertEqual(self.src.read_bytes(), RAW)

    def test_tdx_rollback(self):
        def reject(name):
            self.assertEqual(name, self.entry.stem)
            raise ValueError('manager failed')
        with self.assertRaisesRegex(ValueError, 'manager failed'):
            self.go('install', True, reject)
        self.assertFalse(self.entry.exists() or self.img.exists())

    def test_changed_source(self):
        self.go('install', True)
        self.src.write_bytes(RAW.replace(b'quiet', b'rhgb'))
        with self.assertRaises(ValueError):
            self.go('remove')
        self.assertTrue(self.entry.exists() and self.img.exists())
