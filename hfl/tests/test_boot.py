"""Boot observations use synthetic files only, never the host ESP or bootctl."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import boot


RELEASE = 'example-1.2+test'
KERNEL = {'release': RELEASE, 'file_pairs': {'vmlinuz': True}, 'rpm_matches': {'vmlinuz': True}}


class BootTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.efi = self.root / 'efivars'
        self.efi.mkdir()
        self.info = self.efi / f'LoaderInfo-{boot.LOADER_GUID}'
        self.info.write_bytes(b'\x06\0\0\0' + 'GRUB 2.12\0'.encode('utf-16le'))
        mock = patch.object(boot.subprocess, 'check_output', return_value='pe\n')
        self.identify = mock.start()
        self.addCleanup(mock.stop)

    def observe(self, others=None):
        return boot.observe(KERNEL, others, f'BOOT_IMAGE=(hd0,gpt2)/vmlinuz-{RELEASE} root=UUID=private',
                            'GRUB_ENABLE_BLSCFG=true\nGRUB_CMDLINE_LINUX="iommu=pt root=UUID=private"',
                            'quiet amd_iommu=private', efivars=self.efi, boot=self.root)

    def test_loader_and_marker_presence_do_not_disclose_ids_or_paths(self):
        self.assertEqual(self.observe()['efi_markers'], [])
        for name in ('StubImageIdentifier', 'LoaderEntrySelected'):
            (self.efi / f'{name}-{boot.LOADER_GUID}').write_text('private')
        result = self.observe()
        self.assertEqual(result['efi_loader'], 'GRUB')
        self.assertEqual(result['efi_markers'], ['LoaderEntrySelected', 'StubImageIdentifier'])
        self.assertTrue(result['grub_enable_blscfg'])
        self.assertTrue(result['boot_image_matches_release'])
        self.assertNotIn('private', str(result))
        self.assertNotIn(str(self.root), str(result))

    def test_config_and_read_access_do_not_claim_verified_entries(self):
        (self.root / 'loader/entries').mkdir(parents=True)
        result = self.observe()
        self.assertEqual(result['grub_cmdline_linux'], ['iommu=pt'])
        self.assertEqual(result['etc_kernel_cmdline'], ['其他相关参数'])
        self.assertTrue(result['readable']['loader/entries'])
        self.assertFalse(result['readable']['grub2/grub.cfg'])
        self.assertNotIn('grub_bls', result)

    def test_loader_rejects_persistent_malformed_or_unrecognized_values(self):
        data = self.info.read_bytes()
        for raw in (b'', b'\x07' + data[1:], data[:-1], data[:-2], data + b'\0\0',
                    data[:4] + 'GRUB private\0'.encode('utf-16le'), data[:4] + b'\0\xd8'):
            self.info.write_bytes(raw)
            self.assertIsNone(boot.loader(self.efi))
        self.info.write_bytes(data[:4] + 'systemd-boot 262.2\0'.encode('utf-16le'))
        self.assertEqual(boot.loader(self.efi), 'systemd-boot')
        self.info.unlink()
        self.efi.rmdir()
        self.assertIsNone(self.observe()['efi_loader'])
        self.assertIsNone(self.observe()['efi_markers'])

    def test_boot_image_is_an_exact_label_before_separator(self):
        arg = 'BOOT_IMAGE=/vmlinuz-' + RELEASE
        self.assertTrue(boot.image_matches(f'{arg} -- BOOT_IMAGE=other', RELEASE))
        for line in (None, '', '-- ' + arg, arg + ' ' + arg, 'BOOT_IMAGE', '"' + arg + '"'):
            self.assertIsNone(boot.image_matches(line, RELEASE))
        for line in (arg + '.old', arg.replace('.', 'x'), 'BOOT_IMAGE=../../private', 'BOOT_IMAGE=/EFI/a.efi'):
            self.assertFalse(boot.image_matches(line, RELEASE))

    def test_grub_literals_are_not_shell_evaluation(self):
        key = 'GRUB_ENABLE_BLSCFG'
        line = key + '=true'
        self.assertEqual(boot.literal('# ' + line + '\n' + key + "='false'", key), 'false')
        for defaults in (None, '', line + '\n' + line, line + '; echo private', line + ' extra',
                         key + '=${variable}', key + '="true', key + '=`true`', key + '=$(true)'):
            self.assertIsNone(boot.literal(defaults, key))
        self.identify.assert_not_called()

    def test_saved_selector_is_not_auto_save_or_an_entry_id(self):
        result = boot.grub_defaults('GRUB_DEFAULT="saved"\nGRUB_SAVEDEFAULT=false')
        self.assertIs(result['grub_default_saved'], True)
        self.assertIs(result['grub_savedefault'], False)
        result = boot.grub_defaults('GRUB_DEFAULT=private-id\nGRUB_SAVEDEFAULT=true')
        self.assertIs(result['grub_default_saved'], False)
        self.assertIs(result['grub_savedefault'], True)
        self.assertNotIn('private-id', str(result))
        self.assertNotIn('saved_entry', result)

    def test_unknown_default_inputs_stay_unknown(self):
        for text in (None, '# GRUB_DEFAULT=saved', 'GRUB_DEFAULT=', 'GRUB_DEFAULT=$entry',
                     'GRUB_DEFAULT=saved\nGRUB_DEFAULT=0', 'GRUB_SAVEDEFAULT=other'):
            result = boot.grub_defaults(text)
            self.assertIsNone(result['grub_default_saved'])
            self.assertIsNone(result['grub_savedefault'])
        self.assertIs(boot.grub_defaults('GRUB_DEFAULT=0')['grub_default_saved'], False)

    def test_parameter_sources_keep_repetition_and_redact_conflicts(self):
        text = 'GRUB_CMDLINE_LINUX="root=UUID=private iommu=pt"\nGRUB_CMDLINE_LINUX_DEFAULT="quiet"'
        self.assertEqual(boot.source_args(boot.literal(text, 'GRUB_CMDLINE_LINUX')), ['iommu=pt'])
        args = boot.source_args('iommu=pt iommu=pt amd_iommu=private -- iommu=pt')
        self.assertEqual(args.count('iommu=pt'), 2)
        self.assertEqual(len(args), 3)
        self.assertNotIn('private', str(args))
        self.assertEqual(boot.source_args('quiet'), [])
        for line in (None, 'quiet\niommu=pt', '# iommu=pt', '$opts', '"iommu=pt"'):
            self.assertIsNone(boot.source_args(line))

    def test_identify_only_verified_copies_and_exact_arguments(self):
        for bad in ({'release': '../private'}, {'rpm_matches': None}, {'file_pairs': {'vmlinuz': False}},
                    {'rpm_matches': {'vmlinuz': 1}}, {'rpm_matches': {}}):
            self.assertIsNone(boot.image_type(KERNEL | bad, self.root))
        self.identify.assert_not_called()
        self.assertEqual(self.observe()['bootctl_types'], {RELEASE: 'pe'})
        self.identify.assert_called_once_with(
            ['/usr/bin/bootctl', '--no-pager', 'kernel-identify', str(self.root / f'vmlinuz-{RELEASE}')],
            stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, timeout=5)

    def test_unsupported_image_output_and_tool_failure_are_not_non_uki(self):
        for output in ('', 'pe\nprivate\n', 'pe\nuki\n', 'new-type'):
            self.identify.return_value = output
            self.assertIsNone(boot.image_type(KERNEL, self.root))
        for error in (OSError(), subprocess.TimeoutExpired('bootctl', 5), subprocess.CalledProcessError(1, 'bootctl')):
            self.identify.side_effect = error
            self.assertIsNone(boot.image_type(KERNEL, self.root))

    def test_installed_versions_are_independent_of_running_boot(self):
        self.identify.side_effect = ['pe\n', 'uki\n', 'unknown\n', 'addon\n']
        others = [KERNEL | {'release': name} for name in ('older', 'other', 'extra')]
        result = self.observe(others)
        self.assertEqual(result['bootctl_types'],
                         {RELEASE: 'pe', 'older': 'uki', 'other': 'unknown', 'extra': 'addon'})
        self.assertNotIn('uki', result)
        self.assertNotIn('grub_bls', result)
