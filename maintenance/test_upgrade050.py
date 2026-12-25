from unittest.mock import patch
import test_persist as t
import upgrade050 as u
import persist044 as old

p = u.p


class Upgrade(t.Persistent):
    def setUp(self):
        self.enterContext(patch.object(t, 'p', p))
        super().setUp()
        self.enterContext(patch.object(u, 'OLD', p.sha(b'old')))
        self.hook.write_bytes(b'old')
        stock, self.image, self.entry = p.targets(t.MID, u.K)
        self.base = self.bls / ('honor-044-' + stock.name)
        self.base.write_bytes(old.render(stock.read_bytes(), u.K))
        self.default = self.base.stem
        (self.boot / ('honor-044-' + u.K + '.cpio')).write_bytes(t.BLOB)
        self.trial = self.bls / ('honor-fan01-' + stock.name)
        f = p.fields(self.base.read_bytes())
        self.enterContext(patch.object(old, 'CPIO', p.sha(t.BLOB)))
        (self.boot / ('honor-fan01-' + u.K + '.cpio')).write_bytes(t.BLOB)
        f['title'] = f['title'].removesuffix(old.TITLE) + ' [HONOR FAN01 TEST]'
        f['initrd'] = f['initrd'].replace('/honor-044-', '/honor-fan01-', 1)
        self.trial.write_bytes(p.encode(f))

    def migrate(self):
        u.migrate(t.MID, t.BLOB, b'old', b'new', True)

    def test_migration(self):
        self.migrate()
        self.assertEqual(self.default, self.entry.stem)
        self.assertTrue(self.base.exists() and self.trial.exists())
        self.assertEqual(self.hook.read_bytes(), b'new')
        self.fedora(t.NEW)
        p.add(t.MID, t.NEW, t.BLOB)
        stock, _, entry = p.targets(t.MID, t.NEW)
        self.assertEqual(entry.read_bytes().count(p.GPIO.encode()), 1)
        stock.unlink()
        p.owned(t.MID, t.NEW, p.menu())

    def test_revert(self):
        before = p.menu()
        for fail in (True, False):
            self.fail = fail
            with patch.object(p, 'owned', side_effect=ValueError), self.assertRaises(ValueError):
                self.migrate()
            self.assertEqual(p.menu(), before)
            self.assertEqual(self.default, self.base.stem)
            self.assertEqual(self.hook.read_bytes(), b'old')
            self.assertFalse(self.image.exists())

    def test_overlay(self):
        self.assertEqual(p.sha(p.FAN), '3452d14c0b35fb5d41349d25074617b7b1bf71bddfa6c38ce301c9c31e80f679')
        self.assertEqual(p.cpio(b'fake').count(p.FAN), 1)
        self.assertNotIn(b'_FSL', p.FAN)
        self.assertIn(b'_FST', p.FAN)

    def test_foreign(self):
        self.trial.write_bytes(b'foreign')
        with self.assertRaises(ValueError):
            self.migrate()
        self.assertFalse(self.image.exists())


for name in vars(t.Persistent):
    if name.startswith('test_'):
        setattr(Upgrade, name, None)
