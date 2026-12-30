"""Small synthetic byte strings. No host ACPI access or saved firmware required."""
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import acpi
from hfl.__main__ import ROOT, main, read_toml


def table(name, tag, revision=2):
    data = bytearray(37)
    data[:4] = name[:4].encode()
    data[4:8] = len(data).to_bytes(4, 'little')
    data[8] = 1  # Header revision is not the OEM revision.
    data[10:24] = b'TEST  EXAMPLE '
    data[28:32] = b'TEST'
    data[24:28] = revision.to_bytes(4, 'little')
    data[36] = tag
    data[9] = -sum(data) % 256
    return bytes(data)


class InventoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)
        self.profile = read_toml(ROOT / 'profiles/fri-h56.toml')
        names = ['DSDT', 'FACP'] + [f'SSDT{i}' for i in range(1, 26)]
        self.ref = {}
        for i, name in enumerate(names):
            blob = table(name, i)
            self.ref[name] = {'size': len(blob), 'sha256': sha256(blob).hexdigest(),
                              'header': 'v01 TEST EXAMPLE 00000002 TEST 00000000'}
            (self.directory / f'{name}.dat').write_bytes(blob)

    def compare(self):
        tables = acpi.inventory(self.directory, dump=True)
        results = acpi.compare(tables, self.profile, {'FRI-H56': self.ref})
        return ' '.join(acpi.stock_errors(tables, results))

    def test_scope_ignores_non_target_files(self):
        for name in ('MSDM.dat', 'dsdt.dsl', 'joint'):
            (self.directory / name).symlink_to('nonexistent')
        self.assertEqual(self.compare(), '')

    def test_every_index_requires_the_full_digest_and_presence(self):
        for name in self.ref:
            with self.subTest(name=name):
                path = self.directory / f'{name}.dat'
                original = path.read_bytes()
                path.unlink()
                self.assertIn('缺表：' + name, self.compare())
                path.write_bytes(table(name, 99))  # Same size, valid checksum.
                self.assertIn('sha256 不符：' + name, self.compare())
                path.write_bytes(original)

    def test_signature_length_checksum_and_revision(self):
        path = self.directory / 'DSDT.dat'
        original = path.read_bytes()
        for data in (table('SSDT', 0), original[:24], original + bytes(256), original[:-1] + b'X'):
            path.write_bytes(data)
            self.assertIn('校验和异常', self.compare())
        path.write_bytes(table('DSDT', 0, 4))
        self.assertIn('OEM Revision', self.compare())

    def test_renumbered_extra_and_dynamic_tables(self):
        for i in (1, 2):
            (self.directory / f'SSDT{i}.dat').write_bytes(table('SSDT', 4 - i))
        self.assertIn('SSDT1, SSDT2', self.compare())
        (self.directory / 'SSDT26.dat').write_bytes(table('SSDT', 90))
        self.assertIn('额外表：SSDT26', self.compare())
        (self.directory / 'dynamic').mkdir()
        (self.directory / 'dynamic/SSDT27').touch()
        self.assertIn('动态表', self.compare())

    def test_unreadable_is_not_a_match(self):
        with patch.object(Path, 'read_bytes', side_effect=PermissionError):
            self.assertIn('27 张表正文不可读', self.compare())

    def test_duplicates_and_symlinks_not_followed(self):
        (self.directory / 'dsdt.dat').write_bytes(table('DSDT', 0))
        with self.assertRaises(ValueError):
            self.compare()
        (self.directory / 'FACP.dat').unlink()
        (self.directory / 'FACP.dat').symlink_to('DSDT.dat')
        with self.assertRaises(ValueError):
            self.compare()

    def test_real_reference_inventory_separate_from_simulation(self):
        refs = read_toml(ROOT / 'references.toml')
        self.assertEqual(acpi.reference(self.profile, refs).keys(), self.ref.keys())
        self.ref['SSDT3']['sha256'] = 'TEST:' + 'a' * 64
        self.assertIn('清单', self.compare())
        self.ref.pop('SSDT3')
        self.assertIn('清单', self.compare())

    def test_unrecognized_instances_and_dynamic_links_not_followed(self):
        for name in ('DSDT-old.dat', 'SSDT01.dat', 'SSDT1000.dat', 'FACP0.dat'):
            path = self.directory / name
            path.touch()
            with self.assertRaisesRegex(ValueError, '实例名'):
                self.compare()
            path.unlink()
        (self.directory / 'dynamic').symlink_to(self.directory)
        with self.assertRaisesRegex(ValueError, '符号链接'):
            self.compare()

    def test_binary_header_cross_checks_manifest_even_if_digest_matches(self):
        # A transcription error in the printable reference must not pass --dump.
        self.ref['SSDT3']['header'] = 'v02 TEST EXAMPLE 00000002 TEST 00000000'
        self.assertIn('header 不符：SSDT3', self.compare())

    def test_bad_header_reference_cannot_fall_back_to_only_the_two_changes(self):
        for value in (None, 2, 'v01 TEST EXAMPLE 00000002', 'v01 TEST EXAMPLE 00000002 TEST 00000000 extra'):
            self.ref['FACP']['header'] = value
            tables = acpi.inventory(self.directory, dump=True)
            results = acpi.compare(tables, self.profile, {'FRI-H56': self.ref})
            self.assertEqual(len(results), 2)
            for layout in results.values():
                self.assertEqual(layout['table_status'], 'not_checked')
                self.assertIn('清单', str(layout['conflicts']))

    def test_dump_cli_compares_both_layouts_but_only_passes_historical(self):
        ref = read_toml(ROOT / 'references.toml')['FRI-H56']
        for extra, revision, code, matched in [({}, 2, 0, 'historical_stock'),
                                               (acpi.OVERLAY, 4, 1, 'override_050_fan01')]:
            observed = ref | extra
            tables = {'sizes': {n: v['size'] for n, v in observed.items()},
                      'headers': {n: v['header'] for n, v in observed.items()},
                      'sha256': {n: v['sha256'] for n, v in observed.items()},
                      'invalid_headers': [], 'dynamic': False, 'dsdt_oem_revision': revision}
            with (patch.object(acpi, 'inventory', return_value=tables), patch('hfl.probe.collect') as collect,
                  redirect_stdout(io.StringIO()) as out):
                self.assertEqual(main(['inspect', '--dump', str(self.directory)]), code)
                collect.assert_not_called()
            report = json.loads(out.getvalue())
            self.assertFalse(report['can_write'])
            self.assertIsNone(report['profile'])
            self.assertNotIn('environment', report)
            for label, layout in report['acpi_comparison']['FRI-H56'].items():
                self.assertEqual(layout['table_status'], 'match' if label == matched else 'mismatch')
                self.assertIsNone(layout['journal'])
