import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import honor as h
K='7.3.8-300.fc45.x86_64'
ID='a'*32+'-'+K
RAW=f'title Fedora Linux 45\nversion {K}\nlinux /vmlinuz-{K}\ninitrd /initramfs-{K}.img $tuned_initrd\noptions root=/dev/test ro quiet $tuned_params\ngrub_class fedora\n'.encode()
class Test(unittest.TestCase):
    def test_profiles(self):
        for arg in (b'',b'iommu=pt '):
            raw=RAW.replace(b'quiet ',b'quiet '+arg);data,name,_=h.render(raw,K)
            self.assertEqual(data.split().count(b'iommu=pt'),1)
            self.assertIn(b'initrd /'+name.encode()+b' /initramfs-',data)
            self.assertIn(b'$tuned_params',data)
    def test_conflicts(self):
        for arg in (b'iommu=off',b'iommu=pt iommu=pt',b'amd_iommu=off',b'iommu.passthrough=0',b'acpi=off',b'$kernelopts'):
            with self.assertRaises(ValueError):h.render(RAW.replace(b'quiet',arg),K)
        with self.assertRaises(ValueError):h.render(RAW+b'initrd /other\n',K)
        with self.assertRaises(ValueError):h.build(bytes(70363))
    @patch.object(h,'ARCHIVE',h.sha(h.cpio(b'simulated')))
    @patch.object(h,'build',return_value=b'simulated')
    def test_recovery(self,_):
        with tempfile.TemporaryDirectory() as t:
            b=Path(t).resolve();folder=b/'loader/entries';folder.mkdir(parents=True);src=folder/(ID+'.conf');src.write_bytes(RAW)
            def go(action,verify=lambda _:None):h.change(b,K,ID,b'',action,lambda _:None,verify)
            def fail(_):raise ValueError('rollback')
            with self.assertRaises(ValueError):go('install',fail)
            self.assertEqual(list(folder.iterdir()),[src]);self.assertEqual(list(b.iterdir()),[b/'loader'])
            go('install');self.assertEqual(src.read_bytes(),RAW)
            with self.assertRaises(ValueError):go('install')
            go('remove');self.assertEqual(list(folder.iterdir()),[src])
            target=folder/(h.TAG+ID+'.conf');target.write_bytes(b'foreign')
            with self.assertRaises(ValueError):go('remove')
            self.assertEqual(target.read_bytes(),b'foreign')
if __name__=='__main__':unittest.main()
