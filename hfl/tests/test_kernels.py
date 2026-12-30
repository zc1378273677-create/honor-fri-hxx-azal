"""Synthetic package metadata and files only. No RPM command or host boot tree."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import kernels
from hfl.__main__ import ROOT, read_toml


RELEASE = 'example-1.fc45.x86_64'
MAP = b'''00 T acpi_table_upgrade
00 t acpi_table_initrd_override
00 t acpi_fan_hwmon_read
00 r __param_ec_no_wakeup
00 r __param_ignore_wake
00 d __setup_initcall_blacklist
00 d __setup_iommu_setup
00 T iommu_set_default_passthrough
00 t __pfx_tdx_enable
00 t tdx_enable
00 d __initcall__kmod_tdx__11_222_tdx_enable4
'''
MODINFO = (b'gpiolib_acpi.parmtype=ignore_wake:charp\0acpi.parmtype=ec_no_wakeup:bool\0'
           b'pinctrl_amd.alias=acpi*:AMDI0030:*\0fan.alias=acpi*:PNP0C0B:*\0')


def kernel_files():
    flags = read_toml(ROOT / 'tests/fixtures/fri-h56.toml')['kernel']['config_y']
    config = ''.join(f'CONFIG_{flag}=y\n' for flag in flags) + '# CONFIG_CMDLINE_BOOL is not set\n'
    return {'config': config.encode(), 'vmlinuz': b'image', 'System.map': MAP,
            'modules.builtin': b'kernel/drivers/acpi/fan.ko\n', 'modules.builtin.modinfo': MODINFO}


class KernelTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.boot = Path(tmp.name) / 'boot'
        self.modules = Path(tmp.name) / 'modules'
        self.boot.mkdir()
        self.fixes = read_toml(ROOT / 'profiles/fri-h56.toml')['fixes']
        self.manifest = {}
        (self.modules / RELEASE).mkdir(parents=True)
        for name, data in kernel_files().items():
            self.replace(name, data)

    def replace(self, name, data):
        (self.modules / RELEASE / name).write_bytes(data)
        if name in kernels.BOOT_FILES:
            (self.boot / f'{name}-{RELEASE}').write_bytes(data)
        self.manifest[name] = sha256(data).hexdigest()

    def issues(self, fixes=None):
        result = kernels.inspect(RELEASE, self.manifest, boot=self.boot, modules=self.modules)
        return ' '.join(kernels.check(result, fixes or self.fixes))

    def test_distinct_versions_and_file_paths_in_single_rpm_query(self):
        digest = self.manifest['config']
        rows = (f'{RELEASE}\t8\t/lib/modules/{RELEASE}/config\t{digest}\n'
                f'other\t8\t/usr/lib/modules/other/config\t{digest}\n'
                f'other\t8\t/boot/vmlinuz-other\t\n'
                f'other\t8\t/usr/lib/modules/{RELEASE}/System.map\t{digest}\n')
        refs = kernels.manifests(rows)
        self.assertEqual(refs, {RELEASE: {'config': digest}, 'other': {'config': digest}})
        self.manifest = refs[RELEASE]
        self.assertIn('rpm_matches.vmlinuz', self.issues())

    def test_invalid_or_ambiguous_rpm_input_never_supplies_a_digest(self):
        row = f'a\t8\t/lib/modules/a/config\t{"0" * 64}\n'
        for bad in (row * 2, row.replace('\t8\t', '\t9\t'), row[:-3], row.upper()):
            self.assertNotIn('0' * 64, str(kernels.manifests(bad)))
        with self.assertRaises(ValueError):
            kernels.manifests(row.replace('a\t', '../other\t'))
        with patch('hfl.kernels.subprocess.check_output', side_effect=OSError):
            self.assertIsNone(kernels.installed())

    def test_collection_separates_running_removed_and_unknown(self):
        with patch.object(kernels, 'installed') as installed, patch.object(
                kernels, 'inspect', side_effect=lambda k, m: (k, m)):
            installed.return_value = {'older': {}, RELEASE: self.manifest}
            current, others = kernels.collect(RELEASE)
            self.assertEqual(current, (RELEASE, self.manifest))
            self.assertEqual(others, [('older', {})])
            current, others = kernels.collect('removed')
            self.assertEqual(current, ('removed', None))
            self.assertEqual(len(others), 2)
            installed.return_value = None
            self.assertEqual(kernels.collect(RELEASE), ((RELEASE, None), None))

    def test_every_rpm_digest_and_file_is_required(self):
        self.assertEqual(self.issues(), '')
        for name in kernels.RPM_FILES:
            with self.subTest(file=name):
                original = self.manifest.pop(name)
                self.assertIn('rpm_matches.' + name, self.issues())
                self.manifest[name] = original
                path = self.modules / RELEASE / name
                data = path.read_bytes()
                path.unlink()
                self.assertIn('rpm_matches.' + name, self.issues())
                path.write_bytes(data)

    def test_equal_copies_alone_cannot_prove_a_match(self):
        image = self.boot / f'vmlinuz-{RELEASE}'
        image.write_bytes(b'changed')
        self.assertIn('file_pairs.vmlinuz', self.issues())
        (self.modules / RELEASE / 'vmlinuz').write_bytes(b'changed')
        self.assertIn('rpm_matches.vmlinuz', self.issues())
        image.unlink()
        image.symlink_to(self.modules / RELEASE / 'vmlinuz')
        self.assertIn('file_pairs.vmlinuz', self.issues())

    def test_initcall_level_unique_but_counter_and_line_not_pinned(self):
        self.replace('System.map', MAP.replace(b'11_222', b'999_1234'))
        self.assertEqual(self.issues(), '')
        for bad in (MAP.replace(b'enable4', b'enable6'), MAP.replace(b'd __initcall', b't __initcall'),
                    MAP + b'00 d __initcall__kmod_tdx__51_42_tdx_enable4\n', MAP.split(b'00 d __initcall')[0]):
            self.replace('System.map', bad)
            self.assertIn('tdx_subsys_initcall', self.issues())
            self.assertEqual(self.issues(['scmd_azal']), '')

    def test_required_symbol_names_and_types_are_exact(self):
        for name in kernels.SYMBOLS:
            self.replace('System.map', MAP.replace(name.encode(), name.encode() + b'_other'))
            self.assertIn(name, self.issues())
        self.replace('System.map', MAP + b'00 T tdx_enable\n')
        self.assertIn('tdx_enable_symbols', self.issues())

    def test_config_defines_and_builtin_metadata_are_independent_of_digests(self):
        for key in (b'PNP0C0B', b'AMDI0030', b'charp', b'bool'):
            self.replace('modules.builtin.modinfo', MODINFO.replace(key, b'other'))
            self.assertIn('markers', self.issues())
        self.replace('modules.builtin.modinfo', MODINFO + b'gpiolib_acpi.parmtype=ignore_wake:int\0')
        self.assertIn('ignore_wake_charp', self.issues())
        self.replace('modules.builtin', b'kernel/drivers/acpi/not_fan.ko\n')
        self.assertIn('fan_builtin', self.issues())
        config = (self.modules / RELEASE / 'config').read_bytes()
        self.replace('config', config.replace(b'CONFIG_ACPI_FAN=y', b'CONFIG_ACPI_FAN=m').split(b'#')[0])
        self.assertIn('CONFIG_ACPI_FAN=y', self.issues())
        self.assertIn('cmdline_disabled', self.issues())

    def test_retention_uses_numeric_order_and_never_clears_unknown_defaults(self):
        def item(version):
            return {'release': f'7.3.{version}-300.fc45.x86_64', 'rpm_matches': {'vmlinuz': True}}

        a, b, c, d = map(item, (8, 9, 10, 11))
        report = kernels.retention(a, [c, b, d])
        self.assertEqual(report['protected'], [d['release'], c['release'], a['release']])
        self.assertEqual(report['needs_menu_check'], [b['release']])
        self.assertFalse(report['default_verified'])
        self.assertTrue(report['protect_rescue'])
        self.assertFalse(kernels.retention(a, [b])['needs_menu_check'])
        self.assertIsNone(kernels.retention(a, None))
        self.assertIsNone(kernels.retention(a, [a, b]))
        self.assertIsNone(kernels.retention(dict(d, rpm_matches=None), [a, b]))
