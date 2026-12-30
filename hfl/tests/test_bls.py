"""Fedora BLS projections on synthetic bytes only."""
import unittest

from hfl import bls, boot
from hfl.__main__ import ROOT, read_toml


K = '7.3.10-300.fc45.x86_64'
STOCK = (ROOT / 'tests/fixtures/fedora-45.conf').read_bytes()
GPIO = 'gpiolib_acpi.ignore_wake=AMDI0030:00@18'
TDX = 'initcall_blacklist=tdx_enable'


class BlsTest(unittest.TestCase):
    def setUp(self):
        self.profile = read_toml(ROOT / 'profiles/fri-h56.toml')

    def render(self, raw, target=K):
        return bls.render(raw, target, self.profile)

    def test_new_install_projects_system_change_before_copy(self):
        entry, additions = self.render(STOCK)
        self.assertEqual(additions, ('iommu=pt',))
        old, new = bls.fields(STOCK), bls.fields(entry)
        self.assertNotIn('iommu=pt', old['options'])
        self.assertEqual(new, old | {
            'title': old['title'] + ' [HFL 0.6.0]',
            'initrd': f'/hfl-{K}.cpio ' + old['initrd'],
            'options': f'{GPIO} {TDX} ' + old['options'].replace('quiet', 'quiet iommu=pt'),
        })
        self.assertEqual(self.render(STOCK), (entry, additions))
        self.assertEqual(self.render(STOCK.replace(b'quiet', b'quiet iommu=pt')), (entry, ()))

    def test_preserve_user_position_and_optional_tuned_placeholders(self):
        for raw in (STOCK, STOCK.replace(b' $tuned_params', b'').replace(b' $tuned_initrd', b'')):
            for token in (b'root=', b'ro ', b'quiet'):
                source = raw.replace(token, b'iommu=pt ' + token)
                entry, additions = self.render(source)
                self.assertEqual(additions, ())
                options = bls.fields(entry)['options']
                self.assertEqual(options, f'{GPIO} {TDX} ' + bls.fields(source)['options'])
                self.assertEqual(boot.relevant_args(options), [GPIO, TDX, 'iommu=pt'])

    def test_duplicate_conflicting_or_unverified_options(self):
        for arg in ('iommu=pt iommu=pt', 'iommu=off', 'iommu=pt amd_iommu=off', 'iommu.passthrough=0',
                    GPIO, TDX, 'initcall-blacklist=other', 'gpiolib-acpi.ignore-wake=AMDI0030:00@19',
                    'acpi.ec_no_wakeup=1', 'initrd=/other', '-- iommu=pt', '$kernelopts', '"iommu=pt"',
                    '$tuned_params', 'rd.unknown=1'):
            with self.subTest(arg=arg), self.assertRaises(ValueError):
                self.render(STOCK.replace(b'quiet', b'quiet ' + arg.encode()))

    def test_never_layer_or_reuse_other_images(self):
        for entry in (self.render(STOCK)[0], STOCK.replace(b'initrd /', b'initrd /other.cpio /'),
                      STOCK.replace(b'.img ', b'.img /other.cpio '), STOCK.replace(b'.img ', b'.old '),
                      STOCK.replace(b'vmlinuz-', b'vmlinuz-other-'), STOCK.replace(b'version ', b'version 0-'),
                      STOCK.replace(b'Edition)', b'Edition) [HONOR 0.5.0 TDX GPIO18 FAN]'),
                      STOCK.replace(b'Edition)', b'Edition) [HFL]'), STOCK.replace(b'Edition)', b'Rescue)')):
            with self.assertRaises(ValueError):
                self.render(entry)

    def test_missing_unknown_duplicate_or_invalid_fields(self):
        for suffix in (b'options iommu=pt', b'initrd /other', b'title other', b'efi /uki',
                       b'grub_class', b'sort-key   ', b'#\x00', b'\xff', b'\r\n'):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                self.render(STOCK + suffix)
        for key in bls.REQUIRED:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.render(STOCK.replace(key.encode() + b' ', b'# '))

    def test_release_is_checked_even_when_all_fields_agree(self):
        with self.assertRaises(ValueError):
            self.render(STOCK, '7.3.9-300.fc45.x86_64')
        for release in ('0-rescue', '../private', '7.3.10-300.fc45.aarch64', '7.3.10-300.fc44.x86_64'):
            with self.subTest(release=release), self.assertRaises(ValueError):
                self.render(STOCK.replace(K.encode(), release.encode()), release)

    def test_pin_cannot_inject_arguments_or_fields(self):
        for suffix in ('\noptions x', ' iommu=pt', ',OTHER@9', '$x'):
            self.profile['firmware']['gpio_wake_pin'] = 'AMDI0030:00@18' + suffix
            with self.assertRaises(ValueError):
                self.render(STOCK)
