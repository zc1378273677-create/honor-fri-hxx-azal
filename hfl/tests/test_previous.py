"""Two disposable BLS snapshots. No firmware, boot manager or host menu in the fixtures."""
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
from shutil import copyfile, copytree
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import bls, menu, patch as core, previous, selection
from hfl.__main__ import ROOT, main, read_toml


FIX = ROOT / 'tests/fixtures'
DUMP = ROOT.parent / 'acpi-dump'
K = '7.3.10-300.fc45.x86_64'
NEXT = '7.3.11-300.fc45.x86_64'
MID = 'a' * 32
STOCK = f'{MID}-{K}.conf'
OLD = 'honor-050-' + STOCK
RESCUE = f'{MID}-0-rescue.conf'


class PreviousTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.before = copytree(FIX / 'menu', self.root / 'private-before')
        self.after = copytree(FIX / 'menu', self.root / 'private-after')
        self.record = copyfile(FIX / 'menu-before.toml', self.before / 'menu.toml')
        copyfile(FIX / 'fedora-45-update.conf', self.after / f'{MID}-{NEXT}.conf')
        self.sources = read_toml(FIX / 'update.toml')
        self.choice = read_toml(FIX / 'selection-update.toml')

    def pin(self, name):
        digest = sha256((self.before / name).read_bytes()).hexdigest()
        self.record.write_text((FIX / 'menu/menu.toml').read_text() +
                               f'stable_entry = "{Path(name).stem}"\nstable_sha256 = "{digest}"\n')

    def compare(self, target=NEXT):
        current = menu.load(self.after, target)
        # Model a fresh ALL read, even if the package manager just removed an old entry.
        choice = self.choice | {'grubby_all': list(current.entry_ids)}
        selection.verify(choice, current)
        return previous.verify(self.before, current, self.sources, choice)

    def test_new_default_is_not_the_last_stable_and_old_archives_are_not_opened(self):
        for directory in (self.before, self.after):
            (directory / f'honor-050-{K}.cpio').write_bytes(b'opaque')
        with patch.object(menu, 'read_file', wraps=menu.read_file) as read:
            self.assertEqual(self.compare(), {'state': 'unchanged', 'stable': 'honor_050', 'release': K,
                                             'checked_bls': 3, 'is_default': False})
        paths = [call.args[0] for call in read.call_args_list]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertFalse(any(p.suffix == '.cpio' for p in paths))

    def test_stock_is_counted_once_and_full_id_not_type_decides_default(self):
        self.pin(STOCK)
        result = self.compare()
        self.assertEqual(result['checked_bls'], 2)
        self.assertFalse(result['is_default'])  # stock -> stock but on a new kernel
        self.choice = read_toml(FIX / 'selection.toml')
        self.assertTrue(self.compare(K)['is_default'])

    def test_explicit_hfl_and_unrelated_menu_changes(self):
        profile = read_toml(ROOT / 'profiles/fri-h56.toml')
        data, _ = bls.render((self.before / STOCK).read_bytes(), K, profile)
        for directory in (self.before, self.after):
            (directory / (bls.TAG + STOCK)).write_bytes(data)
        self.pin(bls.TAG + STOCK)
        (self.before / 'other.conf').write_bytes(b'unrelated')
        self.assertEqual(self.compare()['stable'], 'hfl')

    def test_same_name_even_a_comment_change_stops(self):
        for name in (OLD, STOCK, RESCUE):
            path = self.after / name
            original = path.read_bytes()
            path.write_bytes(original + b'# changed\n')
            with self.subTest(name=name), self.assertRaises(previous.PreviousError) as err:
                self.compare()
            self.assertEqual(err.exception.state, 'changed')
            path.write_bytes(original)

    def test_disappearance_or_rename_even_if_grubby_still_agrees(self):
        for name in (OLD, STOCK):
            path = self.after / name
            renamed = path.rename(self.after / 'renamed.conf')
            with self.subTest(name=name), self.assertRaises(previous.PreviousError) as err:
                self.compare()
            self.assertEqual(err.exception.state, 'missing')
            renamed.rename(path)
        (self.after / RESCUE).unlink()
        with self.assertRaisesRegex(menu.MenuError, 'Rescue'):
            self.compare()

    def test_no_default_inference_or_repinning_changed_files(self):
        original = self.record.read_text()
        for bad in ((FIX / 'menu/menu.toml').read_text(), original.replace(MID, 'b' * 32),
                    original.replace('honor-050-', '../private'), original.replace('true', 'false')):
            self.record.write_text(bad)
            with self.assertRaises(previous.PreviousError):
                self.compare()
        self.record.write_text(original)
        for directory in (self.before, self.after):
            path = directory / OLD
            path.write_bytes(path.read_bytes() + b'# changed in both\n')
        with self.assertRaisesRegex(previous.PreviousError, 'SHA-256'):
            self.compare()

    def test_matching_hash_does_not_make_wrong_entry_a_valid_baseline(self):
        self.pin(RESCUE)
        with self.assertRaises(previous.PreviousError):
            self.compare()
        original = (self.before / OLD).read_bytes()
        for token in (b'version ', b'/vmlinuz-', b'/honor-050-'):
            for directory in (self.before, self.after):
                (directory / OLD).write_bytes(original.replace(token, b'private'))
            self.pin(OLD)
            with self.subTest(token=token), self.assertRaises(previous.PreviousError):
                self.compare()

    def test_missing_original_or_ambiguous_previous_id(self):
        alias = self.before / OLD.upper()
        alias.write_bytes(b'private')
        with self.assertRaises(previous.PreviousError):
            self.compare()
        alias.unlink()
        (self.before / STOCK).unlink()
        with self.assertRaises(previous.PreviousError):
            self.compare()

    @unittest.skipUnless((ROOT.parent / 'maintenance/persist050.py').is_file(), 'requires v0.5.0 source')
    def test_v050_verify_with_only_the_new_stock_entry_added_to_expected(self):
        from maintenance import persist050 as old

        def files(directory):
            return {Path(p.name): p.read_bytes() for p in directory.glob('*.conf')}

        default = self.choice['saved_entry']
        added = Path(default + '.conf')
        expected = files(self.before) | {added: (self.after / added).read_bytes()}

        def verify_both(changed=False):
            actual = files(self.after)
            info = [[f'id="{default}"'], [f'id="{p.stem}"' for p in actual]]
            with (patch.object(old, 'menu', return_value=actual), patch.object(old, 'saved', return_value=default),
                  patch.object(old, 'run', side_effect=info)):
                if changed:
                    with self.assertRaises(ValueError):
                        old.verify(expected, default)
                    with self.assertRaises(menu.MenuError):
                        self.compare()
                else:
                    old.verify(expected, default)
                    self.assertEqual(self.compare()['state'], 'unchanged')

        verify_both()
        for name in (OLD, STOCK, RESCUE):
            with self.subTest(name=name):
                path = self.after / name
                path.write_bytes(expected[Path(name)] + b'# edited\n')
                verify_both(changed=True)
                path.unlink()
                verify_both(changed=True)
                path.write_bytes(expected[Path(name)])

    def preview(self, status, *, stage='update', choice='selection-update.toml'):
        args = ['preview', '--dump', str(DUMP), '--target', NEXT, '--menu', str(self.after),
                '--previous-menu', str(self.before), '--sources', str(FIX / f'{stage}.toml')]
        if choice:
            args.extend(['--selection', str(FIX / choice)])
        with (redirect_stdout(io.StringIO()) as out, patch('hfl.probe.collect') as collect,
              patch('subprocess.run') as run):
            self.assertEqual(main(args), status)
            collect.assert_not_called()
            run.assert_not_called()
        report = json.loads(out.getvalue())
        self.assertFalse(report['can_write'])
        for private in (MID, 'private', 'root=', '11111111', 'stable_sha256', 'honor-050-'):
            self.assertNotIn(private, out.getvalue())
        if status:
            self.assertFalse({'selection', 'menu', 'sources', 'cpio', 'bls', 'system_additions'} & report.keys())
        return report

    @unittest.skipUnless((DUMP / 'dsdt.dat').is_file(), 'requires local historical dump')
    def test_cli_reports_only_the_comparison_and_current_choice(self):
        report = self.preview(0)
        self.assertEqual(report['checks']['previous']['status'], 'pass')
        self.assertEqual(report['previous'], self.compare())
        self.assertEqual(report['selection']['default'], 'stock')
        self.assertEqual(report['target'], NEXT)
        self.assertEqual(report['checks']['initramfs']['status'], 'not_checked')

    def test_cli_no_downgrade_on_wrong_phase_stale_selection_or_tampering(self):
        with patch.object(core, 'prepare') as build:
            for options in ({'stage': 'install'}, {'choice': None}):
                self.assertEqual(self.preview(1, **options)['checks']['previous']['status'], 'blocked')
            self.assertEqual(self.preview(1, choice='selection.toml')['checks']['selection']['status'], 'blocked')
            (self.after / OLD).write_bytes(b'private')
            self.assertEqual(self.preview(1)['previous']['state'], 'changed')
            self.record.unlink()
            self.preview(2)
            build.assert_not_called()
