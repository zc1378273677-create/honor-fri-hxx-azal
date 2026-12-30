"""Exercise real link/unlink and rollback only in an owned temporary directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import bls, entries, menu, patch as core
from hfl.__main__ import ROOT, read_toml


FIX = ROOT / 'tests/fixtures'
K = '7.3.10-300.fc45.x86_64'
NEXT = '7.3.11-300.fc45.x86_64'
MID = 'a' * 32
BLOB = b'non-bootable test data'


class EntryFiles(unittest.TestCase):
    def setUp(self):
        self.boot = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.bls = self.boot / 'loader/entries'
        self.bls.parent.mkdir(mode=0o755)
        self.bls.mkdir(mode=0o755)
        self.profile = read_toml(ROOT / 'profiles/fri-h56.toml')
        self.refs = read_toml(ROOT / 'references.toml')
        for path in (FIX / 'menu').glob('*.conf'):
            (self.bls / path.name).write_bytes(path.read_bytes())
        (self.bls / f'{MID}-{NEXT}.conf').write_bytes((FIX / 'fedora-45-update.conf').read_bytes())
        for path in self.bls.iterdir():
            path.chmod(0o600)
        (self.boot / f'honor-050-{K}.cpio').write_bytes(BLOB)
        self.image = self.boot / bls.archive_name(K)
        self.conf = self.bls / f'hfl-{MID}-{K}.conf'
        self.labels = []
        self.initial = self.snapshot()

    def snapshot(self):
        return {p: p.read_bytes() for p in self.boot.rglob('*') if p.is_file()}


class EntryTest(EntryFiles):
    def change(self, action='install', release=K, *, guard=lambda snapshot: True, label=None):
        def prepare(snapshot, versions):
            entry, additions = bls.render(snapshot.stock, release, self.profile)
            return {release: core.Candidate(self.profile['id'], BLOB, entry, additions)}
        return entries.reconcile(self.boot, MID, release, action=action, prepare=prepare,
                                 guard=lambda view, versions: guard(view), confirm=lambda *_: True,
                                 label=label or self.labels.append)

    def test_install_update_remove_do_not_replace_existing_entries(self):
        self.assertTrue(self.change())
        self.assertEqual(self.labels, [self.image, self.conf])
        for path in self.labels:
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(path.stat().st_nlink, 1)
        first = self.snapshot()
        self.assertFalse(self.change())
        self.assertTrue(self.change('update', NEXT))
        self.assertFalse(self.change('update', NEXT))
        self.assertTrue(self.change('remove', NEXT))
        self.assertEqual(self.snapshot(), first)
        self.assertTrue(self.change('remove'))
        self.assertFalse(self.change('remove'))
        self.assertEqual(self.snapshot(), self.initial)

    def test_failed_label_rolls_back_both_publication_steps(self):
        for fail in (self.image, self.conf):
            def label(path):
                if path == fail:
                    raise OSError('label failure')
            with self.assertRaises(OSError):
                self.change(label=label)
            self.assertEqual(self.snapshot(), self.initial)

    def test_removal_error_restores_entry_before_return(self):
        self.change()
        before = self.snapshot()
        discard = entries._discard

        def failing(path, data):
            if path == self.image:
                self.assertFalse(self.conf.exists())
                raise OSError('unlink failure')
            discard(path, data)

        with patch.object(entries, '_discard', failing), self.assertRaises(OSError):
            self.change('remove')
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.labels[-1], self.conf)

    def test_guard_and_conflicts_fail_closed(self):
        with self.assertRaises(menu.MenuError):
            self.change(guard=lambda snapshot: False)
        self.assertEqual(self.snapshot(), self.initial)
        self.change()
        with self.assertRaises(menu.MenuError):
            self.change('remove', guard=lambda snapshot: False)
        self.conf.write_bytes(b'foreign')
        before = self.snapshot()
        for action in ('install', 'remove'):
            with self.assertRaises(menu.MenuError):
                self.change(action)
        self.assertEqual(self.snapshot(), before)

    def test_concurrent_reference_preserves_new_archive(self):
        def insert_reference(path):
            (self.bls / 'other.conf').write_bytes(path.name.encode())
            (self.bls / 'other.conf').chmod(0o600)
        with self.assertRaises(menu.MenuError):
            self.change(label=insert_reference)
        self.assertTrue(self.image.exists())
        self.assertFalse(self.conf.exists())

    def test_no_clobber_dangling_link_or_late_foreign_file(self):
        self.image.symlink_to('missing')
        with self.assertRaises(menu.MenuError):
            self.change()
        self.assertTrue(self.image.is_symlink())
        self.image.unlink()
        self.conf.write_bytes(b'foreign')
        with self.assertRaises(FileExistsError):
            entries._publish(self.conf, b'new')
        self.assertEqual(self.conf.read_bytes(), b'foreign')

    def test_lock_and_incomplete_system_parameters(self):
        def locked(snapshot):
            with self.assertRaises(BlockingIOError):
                self.change()
            return False
        with self.assertRaises(menu.MenuError):
            self.change(guard=locked)
        source = self.bls / f'{MID}-{K}.conf'
        source.write_bytes(source.read_bytes().replace(b' iommu=pt', b''))
        with self.assertRaises(menu.MenuError):
            self.change()
        self.assertFalse(self.image.exists())
