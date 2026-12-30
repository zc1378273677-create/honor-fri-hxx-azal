"""Offline refusal cases and differential checks against the unchanged project v0.5.0."""
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from hfl import acpi, patch as core
from hfl.__main__ import ROOT, main, read_toml
from .test_live import host_data


DUMP = ROOT.parent / 'acpi-dump'
BLS = ROOT / 'tests/fixtures/fedora-45.conf'
K = '7.3.10-300.fc45.x86_64'
ARGS = ['preview', '--dump', str(DUMP), '--bls', str(BLS), '--target', K]
requires_dump = unittest.skipUnless((DUMP / 'dsdt.dat').is_file(), 'requires the local historical dump')


class PatchTest(unittest.TestCase):
    def setUp(self):
        self.profile = read_toml(ROOT / 'profiles/fri-h56.toml')
        self.refs = read_toml(ROOT / 'references.toml')
        self.raw = BLS.read_bytes()

    def reject(self, ref, *profiles, revision=2, dynamic=False):
        tables = {'sizes': {k: v['size'] for k, v in ref.items()},
                  'headers': {k: v['header'] for k, v in ref.items()},
                  'sha256': {k: v['sha256'] for k, v in ref.items()},
                  'dsdt_oem_revision': revision, 'dynamic': dynamic, 'invalid_headers': []}
        with (patch.object(acpi, 'read_tables', return_value=(tables, b'')),
              patch.object(core, '_scmd_azal') as transform, self.assertRaises(ValueError)):
            core.prepare(DUMP, self.raw, K, profiles or [self.profile], self.refs)
        transform.assert_not_called()

    def test_complete_stock_only_not_even_a_known_overlay(self):
        stock = self.refs['FRI-H56']
        self.reject(stock | acpi.OVERLAY, revision=4)
        self.reject(stock | {'SSDT26': acpi.OVERLAY['SSDT26']})
        self.reject(stock, dynamic=True)
        self.reject({k: v for k, v in stock.items() if k != 'FACP'})
        self.reject(stock | {'SSDT3': stock['SSDT3'] | {'sha256': '0' * 64}})

    def test_no_implicit_model_or_partial_recipe(self):
        stock = self.refs['FRI-H56']
        other = self.profile | {'id': 'FRI-H76'}
        self.refs[other['id']] = stock
        self.reject(stock, other)
        self.reject(stock, self.profile, other)
        self.reject(stock, self.profile | {'fixes': ['scmd_azal']})

    def test_explicit_dump_bls_and_target_only(self):
        with redirect_stderr(io.StringIO()), patch('hfl.probe.collect') as collect:
            for args in (ARGS[:-2], ARGS[:3] + ARGS[5:], ['preview', '--live', *ARGS[3:]],
                         ['preview', '--sha256sum', 'historical_stock', *ARGS[3:]],
                         ['plan', *ARGS[1:]], ['inspect', *ARGS[1:]]):
                with self.subTest(args=args), self.assertRaises(SystemExit):
                    main(args)
            collect.assert_not_called()

    @requires_dump
    def test_cli_is_read_only_redacted_and_reads_dsdt_once(self):
        reads = []
        read = Path.read_bytes

        def track(path):
            reads.append(path)
            return read(path)

        with (patch.object(Path, 'read_bytes', track), patch('hfl.probe.collect') as collect,
              patch('subprocess.run') as run, redirect_stdout(io.StringIO()) as out):
            self.assertEqual(main(ARGS), 0)
            collect.assert_not_called()
            run.assert_not_called()
        self.assertEqual(reads.count(DUMP / 'dsdt.dat'), 1)
        self.assertEqual(len(reads), 28)  # 27 ACPI tables and one BLS fixture.
        report = json.loads(out.getvalue())
        self.assertFalse(report['can_write'])
        self.assertIsNone(report['profile'])
        self.assertEqual(report['reference'], 'FRI-H56')
        self.assertEqual(report['checks']['sources']['status'], 'not_checked')
        self.assertNotIn('sources', report)
        self.assertEqual(report['checks']['initramfs']['status'], 'not_checked')
        self.assertNotIn('initramfs', report)
        self.assertEqual(report['checks']['menu']['status'], 'not_checked')
        self.assertNotIn('menu', report)
        self.assertEqual(report['system_additions'], ['iommu=pt'])
        self.assertEqual(report['cpio'], {'size': 71680, 'sha256': core.H56_CPIO_SHA256})
        self.assertEqual(report['bls']['relevant_args'].count('iommu=pt'), 1)
        for private in ('root=', '11111111', 'quiet', 'Workstation', 'FRIFAN01'):
            self.assertNotIn(private, out.getvalue())

    @requires_dump
    def test_conflict_does_not_return_a_partial_candidate(self):
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main([*ARGS[:-1], 'other']), 1)
        report = json.loads(out.getvalue())
        self.assertEqual(report['checks']['patch']['status'], 'blocked')
        self.assertFalse(report['can_write'])
        for key in ('bls', 'cpio', 'system_additions'):
            self.assertNotIn(key, report)

    @requires_dump
    def test_output_checks_fail_closed(self):
        for name in ('_scmd_azal', '_cpio', 'FAN'):
            with self.subTest(name=name):
                value = b'wrong' if name == 'FAN' else lambda _: b'wrong'
                with patch.object(core, name, value), self.assertRaises(ValueError):
                    core.prepare(DUMP, self.raw, K, [self.profile], self.refs)

    @requires_dump
    @unittest.skipUnless((ROOT.parent / 'maintenance/persist050.py').is_file(), 'requires v0.5.0 source')
    def test_running_archive_rebuilds_stock_or_active_rev4_without_double_patch(self):
        from maintenance import persist050 as old

        host = host_data(self.profile)

        def build(update):
            return core.running_archive(self.profile, self.refs, update=update, host=host)

        tables, stock = acpi.read_tables(DUMP, dump=True)
        rev4 = old.build(stock)
        expected = old.archive(rev4)
        with patch.object(acpi, 'read_tables', return_value=(tables, stock)) as read:
            self.assertEqual(build(False), expected)
            read.assert_called_once_with(Path('/sys/firmware/acpi/tables'))
            self.assertEqual(build(True), expected)

        for column, field in [('sizes', 'size'), ('headers', 'header'), ('sha256', 'sha256')]:
            tables[column].update({name: row[field] for name, row in acpi.OVERLAY.items()})
        tables['dsdt_oem_revision'] = 4
        with (patch.object(acpi, 'read_tables', return_value=(tables, rev4)) as read,
              patch.object(core, '_scmd_azal', side_effect=AssertionError('double patch'))):
            with self.assertRaisesRegex(ValueError, '启动特征'):
                build(True)
            host = host_data(self.profile, overlay=True)
            self.assertEqual(build(True), expected)
            with self.assertRaises(ValueError):
                build(False)
            read.return_value = tables, stock
            with self.assertRaises(ValueError):
                build(True)
            read.return_value = tables, rev4
            del tables['sha256']['SSDT26'], tables['headers']['SSDT26']
            with self.assertRaises(ValueError):
                build(True)

    @requires_dump
    @unittest.skipUnless((ROOT.parent / 'maintenance/persist050.py').is_file(), 'requires v0.5.0 source')
    def test_v050_equivalence_across_targets_and_both_iommu_cases(self):
        from maintenance import persist050 as old

        stock = (DUMP / 'dsdt.dat').read_bytes()
        self.assertTrue(core._scmd_azal(stock) == old.build(stock))
        self.assertEqual(core.FAN, old.FAN)
        archive = old.archive(stock)
        self.assertEqual(sha256(archive).hexdigest(), core.H56_CPIO_SHA256)
        for patchlevel in (8, 9, 10):
            release = f'7.3.{patchlevel}-300.fc45.x86_64'
            fresh = self.raw.replace(K.encode(), release.encode())
            existing = fresh.replace(b'quiet', b'quiet iommu=pt')
            expected = old.render(existing, release).replace(old.TITLE.encode(), b' [HFL 0.6.0]')
            expected = expected.replace(old.TAG.encode(), b'hfl-')
            for raw, additions in ((fresh, ('iommu=pt',)), (existing, ())):
                with self.subTest(release=release, additions=additions):
                    result = core.prepare(DUMP, raw, release, [self.profile], self.refs)
                    self.assertTrue(result.archive == archive)
                    self.assertEqual(result.entry, expected)
                    self.assertEqual(result.system_additions, additions)
