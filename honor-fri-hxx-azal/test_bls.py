import tempfile
import unittest
from pathlib import Path
import bls


class TestBLS(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.boot = Path(tmp.name).resolve()
        folder = self.boot/'loader/entries'
        folder.mkdir(parents=True)
        self.entry = 'a'*32+'-'+bls.K
        self.source = folder/(self.entry+'.conf')
        self.test = folder/(bls.TAG+self.entry+'.conf')
        self.image = self.boot/bls.CPIO
        self.blob = b'synthetic-test-data'
        from unittest.mock import patch
        patcher = patch.object(bls, 'DIGEST', bls.sha256(self.blob).hexdigest())
        patcher.start()
        self.addCleanup(patcher.stop)
        self.raw = f'''title Fedora Linux ({bls.K}) 45 (Workstation Edition)
version {bls.K}
linux /vmlinuz-{bls.K}
initrd /initramfs-{bls.K}.img $tuned_initrd
options root=UUID=00000000-0000-0000-0000-000000000000 ro rootflags=subvol=root rhgb quiet iommu=pt $tuned_params
grub_users $grub_users
grub_arg --unrestricted
grub_class fedora
'''.encode()
        self.source.write_bytes(self.raw)

    def change(self,action,verify=lambda _:None):
        bls.change(self.boot,self.entry,self.blob,action,lambda _:None,verify)

    def clean(self):
        self.assertEqual(self.source.read_bytes(),self.raw)
        self.assertFalse(self.test.exists() or self.image.exists())

    def test_roundtrip(self):
        self.change('preview');self.clean()
        self.change('install')
        self.assertEqual(self.image.read_bytes(),self.blob)
        self.assertEqual(self.test.read_bytes().replace(b' [AZAL v0.2 TEST]',b'').replace(b'/'+bls.CPIO.encode()+b' ',b''),self.raw)
        with self.assertRaises(ValueError):self.change('install')
        self.change('remove');self.clean()

    def test_unrecognized(self):
        self.source.write_bytes(self.raw+b'initrd /other\n')
        with self.assertRaises(ValueError):self.change('install')
        self.assertFalse(self.image.exists())

    def test_formatting(self):
        for raw in (self.raw+b'\n', self.raw.replace(b'fedora\n',b'fedora \n'),
                    self.raw.replace(b'initrd /',b'initrd  /'),
                    b'# title ignored\n'+self.raw.replace(b'options ',b'options\t').replace(b'\n',b'\r\n')):
            out=bls.render(raw)
            self.assertEqual(out.replace(b' [AZAL v0.2 TEST]',b'').replace(b'/'+bls.CPIO.encode()+b' ',b''),raw)

    def test_changed_content(self):
        for raw in (self.raw.replace(b'iommu=pt',b'iommu=off'),self.raw+b'foo bar\n',
                    self.raw.replace(b'initrd /',b'initrd /other /'),self.raw.replace(b'grub_class fedora',b'')):
            with self.assertRaises(ValueError):bls.render(raw)

    def test_mismatch(self):
        self.blob += b'x'
        with self.assertRaises(ValueError):self.change('install')
        self.clean()

    def test_rollback(self):
        def fail(_):raise ValueError('verification failed')
        with self.assertRaises(ValueError):self.change('install',fail)
        self.clean()

    def test_foreign(self):
        self.test.write_bytes(b'foreign')
        for action in ('install','remove'):
            with self.assertRaises(ValueError):self.change(action)
        self.assertEqual(self.test.read_bytes(),b'foreign')

    def test_symlink(self):
        self.image.symlink_to(self.source)
        with self.assertRaises(ValueError):self.change('install')
        self.assertEqual(self.source.read_bytes(),self.raw)


if __name__=='__main__':unittest.main()
