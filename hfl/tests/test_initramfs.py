"""Build tiny non-bootable newc fixtures. Never use host images, modules or /boot."""
from contextlib import redirect_stdout
import gzip
from hashlib import sha256
import io
import json
import lzma
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import initramfs, patch as core
from hfl.__main__ import ROOT, main


K = '7.3.10-300.fc45.x86_64'
MODULE = f'usr/lib/modules/{K}/kernel/test.ko.zst'
ACPI = 'kernel/firmware/acpi/private.aml'
EARLY = ('early_cpio', 'kernel/x86/microcode/AuthenticAMD.bin')
DUMP = ROOT.parent / 'acpi-dump'
TOOLS = ('/usr/bin/prlimit', '/usr/bin/cpio', '/usr/lib/dracut/skipcpio')


def archive(root, *names):
    for name in names:
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        if not path.is_symlink() and not path.exists():
            path.write_bytes(b'1\n')
    return subprocess.check_output(['/usr/bin/cpio', '-o', '--quiet', '-H', 'newc'],
                                   cwd=root, input=''.join(n + '\n' for n in names).encode(), timeout=5)


@unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora cpio, dracut and util-linux')
class InitramfsTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / f'initramfs-{K}.img'
        self.early = self.archive(*EARLY)
        self.main = self.archive('init', MODULE)

    def archive(self, *names):
        return archive(self.root, *names)

    def inspect(self, image):
        self.path.write_bytes(image)
        return initramfs.inspect(self.path, K)

    def test_raw_and_compressed_main_with_and_without_early_microcode(self):
        for label, data in [('none', self.main), ('gzip', gzip.compress(self.main)),
                            ('xz', lzma.compress(self.main))]:
            for prefix in (b'', self.early):
                image = prefix + data
                with self.subTest(compression=label, early=bool(prefix)):
                    self.assertEqual(self.inspect(image), {
                        'early_microcode': bool(prefix), 'compression': label, 'module_files': 1,
                        'size': len(image), 'sha256': sha256(image).hexdigest(),
                    })
                    self.assertEqual(self.path.read_bytes(), image)

    @unittest.skipUnless(Path('/usr/bin/zstd').is_file(), 'requires zstd')
    def test_zstd_and_concatenated_frames(self):
        data = subprocess.check_output(['/usr/bin/zstd', '-c'], input=self.main, timeout=5)
        self.assertEqual(self.inspect(self.early + data)['compression'], 'zstd')
        with self.assertRaises(initramfs.ImageError):
            self.inspect(data + data)

    def test_only_regular_nonempty_exact_target_modules_count(self):
        self.assertEqual(self.inspect(self.archive(f'lib/modules/{K}/a.ko'))['module_files'], 1)
        other = MODULE.replace(K, K + '-other')
        link = f'usr/lib/modules/{K}/alias.ko'
        (self.root / link).symlink_to('private')
        for names in [(other,), (MODULE, other), ('extra/' + MODULE,), (MODULE + '.old',),
                      (f'lib/modules/{K}/modules.dep',), (link,)]:
            with self.subTest(names=names), self.assertRaises(initramfs.ImageError):
                self.inspect(self.archive(*names))
        (self.root / MODULE).write_bytes(b'')
        with self.assertRaises(initramfs.ImageError):
            self.inspect(self.archive(MODULE))

    def test_acpi_is_blocked_in_either_segment_even_when_compressed(self):
        for image in (self.archive(*EARLY, ACPI) + self.main, self.archive(MODULE, './' + ACPI),
                      self.early + gzip.compress(self.archive(MODULE, ACPI))):
            with self.assertRaisesRegex(initramfs.ImageError, 'ACPI'):
                self.inspect(image)

    def test_tail_after_first_trailer_is_not_silently_ignored(self):
        extra = self.archive(ACPI)
        for image in (self.main + extra, self.early + self.main + extra, self.early * 2 + self.main,
                      self.early + self.main + b'garbage', self.archive('private') + self.main,
                      gzip.compress(self.main + extra), gzip.compress(self.main) + gzip.compress(extra)):
            with self.assertRaises(initramfs.ImageError):
                self.inspect(image)
        self.assertEqual(self.inspect(self.early + bytes(4096) + self.main + bytes(4096))['module_files'], 1)

    def test_only_one_known_microcode_prefix_can_precede_the_main_archive(self):
        for early in (self.archive('early_cpio'), self.archive(*EARLY, 'other'),
                      self.archive(*EARLY, EARLY[1]), gzip.compress(self.early)):
            with self.assertRaises(initramfs.ImageError):
                self.inspect(early + self.main)
        with self.assertRaises(initramfs.ImageError):
            self.inspect(self.archive(MODULE, *EARLY))

    def test_unknown_nested_opaque_or_incomplete_images(self):
        for image in (b'', b'MZ' + self.main, self.main[:120], self.early, gzip.compress(self.main)[:-8],
                      self.archive('erofs-root.img', MODULE), self.archive('squashfs-root.img', MODULE)):
            with self.assertRaises(initramfs.ImageError):
                self.inspect(image)

    def test_wrong_basename_symlink_and_missing_input(self):
        wrong = self.root / 'other.img'
        wrong.write_bytes(self.main)
        for path in (wrong, self.path):
            with self.assertRaises(initramfs.ImageError):
                initramfs.inspect(path, K)
        self.path.symlink_to(wrong)
        with self.assertRaises(initramfs.ImageError):
            initramfs.inspect(self.path, K)

    def test_tool_failure_timeout_warning_and_size_limit_are_blocking(self):
        for err in (FileNotFoundError(), subprocess.CalledProcessError(1, 'private'),
                    subprocess.TimeoutExpired('private', 1)):
            with patch('subprocess.run', side_effect=err), self.assertRaises(initramfs.ImageError):
                self.inspect(self.main)
        with (patch('subprocess.run', return_value=subprocess.CompletedProcess([], 0, stderr=b'private')),
              self.assertRaises(initramfs.ImageError)):
            self.inspect(self.main)
        with patch.object(initramfs, 'MAX_OUTPUT', 120), self.assertRaises(initramfs.ImageError):
            self.inspect(gzip.compress(self.main))

    @unittest.skipUnless(Path('/usr/bin/lsinitrd').is_file(), 'requires dracut lsinitrd')
    def test_v050_lsinitrd_comparison_on_controlled_fixtures(self):
        for early, has_acpi in [(self.early, False), (self.archive(*EARLY, ACPI), True)]:
            self.path.write_bytes(early + gzip.compress(self.main))
            listing = subprocess.check_output(['/usr/bin/lsinitrd', '-k', K, '--', str(self.path)],
                                              stdin=subprocess.DEVNULL, cwd=self.root, timeout=10,
                                              env={'PATH': '/usr/bin:/usr/sbin', 'LC_ALL': 'C',
                                                   'TMPDIR': str(self.root)})
            self.assertIn(MODULE.encode(), listing)
            self.assertEqual(b'kernel/firmware/acpi/' in listing, has_acpi)

    @unittest.skipUnless((DUMP / 'dsdt.dat').is_file(), 'requires the local historical dump')
    def test_preview_checks_chain_before_build_and_never_exports_listing(self):
        fixtures = ROOT / 'tests/fixtures'
        args = ['preview', '--dump', str(DUMP), '--target', K, '--bls', str(fixtures / 'fedora-45.conf'),
                '--initramfs', str(self.path)]
        sources = ['--sources', str(fixtures / 'install.toml')]
        for extra, image, status in [(sources, self.early + self.main, 0), ([], self.main, 1),
                                     (sources, self.main + self.archive(ACPI), 1)]:
            self.path.write_bytes(image)
            with (redirect_stdout(io.StringIO()) as out, patch('hfl.probe.collect') as collect,
                  patch.object(core, '_h56_archive', wraps=core._h56_archive) as build):
                self.assertEqual(main(args + extra), status)
                collect.assert_not_called()
                self.assertEqual(build.call_count, int(not status))
            report = json.loads(out.getvalue())
            self.assertFalse(report['can_write'])
            self.assertEqual(report['checks']['initramfs']['status'], 'blocked' if status else 'pass')
            for private in ('private', MODULE, str(self.root), 'root='):
                self.assertNotIn(private, out.getvalue())
            if status:
                self.assertFalse({'bls', 'cpio', 'system_additions'} & report.keys())
            else:
                self.assertTrue(report['initramfs']['early_microcode'])
                self.assertEqual(report['cpio']['sha256'], core.H56_CPIO_SHA256)
                self.assertEqual(report['bls']['initrd'][:2], [f'/hfl-{K}.cpio', '/' + self.path.name])

    @unittest.skipUnless((DUMP / 'dsdt.dat').is_file(), 'requires the local historical dump')
    def test_menu_cannot_bypass_the_source_or_image_check(self):
        fixtures = ROOT / 'tests/fixtures'
        args = ['preview', '--dump', str(DUMP), '--target', K, '--menu', str(fixtures / 'menu'),
                '--selection', str(fixtures / 'selection.toml'), '--initramfs', str(self.path)]
        split = self.root / 'split.toml'
        split.write_text((fixtures / 'install.toml').read_text().replace('"rhgb quiet"', '"rhgb quiet iommu=pt"'))
        update = fixtures / 'update.toml'
        for source, image, blocker in [(update, self.early + self.main, None),
                                       (update, self.main + self.archive(ACPI), 'initramfs'),
                                       (split, self.main, 'sources')]:
            self.path.write_bytes(image)
            with self.subTest(blocker=blocker), redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(args + ['--sources', str(source)]), int(bool(blocker)))
            report = json.loads(out.getvalue())
            self.assertFalse(report['can_write'])
            if blocker:
                self.assertEqual(report['checks'][blocker]['status'], 'blocked')
                self.assertFalse({'bls', 'cpio', 'menu', 'selection'} & report.keys())
            else:
                self.assertEqual(report['menu']['state'], 'absent')
                self.assertEqual(report['checks']['previous']['status'], 'not_checked')
                for key in ('patch', 'menu', 'selection', 'sources', 'initramfs'):
                    self.assertEqual(report['checks'][key]['status'], 'pass')
