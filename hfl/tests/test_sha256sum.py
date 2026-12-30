"""Offline GNU sha256sum interoperability. No privileged commands or host tables."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import unittest
from unittest.mock import patch

from hfl import acpi, probe
from hfl.__main__ import ROOT, main, read_toml


STOCK = 'historical_stock'
OVERLAY = 'override_050_fan01'
SYSFS = '/sys/firmware/acpi/tables/'


def manifest(ref, prefix='', suffix='', marker=' '):
    return ''.join(f"{row['sha256']} {marker}{prefix}{name}{suffix}\n" for name, row in ref.items())


class Sha256sumTest(unittest.TestCase):
    def setUp(self):
        self.stock = read_toml(ROOT / 'references.toml')['FRI-H56']
        self.overlay = self.stock | acpi.OVERLAY

    def inspect(self, text, target=STOCK, status=0):
        with (patch('sys.stdin', io.StringIO(text)), redirect_stdout(io.StringIO()) as out,
              patch.object(probe, 'collect') as collect, patch.object(acpi, 'inventory') as inventory):
            code = main(['inspect', '--sha256sum', target])
            collect.assert_not_called()
            inventory.assert_not_called()
        report = json.loads(out.getvalue())
        self.assertEqual(code, status, report)
        self.assertEqual(report['mode'], 'sha256sum')
        self.assertFalse(report['can_write'])
        self.assertIsNone(report.get('profile'))
        for key in ('environment', 'fixes', 'acpi_comparison'):
            self.assertNotIn(key, report)
        return report

    def test_dat_names_and_gnu_binary_marker(self):
        text = manifest(self.stock, suffix='.dat', marker='*').lower()
        report = self.inspect(''.join(reversed(text.splitlines(keepends=True))))
        self.assertEqual(report['received'], 27)
        self.assertEqual(report['checks']['FRI-H56']['status'], 'pass')
        result = report['sha256_comparison']['FRI-H56']
        self.assertEqual(result[STOCK]['sha256_matches'], 27)
        self.assertEqual(result[OVERLAY]['sha256_matches'], 26)

    def test_sysfs_names_are_only_labels(self):
        text = manifest(self.overlay, prefix=SYSFS)
        report = self.inspect(text, OVERLAY)
        result = report['sha256_comparison']['FRI-H56'][OVERLAY]
        self.assertEqual(result, {'expected': 28, 'sha256_matches': 28, 'conflicts': []})
        self.assertNotIn(SYSFS, str(report))
        self.assertNotIn(self.overlay['DSDT']['sha256'], str(report))

    def test_other_layout_matching_does_not_pass_requested_target(self):
        for ref, target in [(self.stock, OVERLAY), (self.overlay, STOCK)]:
            report = self.inspect(manifest(ref), target, 1)
            check = report['checks']['FRI-H56']
            self.assertEqual(check['status'], 'blocked')
            self.assertIn('SSDT26', str(check['reasons']))
            self.assertIn('sha256 不符：DSDT', check['reasons'])

    def test_partial_extra_and_renumbered_tables_are_blocked(self):
        partial = self.overlay.copy()
        del partial['FACP']
        extra = self.overlay | {'SSDT27': self.stock['SSDT3']}
        swapped = self.overlay | {'SSDT3': self.stock['SSDT13'], 'SSDT13': self.stock['SSDT3']}
        for ref, reason in [(partial, '缺表：FACP'), (extra, '额外表：SSDT27'),
                            (swapped, 'sha256 不符：SSDT3, SSDT13')]:
            report = self.inspect(manifest(ref), OVERLAY, 1)
            self.assertIn(reason, report['checks']['FRI-H56']['reasons'])

    def test_no_duplicate_or_mixed_sources_even_with_valid_hashes(self):
        row = {'DSDT': self.stock['DSDT']}
        for text in (manifest(self.stock) + manifest(row),
                     manifest(self.stock, suffix='.dat') + manifest(row, suffix='.dat').lower(),
                     manifest(self.stock) + manifest({'SSDT26': self.overlay['SSDT26']}, prefix=SYSFS)):
            self.inspect(text, status=2)

    def test_empty_bad_hash_paths_and_foreign_data_are_not_echoed(self):
        for text in ('', '\n', 'private', 'TEST:' + 'a' * 64 + '  DSDT', 'a' * 63 + '  DSDT'):
            self.assertNotIn('private', self.inspect(text, status=2)['error'])
        for name in ('MSDM', 'SSDT01', 'SSDT1000', '../private/DSDT', SYSFS + 'DSDT.dat',
                     SYSFS + 'dynamic/SSDT1', '/private/DSDT', 'DSDT\nprivate'):
            report = self.inspect('a' * 64 + '  ' + name + '\n', status=2)
            self.assertNotIn('private', str(report))

    def test_manifest_does_not_replace_invalid_reference(self):
        profile = read_toml(ROOT / 'profiles/fri-h56.toml')
        results = acpi.compare_sums(acpi.read_sha256sum(io.StringIO(manifest(self.overlay))), profile, {})
        for layout in results.values():
            self.assertIsNone(layout['sha256_matches'])
            self.assertIn('清单', str(layout['conflicts']))

    def test_explicit_target_and_inspect_only(self):
        with redirect_stderr(io.StringIO()), patch.object(probe, 'collect') as collect:
            for args in (['plan', '--sha256sum', STOCK], ['inspect', '--sha256sum'],
                         ['inspect', '--sha256sum', 'auto'], ['inspect', '--sha256sum', STOCK, '--live'],
                         ['inspect', '--sha256sum', STOCK, '--dump', '.'],
                         ['inspect', '--sha256sum', STOCK, 'sample.toml']):
                with self.assertRaises(SystemExit) as exc:
                    main(args)
                self.assertEqual(exc.exception.code, 2)
            collect.assert_not_called()
