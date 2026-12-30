"""Run the actual v0.5.0 and HFL builders, never a boot manager or installed plug-in."""
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import __main__ as cli
from hfl import __version__, comparison, config


ROOT = config.ROOT.parent
DUMP = ROOT / 'acpi-dump'


def measure():
    return json.loads(subprocess.check_output([sys.executable, '-I', '-B',
                                              str(config.ROOT / 'packaging/compare050.py')], timeout=15))


class PublicComparisonTest(unittest.TestCase):
    def test_archived_measurements_work_without_maintainer_inputs(self):
        data = comparison.load()
        self.assertEqual(data['version'], __version__)
        self.assertEqual(data['payload']['cpio']['size'], 71680)
        self.assertEqual(data['stock_tables'], 27)
        self.assertEqual(data['bls']['changed_fields'], ['initrd', 'title'])
        self.assertIs(data['can_write'], False)
        self.assertIn('历史样本', comparison.brief(data))


@unittest.skipUnless((DUMP / 'dsdt.dat').is_file() and (ROOT / 'maintenance/persist050.py').is_file(),
                     'requires project historical inputs')
class ComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = measure()

    def test_actual_generator_outputs_and_bls_delta(self):
        data = self.result
        self.assertEqual((data['baseline'], data['version']), ('0.5.0', __version__))
        self.assertIs(data['can_write'], False)
        for item, length in [('dsdt', 70413), ('fan', 242), ('cpio', 71680)]:
            pair = data['payload'][item]
            self.assertIs(pair['identical'], True)
            self.assertEqual(pair['size'], length)
            self.assertEqual(pair['old_sha256'], pair['sha256'])
        self.assertEqual(data['bls']['changed_fields'], ['initrd', 'title'])
        self.assertEqual(data['bls']['missing_pt'], ['reject', 'requires_separate_consent'])
        self.assertEqual(data['bls']['relevant_args'].count('iommu=pt'), 1)
        self.assertIs(data['bls']['same_options'], True)

    def test_redacted_cli_does_not_run_a_probe_or_build(self):
        with (patch.object(Path, 'read_text', return_value=json.dumps(self.result)),
              patch.object(cli, 'inspect_live') as live, patch('subprocess.run') as run):
            for flags in ([], ['--json']):
                with redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(cli.main(['compare', *flags]), 0)
                if flags:
                    self.assertEqual(json.loads(out.getvalue()), self.result)
                for private in ['root=', 'UUID', '11111111', 'aaaaaaaaaaaaaaaa', str(ROOT), 'quiet']:
                    self.assertNotIn(private, out.getvalue())
            live.assert_not_called()
            run.assert_not_called()

    def test_stale_or_different_build_cannot_be_displayed_as_identical(self):
        source = self.result
        for edit in (lambda x: x.update(version='old'), lambda x: x.update(can_write=True),
                     lambda x: x['payload']['cpio'].update(sha256='0' * 64),
                     lambda x: x['payload']['dsdt'].update(identical=False),
                     lambda x: x['bls'].update(same_options=False)):
            changed = deepcopy(source)
            edit(changed)
            with patch.object(Path, 'read_text', return_value=json.dumps(changed)), self.assertRaises(ValueError):
                comparison.load()

    def test_rebuild_does_not_publish_the_archive_or_accept_missing_tables(self):
        with (TemporaryDirectory() as tmp, patch.object(Path, 'write_bytes') as write,
              patch('subprocess.run') as run):
            self.assertEqual(comparison.rebuild(DUMP, self.result), 71680)
            with self.assertRaises(ValueError):
                comparison.rebuild(Path(tmp), self.result)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            write.assert_not_called()
            run.assert_not_called()
