from contextlib import redirect_stdout
from copy import deepcopy
from datetime import date
import io
import json
import unittest

from hfl.__main__ import ROOT, main, read_toml
from hfl.matcher import evaluate


SAMPLE = ROOT / 'tests/fixtures/fri-h56.toml'
COUNTEREXAMPLE = ROOT / 'tests/fixtures/fri-h76.toml'
PROFILE = ROOT / 'profiles/fri-h56.toml'
STOCK = ROOT / 'tests/fixtures/stock.toml'


class MatcherTest(unittest.TestCase):
    def setUp(self):
        self.sample = read_toml(SAMPLE)
        self.profile = read_toml(PROFILE)
        self.baselines = read_toml(STOCK)

    def assess(self, *profiles):
        report = evaluate(self.sample, profiles or [self.profile], self.baselines)
        self.assertIs(report['can_write'], False)
        self.assertTrue(report['write_blockers'])
        self.assertTrue(report['next_step'])
        return report

    def blocked(self, stage, reason, *profiles):
        report = self.assess(*profiles)
        self.assertEqual(report['fixes'], {})
        check = report['checks'][stage]
        self.assertEqual(check['status'], 'blocked')
        self.assertIn(reason, ' '.join(check['reasons']))
        return report

    def test_fri_h56_preview_only(self):
        report = self.assess()
        self.assertEqual(report['profile'], 'FRI-H56')
        self.assertTrue(all(c['status'] == 'pass' for c in report['checks'].values()))
        self.assertEqual(set(report['fixes']), {'scmd_azal', 'hfn0_readonly', 'gpio_ignore_wake',
                                                'skip_tdx', 'iommu_pt'})
        self.assertIn('AMDI0030:00@18', report['fixes']['gpio_ignore_wake'])
        self.assertIn('沿用', report['fixes']['iommu_pt'])
        self.assertIn('3 秒', report['next_step'])

    def test_fri_h76_counterexample_only_cpu_differs(self):
        self.sample['machine'] = read_toml(COUNTEREXAMPLE)['machine']
        self.assertEqual(self.sample['machine'], self.profile['machine'] | {
            'cpu_model': 'AMD Ryzen 7 7840HS'})
        report = self.blocked('machine', 'cpu_model')
        self.assertIsNone(report['profile'])
        self.assertEqual(report['checks']['acpi']['status'], 'not_checked')

    def test_exact_identity_and_firmware_not_substrings(self):
        for stage in ('machine', 'firmware'):
            for key, value in self.profile[stage].items():
                with self.subTest(key=key):
                    self.sample[stage][key] = value + '-other'
                    self.blocked(stage, key)
                    self.sample[stage][key] = value

    def test_each_evidence_field_is_required_for_this_profile(self):
        for stage in ('machine', 'firmware', 'acpi', 'platform', 'kernel'):
            section = self.sample[stage]
            for key in list(section):
                with self.subTest(stage=stage, key=key):
                    value = section.pop(key)
                    self.blocked(stage, key)
                    section[key] = value

    def test_independent_firmware_acpi_and_kernel_errors(self):
        del self.sample['firmware']['ec_firmware_release']
        del self.sample['acpi']['tables']['SSDT22']
        del self.sample['kernel']['config_y']
        report = self.blocked('firmware', '缺少 firmware.ec_firmware_release')
        self.assertEqual(report['checks']['machine']['status'], 'pass')
        self.assertEqual(report['checks']['acpi']['status'], 'blocked')
        self.assertEqual(report['checks']['kernel']['status'], 'blocked')

    def test_require_all_stock_ec_gpio_conditions(self):
        for key, wrong in [('honor_ec_loaded', True), ('ec_no_wakeup', True),
                           ('gpio_acpi_event', False), ('ignore_wake', 'AMDI0030:00@18'),
                           ('ignore_interrupt', 'AMDI0030:00@18')]:
            with self.subTest(key=key):
                self.sample['firmware'][key] = wrong
                self.blocked('firmware', key)
                self.sample['firmware'] = read_toml(SAMPLE)['firmware']

    def test_every_table_is_required_and_pinned_by_index(self):
        tables = self.sample['acpi']['tables']
        self.assertEqual(set(tables), {'DSDT'} | {f'SSDT{i}' for i in range(1, 26)})
        for name in list(tables):
            with self.subTest(name=name):
                original = tables.pop(name)
                self.blocked('acpi', '缺少原厂表 ' + name)
                tables[name] = 'TEST:' + '0' * 64
                self.blocked('acpi', name + ' 指纹漂移')
                tables[name] = original
        tables['SSDT1'], tables['SSDT2'] = tables['SSDT2'], tables['SSDT1']
        self.blocked('acpi', 'SSDT2 指纹漂移')

    def test_override_or_bad_headers_never_count_as_stock(self):
        for key, value in [('source', 'overridden'), ('dsdt_oem_revision', 4),
                           ('headers_valid', False), ('fan_override_present', True)]:
            with self.subTest(key=key):
                self.sample['acpi'][key] = value
                self.blocked('acpi', key)
                self.sample['acpi'] = read_toml(SAMPLE)['acpi']
        self.sample['acpi']['tables']['SSDT26'] = 'FRIFAN01'
        self.blocked('acpi', '额外表 SSDT26')

    def test_reference_cannot_be_replaced_by_input(self):
        self.assertNotIn('TEST:', PROFILE.read_text())
        self.baselines['FRI-H56']['DSDT'] = '0' * 64
        self.blocked('acpi', 'TEST')
        del self.baselines['FRI-H56']['SSDT25']
        self.blocked('acpi', 'TEST')
        self.baselines.clear()
        self.blocked('acpi', 'TEST')

    def test_ambiguous_machine_not_resolved_by_firmware_or_order(self):
        other = deepcopy(self.profile)
        other['id'] = 'TEST-OTHER'
        other['firmware']['bios_version'] = '2.00'
        for profiles in ((self.profile, other), (other, self.profile)):
            self.assertIsNone(self.blocked('machine', '多配置', *profiles)['profile'])
        other['machine']['product_sku'] = 'TEST'
        self.assertEqual(self.assess(other, self.profile)['profile'], 'FRI-H56')
        with self.assertRaisesRegex(ValueError, '重复配置'):
            self.assess(self.profile, self.profile)

    def test_new_profile_selects_only_its_own_fixes_and_requirements(self):
        other = deepcopy(self.profile)
        other['id'] = 'TEST-OTHER'
        other['machine']['product_sku'] = self.sample['machine']['product_sku'] = 'TEST'
        other['fixes'] = ['scmd_azal']
        self.baselines['TEST-OTHER'] = self.baselines['FRI-H56']
        self.sample['kernel']['config_y'].remove('HWMON')
        self.sample['kernel']['relevant_args'] = []
        self.assertEqual(list(self.assess(self.profile, other)['fixes']), ['scmd_azal'])

    def test_release_is_not_a_capability(self):
        old = self.assess()
        self.sample['kernel']['release'] = '7.3.8-300.fc45.x86_64'
        new = self.assess()
        self.assertNotEqual(old['target'], new['target'])
        self.assertEqual(old['fixes'], new['fixes'])
        self.assertEqual(old['checks'], new['checks'])

    def test_same_release_missing_each_required_builtin(self):
        flags = self.sample['kernel']['config_y']
        for flag in flags.copy():
            with self.subTest(flag=flag):
                flags.remove(flag)
                self.blocked('kernel', 'CONFIG_' + flag + '=y')
                flags.append(flag)
        flags.append('CMDLINE_BOOL')
        self.blocked('kernel', '内置启动参数')

    def test_target_evidence_and_symbol_cardinality(self):
        for key in ('image_matches', 'modules_match', 'initramfs_matches', 'archive_chain_clean',
                    'parameter_semantics_verified'):
            with self.subTest(key=key):
                self.sample['kernel'][key] = False
                self.blocked('kernel', key)
                self.sample['kernel'][key] = True
        for symbols in ([], ['t', 't'], ['T']):
            self.sample['kernel']['tdx_enable_symbols'] = symbols
            self.blocked('kernel', 'tdx_enable')

    def test_fresh_install_and_conflicting_args(self):
        kernel = self.sample['kernel']
        kernel['relevant_args'] = []
        self.assertIn('持久化一次', self.assess()['fixes']['iommu_pt'])
        for args in (['iommu=pt'] * 2, ['iommu=off'], ['initcall_blacklist=tdx_enable']):
            kernel['relevant_args'] = args
            self.blocked('kernel', 'relevant_args')
        del kernel['relevant_args']
        self.blocked('kernel', 'relevant_args')

    def test_platform_and_strict_boolean_types(self):
        for key, value in self.sample['platform'].copy().items():
            with self.subTest(key=key):
                if isinstance(value, bool):
                    self.sample['platform'][key] = int(value)
                    self.blocked('platform', key)
                self.sample['platform'][key] = not value if isinstance(value, bool) else 'other'
                self.blocked('platform', key)
                self.sample['platform'][key] = value

    def test_unknown_fields_or_functions_rejected(self):
        for obj in (self.profile, self.profile['machine'], self.sample, self.sample['kernel']):
            obj['command'] = 'irrelevant'
            with self.assertRaisesRegex(ValueError, '未知字段'):
                self.assess()
            del obj['command']
        self.profile['fixes'].append('fan_control')
        with self.assertRaisesRegex(ValueError, '未知功能'):
            self.assess()

    def test_no_implicit_schema_or_real_input(self):
        for obj, key, wrong in [(self.profile, 'schema', True), (self.sample, 'schema', 2),
                                (self.sample, 'simulation', 1)]:
            original = obj[key]
            obj[key] = wrong
            with self.assertRaises(ValueError):
                self.assess()
            obj[key] = original
        del self.profile['machine']['board_name']
        with self.assertRaisesRegex(ValueError, 'board_name'):
            self.assess()

    def test_unsupported_toml_types_are_diagnosed_before_json_output(self):
        for value in (date(2026, 12, 29), 1.15, float('nan'), {'command': 'invalid'}):
            self.sample['firmware']['bios_version'] = value
            with self.assertRaisesRegex(ValueError, 'firmware.bios_version'):
                self.assess()

    def test_cli_evidence_preview_and_invalid_input(self):
        for command, path, code, key in [('inspect', SAMPLE, 0, 'evidence'),
                                         ('plan', SAMPLE, 0, 'fixes'),
                                         ('plan', COUNTEREXAMPLE, 1, 'checks'),
                                         ('plan', PROFILE, 2, 'error')]:
            with self.subTest(command=command, path=path), redirect_stdout(io.StringIO()) as stdout:
                self.assertEqual(main([command, str(path)]), code)
                report = json.loads(stdout.getvalue())
                self.assertIn(key, report)
                self.assertIs(report['can_write'], False)
                self.assertIn('next_step', report)


if __name__ == '__main__':
    unittest.main()
