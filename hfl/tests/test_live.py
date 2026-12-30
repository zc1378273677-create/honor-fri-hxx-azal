from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import io
import json
import re
import unittest
from unittest.mock import patch

from hfl import kernels, live, probe
from hfl.__main__ import ROOT, main, read_toml


PIN = 'AMDI0030:00@18'
CPU = 'processor : 0\nvendor_id : AuthenticAMD\nmodel name : AMD Ryzen 5 7640HS w/ Radeon 760M Graphics'
# Synthetic journal: no real addresses, AML, paths or kernel version.
COMMON = ['ACPI: FACP 0x0 00010C (v05 HONOR  EDK2     00000002 ACPI 00040000)',
          'ACPI: SSDT 0x0 008416 (v02 HONOR  EDK2     00000002 ACPI 00040000)']
COMMON += [f'ACPI: SSDT 0x0 {size:06X} (v01 HONOR  EDK2     00001000 ACPI 00040000)'
           for size in (1137, 4048, 248)]
COMMON += [f'ACPI: SSDT 0x0 {size:06X} (v02 HONOR  EDK2     00000001 ACPI 00040000)'
           for size in (16234, 3292, 1588, 5092, 1721, 5568, 10887, 38627, 7477, 1945, 2287,
                        87, 5116, 2005, 3976, 38967, 20451, 2130, 2382, 141, 3749)]
VERSION = 'Linux version example (builder)'
DOMAIN = 'iommu: Default domain type: Passthrough (set via kernel command line)'
STOCK = [VERSION,
         'ACPI: DSDT 0x0 0112DB (v02 HONOR  EDK2     00000002 ACPI 00040000)', *COMMON,
         'ACPI: 26 ACPI AML tables successfully acquired and loaded',
         DOMAIN, 'ACPI BIOS Error: example']
INITRD = ['ACPI: DSDT ACPI table found in initrd [private][0x1130d]',
          'ACPI: SSDT ACPI table found in initrd [private][0xf2]']
PHYSICAL = 'ACPI: DSDT 0xDEADBEEF Physical table override, new table: 0x12345678'
FAN = 'ACPI: SSDT 0x0 0000F2 (v02 FRIHXX FRIFAN01 00000001 INTL 20260930)'
PATCHED = [VERSION, *INITRD, 'ACPI: Table Upgrade: override [DSDT- HONOR-EDK2    ]', PHYSICAL,
           'ACPI: DSDT 0x0 01130D (v02 HONOR  EDK2     00000004 ACPI 00040000)', *COMMON,
           'ACPI: Table Upgrade: install [SSDT-FRIHXX-FRIFAN01]', FAN,
           'ACPI: 27 ACPI AML tables successfully acquired and loaded', DOMAIN,
           'initcall tdx_enable blacklisted', 'amd_gpio AMDI0030:00: Ignoring wakeup on pin 18']


def host_data(profile, *, overlay=False):
    fw = profile['firmware'].copy()
    fw.update(gpio_event_pins=[fw.pop('gpio_wake_pin')], ignore_wake=PIN if overlay else '', ignore_interrupt='',
              ec_no_wakeup=False, honor_ec_loaded=False)
    args = 'iommu=pt'
    if overlay:
        args += f' gpiolib_acpi.ignore_wake={PIN} initcall_blacklist=tdx_enable'
    return {'machine': profile['machine'] | probe.cpu(CPU), 'firmware': fw, 'hook': 'absent',
            'args': probe.relevant_args(args), 'log': probe.parse_log(PATCHED if overlay else STOCK, 'example'),
            'hfn0': 'fan1_input' if overlay else 'absent'}


class LiveTest(unittest.TestCase):
    def setUp(self):
        self.profile = read_toml(ROOT / 'profiles/fri-h56.toml')
        self.references = read_toml(ROOT / 'references.toml')
        ref = self.references['FRI-H56']
        self.data = host_data(self.profile) | {
            'platform': {}, 'other_kernels': [], 'kernel': {'release': 'example', 'file_pairs': {}},
            'acpi': {'sizes': {name: entry['size'] for name, entry in ref.items()},
                     'headers': {}, 'sha256': {}, 'dynamic': False, 'invalid_headers': [],
                     'dsdt_oem_revision': None},
        }

    def overlay(self):
        self.data.update(log=probe.parse_log(PATCHED, 'example'), hfn0='fan1_input', hook='0.5.0',
                         args=probe.relevant_args(f'iommu=pt gpiolib_acpi.ignore_wake={PIN} '
                                                  'initcall_blacklist=tdx_enable'))
        self.data['firmware']['ignore_wake'] = PIN
        self.data['acpi']['sizes'].update(DSDT=70413, SSDT26=242)

    def readable(self, ref, revision):
        self.data['acpi'].update(dsdt_oem_revision=revision,
                                 headers={n: row['header'] for n, row in ref.items()},
                                 sha256={n: row['sha256'] for n, row in ref.items()})

    def assess(self, *profiles):
        report = live.assess(self.data, profiles or [self.profile], self.references)
        self.assertIs(report['can_write'], False)
        self.assertNotIn('fixes', report)
        self.assertEqual(report['checks']['boot_chain']['status'], 'blocked')
        return report

    def test_stock_signals_not_digests_or_clean_install(self):
        for hook in ('absent', '0.5.0', 'other', None):
            self.data['hook'] = hook
            report = self.assess()
            self.assertEqual(report['environment'], 'stock_candidate')
            self.assertEqual(report['checks']['acpi']['status'], 'blocked')
            self.assertEqual('全新安装' in str(report['write_blockers']), hook != 'absent')
        self.data['args'] = []
        self.readable(self.references['FRI-H56'], 2)
        self.assertEqual(self.assess()['checks']['acpi']['status'], 'pass')
        self.data['acpi']['sha256']['SSDT13'] = '0' * 64
        self.assertEqual(self.assess()['environment'], 'unknown')

    def test_stock_hint_requests_full_batch_even_with_partial_digests(self):
        self.data['hook'] = '0.5.0'
        ref = self.references['FRI-H56']
        for known in ((), ('DSDT', 'SSDT3', 'SSDT13', 'SSDT22')):
            if known:
                self.readable({n: ref[n] for n in known}, 2)
            report = self.assess()
            self.assertIn('--sha256sum historical_stock', report['next_step'])
            self.assertIn('27 张', report['next_step'])
            self.assertEqual(report['checks']['acpi']['status'], 'blocked')
            self.assertEqual(report['evidence']['args'], ['iommu=pt'])
        self.readable(ref, 2)
        self.assertNotIn('--sha256sum', self.assess()['next_step'])

    def test_stock_hint_requires_consistent_evidence_not_preinstalled_iommu_pt(self):
        self.data['args'] = []
        self.data['log'] = probe.parse_log([line for line in STOCK if line != DOMAIN], 'example')
        self.assertIn('--sha256sum historical_stock', self.assess()['next_step'])
        self.data['firmware']['bios_version'] = 'other'
        self.assertNotIn('--sha256sum', self.assess()['next_step'])
        self.data['firmware']['bios_version'] = self.profile['firmware']['bios_version']
        self.data['acpi']['dynamic'] = True
        self.assertNotIn('--sha256sum', self.assess()['next_step'])

    def test_overlay_boot_cannot_prove_menu_or_stock(self):
        self.overlay()
        for hook in ('0.5.0', 'absent'):
            self.data['hook'] = hook
            report = self.assess()
            self.assertEqual(report['environment'], 'override_050_like')
            for stage in ('machine', 'firmware', 'runtime'):
                self.assertEqual(report['checks'][stage]['status'], 'pass')
            self.assertEqual(report['checks']['acpi']['status'], 'blocked')
        self.data['acpi']['sha256']['SSDT26'] = '0' * 64
        self.assertEqual(self.assess()['environment'], 'override')

    def test_partial_or_inconsistent_overlay_never_looks_stock(self):
        self.overlay()
        for field in self.data['log'].copy():
            with self.subTest(field=field):
                value = self.data['log'].pop(field)
                self.assertEqual(self.assess()['environment'], 'override')
                self.data['log'][field] = value
        self.data['args'].append('iommu=pt')
        self.assertEqual(self.assess()['environment'], 'override')
        self.data['log'] = None
        self.assertEqual(self.assess()['environment'], 'unknown')

    def test_table_count_is_not_proof_of_override(self):
        self.data['acpi']['sizes']['SSDT26'] = 242
        self.assertEqual(self.assess()['environment'], 'unknown')
        self.data['acpi']['sha256']['SSDT26'] = live.OVERLAY['SSDT26']['sha256']
        self.assertEqual(self.assess()['environment'], 'override')

    def test_untrusted_boot_logs_and_incomplete_stock(self):
        for lines in ([], STOCK[1:], STOCK * 2, ['Linux version other (builder)', *STOCK[1:]]):
            self.assertIsNone(probe.parse_log(lines, 'example'))
        for key, value in [('log', None), ('acpi', None), ('hfn0', None), ('args', None),
                           ('args', ['iommu=pt'] * 2), ('args', ['initcall_blacklist=tdx_enable'])]:
            old = self.data[key]
            self.data[key] = value
            self.assertEqual(self.assess()['environment'], 'unknown')
            self.data[key] = old
        self.data['firmware']['ignore_wake'] = PIN
        self.assertEqual(self.assess()['environment'], 'unknown')

    def test_cpu_normalization_is_not_series_matching(self):
        other = CPU.replace('5 7640HS', '7 7840HS').replace('760M', '780M')
        self.assertEqual(probe.cpu(CPU + '\n\n' + CPU)['cpu_model'], 'AMD Ryzen 5 7640HS')
        for text in (None, CPU + '\n\n' + other, CPU + '\n\nvendor_id : AuthenticAMD'):
            self.assertFalse(probe.cpu(text))
        for text in (other, CPU + ' EXTRA'):
            self.data['machine'].update(probe.cpu(text))
            report = self.assess()
            self.assertIsNone(report['profile'])
            self.assertEqual(report['acpi_comparison'], {})
            self.assertEqual(report['checks']['runtime']['status'], 'not_checked')

    def test_ambiguous_profiles_and_hardware_conflicts(self):
        second = deepcopy(self.profile)
        second['id'] = 'other'
        self.assertIsNone(self.assess(second, self.profile)['profile'])
        self.overlay()
        for key, wrong in [('honor_ec_loaded', True), ('ec_no_wakeup', True), ('ignore_interrupt', PIN),
                           ('gpio_event_pins', []), ('gpio_event_pins', [PIN, PIN]), ('bios_version', None),
                           ('gpio_device_path', None), ('ec_firmware_release', '1.16')]:
            fw = self.data['firmware']
            old = fw[key]
            fw[key] = wrong
            self.assertEqual(self.assess()['checks']['firmware']['status'], 'blocked')
            fw[key] = old

    def test_lengths_and_journal_never_supply_digests(self):
        self.overlay()
        before = deepcopy(self.data)
        report = self.assess()
        self.assertIn('--sha256sum override_050_fan01', report['next_step'])
        results = report['acpi_comparison']['FRI-H56']
        stock, patched = results['historical_stock'], results['override_050_fan01']
        self.assertEqual(stock['table_status'], 'mismatch')
        self.assertEqual(stock['size_matches'], 26)
        self.assertEqual(stock['journal'], {'matched': 26, 'missing': ['DSDT'], 'extra': 2})
        self.assertEqual(patched['table_status'], 'incomplete')
        self.assertEqual(patched['size_matches'], 28)
        self.assertEqual(patched['journal'], {'matched': 28, 'missing': [], 'extra': 0})
        self.assertEqual(patched['sha256_matches'], 0)
        self.assertEqual(self.data, before)
        self.readable(live.OVERLAY, 4)
        partial = self.assess()['acpi_comparison']['FRI-H56']['override_050_fan01']
        self.assertEqual(partial['sha256_matches'], 2)
        self.assertEqual(partial['table_status'], 'incomplete')

    def test_all_overlay_hashes_never_pass_stock_and_each_drift_is_visible(self):
        self.overlay()
        ref = self.references['FRI-H56'] | live.OVERLAY
        self.readable(ref, 4)
        hashes = self.data['acpi']['sha256']
        report = self.assess()
        layouts = report['acpi_comparison']['FRI-H56']
        self.assertEqual(layouts['override_050_fan01']['table_status'], 'match')
        self.assertNotIn('--sha256sum', report['next_step'])
        self.assertEqual(layouts['historical_stock']['table_status'], 'mismatch')
        self.assertEqual(report['checks']['acpi']['status'], 'blocked')
        self.assertNotIn('SSDT26', self.references['FRI-H56'])
        for name, original in hashes.items():
            with self.subTest(name=name):
                hashes[name] = '0' * 64
                report = self.assess()
                self.assertEqual(report['environment'], 'override')
                result = report['acpi_comparison']['FRI-H56']['override_050_fan01']
                self.assertEqual(result['table_status'], 'mismatch')
                self.assertIn('sha256 不符：' + name, result['conflicts'])
                hashes[name] = original

    def test_observed_header_and_digest_must_be_paired(self):
        self.readable(self.references['FRI-H56'], 2)
        for field in ('headers', 'sha256'):
            values = self.data['acpi'][field]
            old = values.pop('FACP')
            report = self.assess()
            self.assertEqual(report['environment'], 'unknown')
            self.assertIn('未成对', str(report['checks']['acpi']))
            values['FACP'] = old

    def test_complete_stock_digests_do_not_override_contradictory_log(self):
        self.readable(self.references['FRI-H56'], 2)
        self.data['log'] = probe.parse_log(STOCK + [PHYSICAL], 'example')
        report = self.assess()
        self.assertEqual(report['acpi_comparison']['FRI-H56']['historical_stock']['table_status'], 'match')
        self.assertEqual(report['environment'], 'override')
        self.assertEqual(report['checks']['acpi']['status'], 'blocked')

    def test_no_sysfs_or_no_journal_is_explicit(self):
        self.overlay()
        tables = self.data['acpi']
        self.data['acpi'] = None
        result = self.assess()['acpi_comparison']['FRI-H56']['override_050_fan01']
        self.assertEqual(result['table_status'], 'not_checked')
        self.assertIsNone(result['sha256_matches'])
        self.assertEqual(result['journal']['matched'], 28)
        self.data.update(acpi=tables, log=None)
        result = self.assess()['acpi_comparison']['FRI-H56']['override_050_fan01']
        self.assertEqual(result['table_status'], 'incomplete')
        self.assertIsNone(result['journal'])

    def test_journal_header_multiset_not_order_or_just_count(self):
        self.data['log'] = probe.parse_log(list(reversed(STOCK)), 'example')
        self.assertEqual(self.assess()['environment'], 'stock_candidate')
        for lines in (STOCK + [COMMON[0]], STOCK + [COMMON[2]],
                      [s if s != COMMON[3] else COMMON[2] for s in STOCK]):
            self.data['log'] = probe.parse_log(lines, 'example')
            report = self.assess()
            self.assertEqual(report['environment'], 'unknown')
            diff = report['acpi_comparison']['FRI-H56']['historical_stock']['journal']
            self.assertEqual(diff['extra'], 1)
        self.assertEqual(diff['missing'], ['SSDT3'])

    def test_every_journal_header_required(self):
        self.overlay()
        for line in (s for s in PATCHED if ' (v' in s):
            with self.subTest(line=line):
                self.data['log'] = probe.parse_log([s for s in PATCHED if s != line], 'example')
                report = self.assess()
                self.assertEqual(report['environment'], 'override')
                diff = report['acpi_comparison']['FRI-H56']['override_050_fan01']['journal']
                self.assertEqual(diff['matched'], 27)

    def test_fan_install_message_is_not_a_loaded_fan_header(self):
        self.overlay()
        for key in ('SSDT', '0000F2', 'v02', 'FRIHXX', 'FRIFAN01', '00000001', 'INTL', '20260930'):
            with self.subTest(field=key):
                lines = [s if s != FAN else s.replace(key, 'BAD') for s in PATCHED]
                self.data['log'] = probe.parse_log(lines, 'example')
                self.assertTrue(self.data['log']['fan_install'])
                self.assertEqual(self.assess()['environment'], 'override')

    def test_initrd_discovery_alone_is_not_an_applied_override_or_clean_stock(self):
        for events in (INITRD, ['ACPI: kernel is locked down, ignoring table override'],
                       ['ACPI: ACPI OVERRIDE: Bad table checksum [private]'], ['ACPI: SSDT malformed']):
            self.data['log'] = probe.parse_log(STOCK + events, 'example')
            self.assertEqual(self.assess()['environment'], 'unknown')

    def test_upgrade_request_and_physical_override_must_agree(self):
        self.overlay()
        for old, new in [('DSDT- HONOR', 'DSDT- OTHER'), ('EDK2    ]', 'WRONG   ]'),
                         ('Physical', 'Logical'), ('DSDT 0xDEAD', 'SSDT 0xDEAD'),
                         ('0x1130d', '0x1130e'), ('[0xf2]', '[0xfe]')]:
            with self.subTest(old=old):
                self.data['log'] = probe.parse_log([s.replace(old, new) for s in PATCHED], 'example')
                self.assertEqual(self.assess()['environment'], 'override')
        for extra in (PHYSICAL, INITRD[0], 'ACPI: Table Upgrade: install [SSDT-OTHER-OTHER]'):
            self.data['log'] = probe.parse_log(PATCHED + [extra], 'example')
            self.assertEqual(self.assess()['environment'], 'override')

    def test_live_query_only_selects_current_boot_and_required_lines(self):
        def journal(command, **kwargs):
            self.assertEqual(command[:3], ['/usr/bin/journalctl', '-b', '-k'])
            pattern = re.compile(command[command.index('-g') + 1])
            lines = [*PATCHED, 'ACPI: MSDM 0x0 private', 'Command line: private']
            selected = [s for s in lines if pattern.search(s)]
            self.assertEqual(selected, PATCHED)
            return '\n'.join(selected)

        with patch.object(probe.subprocess, 'check_output', side_effect=journal):
            self.assertEqual(probe.boot_log('example'), probe.parse_log(PATCHED, 'example'))

    def test_no_addresses_or_initrd_paths_in_report(self):
        self.overlay()
        report = json.dumps(self.assess())
        for private in ('private', '0xDEADBEEF', '0x12345678', 'ACPI table found in initrd'):
            self.assertNotIn(private, report)

    def complete_kernel(self):
        kernel = self.data['kernel']
        kernel.update(config_y=read_toml(ROOT / 'tests/fixtures/fri-h56.toml')['kernel']['config_y'],
                      tdx_enable_symbols=['t'], file_pairs=dict.fromkeys(kernels.BOOT_FILES, True),
                      rpm_matches=dict.fromkeys(kernels.RPM_FILES, True),
                      markers=dict.fromkeys(kernels.required_markers(self.profile['fixes']), True))
        return kernel

    def test_multiple_targets_do_not_share_boot_evidence(self):
        self.overlay()
        current = self.complete_kernel()
        other = dict(current, release='other', tdx_enable_symbols=[])
        self.data['other_kernels'] = [other]
        report = self.assess()
        self.assertEqual(report['target'], 'example')
        self.assertEqual(report['kernel_static']['example']['status'], 'pass')
        self.assertEqual(report['checks']['runtime']['status'], 'pass')
        self.assertEqual(report['kernel_static']['other']['status'], 'blocked')
        self.assertNotIn('log', report['evidence']['other_kernels'][0])
        self.data['machine']['cpu_model'] = 'AMD Ryzen 7 7840HS'
        self.assertTrue(all(c['status'] == 'not_checked' for c in self.assess()['kernel_static'].values()))

    def test_boot_hints_cannot_complete_platform_or_change_runtime(self):
        self.data['platform'] = live.FEDORA | {'mem_sleep': 's2idle'}
        del self.data['platform']['grub_bls'], self.data['platform']['uki']
        self.data['boot'] = {
            'efi_loader': 'GRUB', 'efi_markers': [], 'bootctl_types': {'example': 'pe'},
            'boot_image_matches_release': True, 'grub_enable_blscfg': True,
            'readable': {'loader/entries': False, 'grub2/grub.cfg': True},
            'etc_kernel_cmdline': ['iommu=pt'], 'grub_cmdline_linux': ['iommu=pt'],
        }
        report = self.assess()
        self.assertEqual(report['environment'], 'stock_candidate')
        self.assertEqual(report['evidence']['args'], ['iommu=pt'])
        self.assertEqual(report['checks']['platform']['status'], 'blocked')
        self.assertIn('/boot/loader/entries', str(report['checks']['boot_chain']))
        self.assertNotIn('/boot/grub2/grub.cfg', str(report['checks']['boot_chain']))
        self.data['boot']['readable']['loader/entries'] = True
        self.data['args'] = []
        report = self.assess()
        self.assertEqual(report['checks']['platform']['status'], 'blocked')
        self.assertEqual(report['evidence']['args'], [])

    def test_missing_package_does_not_erase_boot_signals(self):
        self.overlay()
        kernel = self.complete_kernel()
        kernel['rpm_matches'] = None
        for others in ([], None):
            self.data['other_kernels'] = others
            report = self.assess()
            self.assertEqual(report['environment'], 'override_050_like')
            self.assertEqual(report['kernel_static']['example']['status'], 'blocked')
            self.assertIn('kernel-core', str(report['write_blockers']))

    def test_kernel_file_pairs_cannot_be_inferred_from_release(self):
        kernel = self.complete_kernel()
        self.assertEqual(self.assess()['checks']['kernel_capabilities']['status'], 'pass')
        for name in kernel['file_pairs']:
            kernel['file_pairs'][name] = None
            self.assertEqual(self.assess()['checks']['kernel_capabilities']['status'], 'blocked')
            kernel['file_pairs'][name] = True

    def test_redacted_arguments_preserve_conflicts(self):
        args = probe.relevant_args('root=UUID=private iommu=pt iommu=pt amd_iommu=private quiet')
        self.assertEqual(args.count('iommu=pt'), 2)
        self.assertEqual(len(args), 3)
        self.assertNotIn('private', str(args))
        self.assertIsNone(probe.relevant_args(None))

    def test_cli_never_uses_simulated_references_on_host(self):
        self.overlay()
        with (patch('hfl.__main__.read_toml', wraps=read_toml) as load,
              patch.object(probe, 'collect', return_value=self.data), redirect_stdout(io.StringIO()) as out):
            self.assertEqual(main(['inspect', '--live']), 1)
            report = json.loads(out.getvalue())
            self.assertEqual(report['mode'], 'live')
            self.assertNotIn('TEST:', str(report))
            self.assertFalse(any('tests' in call.args[0].parts for call in load.call_args_list))

    def test_brief_reads_once_and_separates_stock_signals_from_installed_hook(self):
        self.data['hook'] = '0.5.0'
        self.complete_kernel()
        with (patch.object(probe, 'collect', return_value=self.data) as collect,
              redirect_stdout(io.StringIO()) as out):
            self.assertEqual(main(['inspect', '--live', '--brief']), 1)
        collect.assert_called_once_with()
        text = out.getvalue()
        self.assertLessEqual(len(text.splitlines()), 8)
        for token in ('FRI-H56', '原厂特征', '插件：0.5.0', '1/1 通过', '表头 27/27', '27 张表正文不可读',
                      '未核实实际默认项'):
            self.assertIn(token, text)
        for token in ('sha256sum', '0/27', '/boot/', 'private', 'table_headers'):
            self.assertNotIn(token, text)

    def test_brief_counts_runtime_and_two_sources_separately(self):
        self.data['boot'] = {'etc_kernel_cmdline': [], 'grub_cmdline_linux': [], 'grub_cmdline_linux_default': []}
        text = live.brief(self.assess())
        self.assertIn('iommu=pt：本次 1 次 · kernel/cmdline 0 次 · GRUB 参数 0 次', text)
        self.data['boot']['grub_cmdline_linux_default'] = ['iommu=pt']
        self.data['boot']['etc_kernel_cmdline'] = None
        self.assertIn('kernel/cmdline 未知 · GRUB 参数 1 次', live.brief(self.assess()))

    def test_brief_distinguishes_overlay_incomplete_log_and_unsupported_model(self):
        self.overlay()
        self.readable(self.references['FRI-H56'] | live.OVERLAY, 4)
        text = live.brief(self.assess())
        self.assertIn('0.5.0 / FAN01 覆盖特征', text)
        self.assertIn('摘要匹配 28/28', text)
        self.data.update(log=None, other_kernels=None)
        text = live.brief(self.assess())
        self.assertIn('日志不完整', text)
        self.assertIn('安装清单不完整', text)
        self.assertNotIn('错误 0 行', text)
        self.data['machine'] = {}
        self.assertIn('未匹配机型', live.brief(self.assess()))

    def test_brief_is_live_only_and_reports_read_errors_safely(self):
        with patch.object(probe, 'collect', side_effect=OSError('private')) as collect:
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(['inspect', '--dump', '.', '--brief'])
            collect.assert_not_called()
            with redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(['inspect', '--live', '--brief']), 2)
            self.assertNotIn('private', out.getvalue())

    def test_no_live_plan_or_implicit_probe(self):
        with patch.object(probe, 'collect') as collect, redirect_stderr(io.StringIO()):
            for args in (['inspect'], ['plan', '--live'], ['plan', '--dump', '.'],
                         ['inspect', '--dump', '.', '--live'], ['inspect', '--live', 'sample.toml']):
                with self.assertRaises(SystemExit) as error:
                    main(args)
                self.assertEqual(error.exception.code, 2)
            collect.assert_not_called()
