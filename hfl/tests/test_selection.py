"""Synthetic GRUB evidence only. Never run grubby or grub2-editenv."""
from contextlib import redirect_stdout
from dataclasses import replace
import io
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import bls, menu, patch as core, selection
from hfl.__main__ import ROOT, main, read_toml


FIX = ROOT / 'tests/fixtures'
DUMP = ROOT.parent / 'acpi-dump'
K = '7.3.10-300.fc45.x86_64'
SAMPLE = FIX / 'selection.toml'
requires_dump = unittest.skipUnless((DUMP / 'dsdt.dat').is_file(), 'requires local historical dump')


class SelectionTest(unittest.TestCase):
    def setUp(self):
        self.menu = menu.load(FIX / 'menu', K)
        self.sample = read_toml(SAMPLE)
        self.stock = self.menu.stock_id
        self.ids = self.sample['grubby_all']

    def with_entries(self, *ids):
        return replace(self.menu, entries=self.menu.entries | {i + '.conf': b'fixture' for i in ids})

    def test_stock_and_existing_hfl_only_without_changing_saved_entry(self):
        hfl = bls.TAG + self.stock
        snapshot = self.with_entries(hfl)
        for saved, kind in ((self.stock, 'stock'), (hfl, 'hfl')):
            sample = self.sample | {'saved_entry': saved, 'grubby_default': [saved], 'grubby_all': [hfl, *self.ids]}
            self.assertEqual(selection.verify(sample, snapshot), {'default': kind, 'entries': 4, 'action': 'preserve'})
            self.assertEqual(sample['saved_entry'], saved)

    def test_never_claim_rescue_legacy_another_release_or_dangling_default(self):
        other = self.stock.replace('7.3.10', '7.3.9')
        snapshot = self.with_entries(other)
        for saved in ('', '0', 0, 'saved', 'private', self.stock + '.conf', bls.TAG + self.stock,
                      'honor-050-' + self.stock, self.stock.split('-')[0] + '-0-rescue', other):
            sample = self.sample | {'saved_entry': saved, 'grubby_default': [saved], 'grubby_all': [*self.ids, other]}
            with self.subTest(saved=saved), self.assertRaises(selection.SelectionError):
                selection.verify(sample, snapshot)

    def test_explicit_config_and_complete_sample_only(self):
        for key in self.sample:
            sample = self.sample.copy()
            del sample[key]
            with self.subTest(missing=key), self.assertRaises(selection.SelectionError):
                selection.verify(sample, self.menu)
        for extra in ({'schema': True}, {'simulation': 1}, {'unknown': 'private'}, {'grub_enable_blscfg': False},
                      {'grub_default_saved': False}, {'grub_savedefault': True}, {'grub_savedefault': 0}):
            with self.subTest(extra=extra), self.assertRaises(selection.SelectionError):
                selection.verify(self.sample | extra, self.menu)

    def test_pending_choice_even_if_same_id_and_all_environment_overrides(self):
        for key in ('next_entry', 'prev_saved_entry', 'tmp_saved_entry', 'blsdir', 'menu_auto_hide'):
            for value in (self.stock, '0', ' ', False):
                with self.subTest(key=key), self.assertRaisesRegex(selection.SelectionError, key):
                    selection.verify(self.sample | {key: value}, self.menu)

    def test_grubby_counts_duplicates_and_cannot_hide_menu_aliases(self):
        for key in ('grubby_default', 'grubby_all'):
            for bad in (self.stock, [], [self.stock, self.stock], [self.stock, 1], [*self.ids, self.stock]):
                with self.subTest(key=key), self.assertRaises(selection.SelectionError):
                    selection.verify(self.sample | {key: bad}, self.menu)
        snapshot = self.with_entries('extra', 'EXTRA')
        with self.assertRaisesRegex(selection.SelectionError, '大小写'):
            selection.verify(self.sample | {'grubby_all': list(snapshot.entry_ids)}, snapshot)

    @unittest.skipUnless((ROOT.parent / 'maintenance/persist050.py').is_file(), 'requires v0.5.0 source')
    def test_v050_saved_and_verify_on_the_same_simulated_lists(self):
        from maintenance import persist050 as old

        files = {Path(i + '.conf'): b'fixture' for i in self.menu.entry_ids}
        cases = [{}, *({key: 'private'} for key in selection.EMPTY),
                 {'grubby_default': []}, {'grubby_default': [self.ids[1]]}, {'grubby_default': [self.stock] * 2},
                 {'grubby_all': self.ids[:-1]}, {'grubby_all': self.ids + ['extra']}, {'grubby_all': self.ids * 2}]
        for change in cases:
            sample = self.sample | change
            env = [f'{k}={sample[k]}' for k in ('saved_entry', *selection.EMPTY)]
            info = [[f'id="{i}"' for i in sample[k]] for k in ('grubby_default', 'grubby_all')]
            with (self.subTest(change=change), patch.object(old, 'menu', return_value=files),
                  patch.object(old, 'run', side_effect=[env, *info])):
                if change:
                    with self.assertRaises(ValueError):
                        old.verify(files, self.stock)
                    with self.assertRaises(selection.SelectionError):
                        selection.verify(sample, self.menu)
                else:
                    old.verify(files, self.stock)
                    self.assertEqual(selection.verify(sample, self.menu)['default'], 'stock')

    def preview(self, status, *args):
        argv = ['preview', '--target', K, '--dump', str(DUMP), '--sources', str(FIX / 'update.toml'), *args]
        with (redirect_stdout(io.StringIO()) as out, patch('hfl.probe.collect') as collect,
              patch('subprocess.run') as run):
            self.assertEqual(main(argv), status)
            collect.assert_not_called()
            run.assert_not_called()
        result = json.loads(out.getvalue())
        self.assertFalse(result['can_write'])
        for private in ('private', self.stock.split('-')[0], 'root=', '11111111', 'honor-050-'):
            self.assertNotIn(private, out.getvalue())
        if status:
            self.assertFalse({'selection', 'sources', 'bls', 'cpio', 'system_additions'} & result.keys())
        return result

    @requires_dump
    def test_cli_optional_selection_and_redacted_summary(self):
        args = ['--menu', str(FIX / 'menu')]
        unchecked = self.preview(0, *args)
        self.assertEqual(unchecked['checks']['selection']['status'], 'not_checked')
        self.assertNotIn('selection', unchecked)
        checked = self.preview(0, *args, '--selection', str(SAMPLE))
        self.assertEqual(checked['checks']['selection']['status'], 'pass')
        self.assertEqual(checked['selection'], {'default': 'stock', 'entries': 3, 'action': 'preserve'})
        self.assertEqual(checked['menu']['state'], 'absent')

    def test_cli_conflict_no_menu_or_bad_input_stops_before_build(self):
        with TemporaryDirectory() as tmp, patch.object(core, 'prepare') as prepare:
            path = Path(tmp) / 'private.toml'
            args = ['--menu', str(FIX / 'menu'), '--selection', str(path)]
            self.preview(2, *args)
            path.write_text('private = "')
            self.preview(2, *args)
            path.write_text(SAMPLE.read_text().replace('next_entry = ""', 'next_entry = "private"'))
            blocked = self.preview(1, *args)
            self.assertEqual(blocked['checks']['selection']['status'], 'blocked')
            self.preview(1, '--bls', str(FIX / 'fedora-45.conf'), '--selection', str(SAMPLE))
            prepare.assert_not_called()

    @requires_dump
    def test_hfl_default_cannot_bypass_ownership(self):
        with TemporaryDirectory() as tmp, patch.object(core, '_h56_archive', return_value=b'fake'):
            directory = copytree(FIX / 'menu', Path(tmp) / 'menu')
            path = Path(tmp) / 'selection.toml'
            hfl = bls.TAG + self.stock
            text = SAMPLE.read_text().replace(f'"{self.stock}"', f'"{hfl}"', 2)
            path.write_text(text.replace('grubby_all = [', f'grubby_all = ["{hfl}",'))
            args = ['--menu', str(directory), '--selection', str(path)]
            entry, _ = bls.render(self.menu.stock, K, read_toml(ROOT / 'profiles/fri-h56.toml'))
            (directory / (hfl + '.conf')).write_bytes(entry)
            self.assertEqual(self.preview(1, *args)['menu']['state'], 'partial')
            archive = directory / bls.archive_name(K)
            archive.write_bytes(b'private')
            self.assertEqual(self.preview(1, *args)['menu']['state'], 'conflict')
            archive.write_bytes(b'fake')
            self.assertEqual(self.preview(0, *args)['selection']['default'], 'hfl')
