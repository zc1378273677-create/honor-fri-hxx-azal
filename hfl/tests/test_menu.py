"""Flat simulated menus only. Never store an AML-bearing archive in a fixture."""
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
import io
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import bls, menu, patch as core
from hfl.__main__ import ROOT, main, read_toml


FIX = ROOT / 'tests/fixtures'
DUMP = ROOT.parent / 'acpi-dump'
K = '7.3.10-300.fc45.x86_64'
MID = 'a' * 32
STOCK = f'{MID}-{K}.conf'
RESCUE = f'{MID}-0-rescue.conf'
ENTRY = 'hfl-' + STOCK
IMAGE = f'hfl-{K}.cpio'
BLOB = b'opaque test bytes, not firmware'
requires_dump = unittest.skipUnless((DUMP / 'dsdt.dat').is_file(), 'requires local historical dump')


class MenuTest(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(TemporaryDirectory())
        self.root = copytree(FIX / 'menu', Path(tmp) / 'private')
        self.stock = (self.root / STOCK).read_bytes()
        self.profile = read_toml(ROOT / 'profiles/fri-h56.toml')
        entry, additions = bls.render(self.stock, K, self.profile)
        self.candidate = core.Candidate('FRI-H56', BLOB, entry, additions)
        self.pair = {ENTRY: entry, IMAGE: BLOB}

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.root.iterdir()}

    def put(self, files):
        for name, data in files.items():
            (self.root / name).write_bytes(data)

    def compare(self):
        return menu.load(self.root, K).compare(self.candidate)

    def test_add_repeat_and_preserve_old_and_unrelated_files(self):
        legacy = (self.root / ('honor-050-' + STOCK)).read_bytes()
        for tag in ('honor-050-', 'honor-044-', 'honor-fan01-'):
            self.put({tag + STOCK: legacy.replace(b'honor-050-', tag.encode()), tag + K + '.cpio': BLOB})
        self.put({name.replace('7.3.10', '7.3.9'): data.replace(b'7.3.10', b'7.3.9')
                  for name, data in self.pair.items()})
        before = self.snapshot()
        self.assertEqual(self.compare(), {'state': 'absent', 'owned': False, 'action': 'would_create'})
        self.assertEqual(self.snapshot(), before)
        self.put(self.pair)
        for _ in range(2):
            self.assertEqual(self.compare(), {'state': 'identical', 'owned': True, 'action': 'unchanged'})
        self.assertEqual(self.snapshot(), before | self.pair)

    def test_neither_orphan_is_repaired(self):
        for name, data in self.pair.items():
            self.put({name: data})
            with self.subTest(name=name), self.assertRaises(menu.MenuError) as err:
                self.compare()
            self.assertEqual(err.exception.state, 'partial')
            self.assertEqual((self.root / name).read_bytes(), data)
            (self.root / name).unlink()

    def test_foreign_or_edited_even_with_same_title_and_archive_size(self):
        legacy = (self.root / ('honor-050-' + STOCK)).read_bytes()
        for name, data in [(ENTRY, legacy), (ENTRY, self.candidate.entry + b'\n'), (ENTRY, b''),
                           (ENTRY, self.candidate.entry.replace(b'quiet', b'debug')),
                           (IMAGE, BLOB[:-1] + b'!'), (IMAGE, b'')]:
            self.put(self.pair | {name: data})
            with self.subTest(name=name), self.assertRaises(menu.MenuError) as err:
                self.compare()
            self.assertEqual(err.exception.state, 'conflict')
            self.assertEqual((self.root / name).read_bytes(), data)

    def test_any_other_reference_even_before_creation_blocks_exclusive_ownership(self):
        before = self.snapshot()
        for existing in (False, True):
            if existing:
                self.put(self.pair)
            for name in (STOCK, RESCUE, 'honor-050-' + STOCK, 'other.CONF'):
                path = self.root / name
                path.write_bytes(before.get(name, b'') + b'# /' + IMAGE.encode() + b'\n')
                with self.subTest(name=name, existing=existing), self.assertRaises(menu.MenuError) as err:
                    self.compare()
                self.assertEqual(err.exception.state, 'shared')
                path.unlink()
                if name in before:
                    self.put({name: before[name]})

    def test_no_reverse_engineering_missing_stock_or_rescue(self):
        self.put(self.pair)
        for name in (STOCK, RESCUE):
            original = (self.root / name).read_bytes()
            (self.root / name).unlink()
            with self.assertRaisesRegex(menu.MenuError, '缺少'):
                self.compare()
            self.put({name: original + b'machine-id ' + b'b' * 32 + b'\n'})
            with self.assertRaisesRegex(menu.MenuError, 'machine-id'):
                self.compare()
            self.put({name: original})
        original = (self.root / RESCUE).read_bytes()
        for part in (b'/vmlinuz-', b'/initramfs-'):
            self.put({RESCUE: original.replace(part, b'/private-')})
            with self.assertRaisesRegex(menu.MenuError, 'Rescue'):
                self.compare()

    def test_aliases_links_and_unexpected_files_are_not_absence(self):
        for name in (ENTRY.upper(), IMAGE.upper(), 'nested', 'foreign.conf'):
            path = self.root / name
            path.write_bytes(b'')
            with self.subTest(name=name), self.assertRaises(menu.MenuError):
                self.compare()
            path.unlink()
        for name in (ENTRY, IMAGE, 'other.conf'):
            path = self.root / name
            path.symlink_to('missing')
            with self.assertRaises(OSError):
                self.compare()
            path.unlink()
            path.hardlink_to(self.root / STOCK)
            with self.assertRaises(menu.MenuError):
                self.compare()
            path.unlink()

    def test_only_explicit_simulation_and_strict_ids(self):
        path = self.root / 'menu.toml'
        raw = path.read_text()
        for text in (raw.replace('true', 'false'), raw.replace('= 1', '= true'), raw + 'extra = 1\n',
                     raw.replace(MID, MID.upper()), raw.replace(MID, '../private')):
            path.write_text(text)
            with self.assertRaises(menu.MenuError):
                self.compare()
        with self.assertRaises(menu.MenuError):
            menu.load(self.root, '../private')

    @requires_dump
    def test_project_install_then_repeat_and_update_on_three_targets(self):
        refs = read_toml(ROOT / 'references.toml')
        install, update = (read_toml(FIX / name) for name in ('install.toml', 'update.toml'))
        for version in ('7.3.8', '7.3.9', '7.3.10'):
            release = K.replace('7.3.10', version)
            stock = f'{MID}-{release}.conf'
            raw = self.stock.replace(K.encode(), release.encode())
            for sources, additions in ((install, ('iommu=pt',)), (update, ())):
                with self.subTest(release=release, stage=sources['stage']):
                    self.put({stock: raw.replace(b' iommu=pt', b'') if additions else raw})
                    sample = menu.load(self.root, release)
                    first = core.prepare(DUMP, sample.stock, release, [self.profile], refs, sources=sources)
                    self.assertEqual(first.system_additions, additions)
                    self.assertEqual(sample.compare(first)['state'], 'absent')
                    # Project the system-wide change and the pair in memory; never export the AML.
                    after = replace(sample, entries=sample.entries | {stock: raw, bls.TAG + stock: first.entry},
                                    archive=first.archive)
                    again = core.prepare(DUMP, after.stock, release, [self.profile], refs, sources=update)
                    self.assertEqual(again.system_additions, ())
                    self.assertEqual(after.compare(again)['action'], 'unchanged')

    @requires_dump
    @unittest.skipUnless((ROOT.parent / 'maintenance/persist050.py').is_file(), 'requires v0.5.0 source')
    def test_same_content_decision_as_v050_owned_in_memory(self):
        from maintenance import persist050 as old

        stock, image, entry = old.targets(MID, K)
        files = {stock: self.stock, entry: old.render(self.stock, K)}
        self.assertEqual(files[entry], (self.root / entry.name).read_bytes())
        blob = old.archive((DUMP / 'dsdt.dat').read_bytes())
        current = core.prepare(DUMP, self.stock, K, [self.profile], read_toml(ROOT / 'references.toml'))
        # No original boot file is opened; compare names and bytes after the HFL namespace change.
        with patch.object(old, 'checked') as checked:
            checked.return_value.read_bytes.return_value = blob
            (conf, data), (cpio, contents) = old.owned(MID, K, files)
            self.assertEqual(conf.name.replace(old.TAG, 'hfl-'), ENTRY)
            self.assertEqual(cpio.name.replace(old.TAG, 'hfl-'), IMAGE)
            data = data.replace(old.TAG.encode(), b'hfl-').replace(old.TITLE.encode(), b' [HFL 0.6.0]')
            before = menu.load(self.root, K)
            sample = replace(before, entries=before.entries | {ENTRY: data}, archive=contents)
            self.assertTrue(sample.compare(current)['owned'])
            with self.assertRaises(ValueError):
                old.owned(MID, K, files | {Path('other.conf'): image.name.encode()})

    def preview(self, status, *extra):
        argv = ['preview', '--dump', str(DUMP), '--target', K, '--menu', str(self.root), *extra]
        with (redirect_stdout(io.StringIO()) as out, patch('hfl.probe.collect') as collect,
              patch('subprocess.run') as run):
            self.assertEqual(main(argv), status)
            collect.assert_not_called()
            run.assert_not_called()
        result = json.loads(out.getvalue())
        self.assertFalse(result['can_write'])
        for private in ('private', MID, 'root=', '11111111', 'Workstation', 'quiet', 'opaque'):
            self.assertNotIn(private, out.getvalue())
        if status:
            self.assertFalse({'bls', 'cpio', 'system_additions', 'sources'} & result.keys())
        return result

    @requires_dump
    def test_cli_all_pair_states_and_redaction(self):
        sources = ['--sources', str(FIX / 'update.toml')]
        report = self.preview(0, *sources)
        self.assertEqual(report['cpio']['sha256'], core.H56_CPIO_SHA256)
        self.assertEqual(report['checks']['menu']['status'], 'pass')
        self.assertEqual(report['menu']['state'], 'absent')
        with patch.object(core, '_h56_archive', return_value=BLOB):
            for state, files in [('partial', {IMAGE: BLOB}), ('identical', self.pair),
                                 ('conflict', {ENTRY: b'private'}), ('shared', {'private.conf': self.candidate.entry})]:
                self.put(files)
                before = self.snapshot()
                result = self.preview(int(state != 'identical'), *sources)
                self.assertEqual(result['menu']['state'], state)
                self.assertEqual(result['menu']['owned'], state == 'identical')
                self.assertEqual(result['checks']['menu']['status'], 'pass' if state == 'identical' else 'blocked')
                self.assertEqual(self.snapshot(), before)

    def test_cli_requires_sources_and_never_falls_back_to_one_bls(self):
        self.assertEqual(self.preview(1)['checks']['menu']['status'], 'blocked')
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.preview(2, '--bls', str(FIX / 'fedora-45.conf'))
        (self.root / 'menu.toml').write_text('private = "')
        self.preview(2, '--sources', str(FIX / 'update.toml'))
