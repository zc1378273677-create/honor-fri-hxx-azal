"""Exercise the 7.3.8 -> 7.3.9 boundary without accessing the host boot partition."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import honor as h
from test_honor import ID, K, RAW


OLD = '7.3.8-300.fc45.x86_64'
PRE = 'honor-042pre1-'


class Release(unittest.TestCase):
    def test_other_builds_are_not_targets(self):
        for kernel in (OLD, '7.3.9-301.fc45.x86_64', '7.3.10-300.fc45.x86_64'):
            with self.subTest(kernel=kernel):
                source = RAW.replace(K.encode(), kernel.encode())
                with self.assertRaisesRegex(ValueError, 'Unsupported kernel'):
                    h.check_platform(kernel, 'vendor_id : AuthenticAMD',
                                     ['CONFIG_ACPI_TABLE_UPGRADE=y'], False)
                with self.assertRaisesRegex(ValueError, 'Unsupported kernel'):
                    h.render(source, kernel)
                with self.assertRaises(ValueError):
                    h.render(source, K)

    def test_no_carry_over_from_old_entries(self):
        image = f'/initramfs-{K}.img'.encode()
        for replacement in (f'/{PRE}{OLD}.cpio /initramfs-{K}.img'.encode(),
                            f'/initramfs-{OLD}.img'.encode()):
            with self.subTest(initrd=replacement), self.assertRaisesRegex(ValueError, 'initrd'):
                h.render(RAW.replace(image, replacement), K, True)

    def test_same_archive_bytes_do_not_confer_ownership(self):
        # The AML did not change with the kernel. Both releases can have identical CPIOs.
        archive = h.cpio(b'fixture')
        with tempfile.TemporaryDirectory() as tmp, patch.object(h, 'ARCHIVE', h.sha(archive)), \
                patch.object(h, 'build', return_value=b'fixture'):
            boot = Path(tmp).resolve()
            entries = boot / 'loader/entries'
            entries.mkdir(parents=True)
            old_id = ID.replace(K, OLD)
            old_src = RAW.replace(K.encode(), OLD.encode())
            old_image = f'{PRE}{OLD}.cpio'
            original = {
                entries / (ID + '.conf'): RAW.replace(b'quiet', b'quiet iommu=pt'),
                entries / (old_id + '.conf'): old_src,
                entries / (PRE + old_id + '.conf'): old_src.replace(
                    b'initrd ', f'initrd /{old_image} '.encode()),
                boot / old_image: archive,
                entries / 'rescue.conf': b'title Fedora rescue\n',
            }
            for path, data in original.items():
                path.write_bytes(data)

            def snapshot():
                return {p: p.read_bytes() for p in boot.rglob('*') if p.is_file()}

            def change(action):
                h.change(boot, K, ID, b'', action, lambda _: None, lambda _: None, action != 'remove')

            change('preview')
            self.assertEqual(snapshot(), original)
            change('install')
            new_image = f'honor-042-{K}.cpio'
            new_entry = entries / ('honor-042-' + ID + '.conf')
            self.assertEqual(set(snapshot()) - set(original), {boot / new_image, new_entry})
            self.assertFalse((boot / new_image).samefile(boot / old_image))
            data = new_entry.read_text()
            self.assertIn('[HONOR 0.4.2 TDX TEST]', data)
            self.assertIn(f'initrd /{new_image} /initramfs-{K}.img $tuned_initrd\n', data)
            self.assertNotIn(OLD, data)
            self.assertEqual(data.split().count('iommu=pt'), 1)
            self.assertEqual(data.split().count(h.TDX), 1)
            change('remove')
            self.assertEqual(snapshot(), original)
