"""Parameter inheritance using synthetic Fedora inputs, never the host configuration."""
from contextlib import redirect_stdout
import io
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from hfl import bls, boot
from hfl.__main__ import ROOT, main, read_toml
from hfl.sources import SourceError


FIXTURES = ROOT / 'tests/fixtures'
K = '7.3.10-300.fc45.x86_64'
NEXT = '7.3.11-300.fc45.x86_64'
DUMP = ROOT.parent / 'acpi-dump'


class SourcesTest(unittest.TestCase):
    def setUp(self):
        self.profile = read_toml(ROOT / 'profiles/fri-h56.toml')
        self.fresh = (FIXTURES / 'fedora-45.conf').read_bytes()
        self.existing = self.fresh.replace(b'quiet', b'quiet iommu=pt')
        self.install = read_toml(FIXTURES / 'install.toml')
        self.update = read_toml(FIXTURES / 'update.toml')

    def render(self, sample, raw=None):
        return bls.render(raw if raw is not None else self.fresh, K, self.profile, sources=sample)

    def test_independent_inputs_install_and_update_matrix(self):
        for stage, entry, kernel, grub in product(('install', 'update'), (0, 1), (0, 1), (0, 1)):
            with self.subTest(stage=stage, bls=entry, kernel=kernel, grub=grub):
                sample = self.install | {'stage': stage}
                if kernel:
                    sample['kernel_cmdline'] = self.update['kernel_cmdline']
                if grub:
                    sample['grub_cmdline_linux'] = self.update['grub_cmdline_linux']
                raw = self.existing if entry else self.fresh
                entry_only = stage == 'install' and entry and not kernel and not grub
                if not entry_only and (not (entry == kernel == grub) or (stage == 'update' and not entry)):
                    with self.assertRaises(SourceError):
                        self.render(sample, raw)
                    continue
                candidate, additions = self.render(sample, raw)
                self.assertEqual(additions, () if kernel else ('iommu=pt',))
                self.assertEqual(boot.relevant_args(bls.fields(candidate)['options']).count('iommu=pt'), 1)

    def test_update_never_treated_as_a_new_install_even_if_all_sources_lost_pt(self):
        with self.assertRaisesRegex(SourceError, '未继承'):
            self.render(self.install | {'stage': 'update'})

    def test_grubby_appended_option_keeps_position_and_rejects_other_variables(self):
        appended = self.fresh.replace(b'$tuned_params', b'$tuned_params iommu=pt')
        result, additions = self.render(self.install, appended)
        self.assertEqual(additions, ('iommu=pt',))
        self.assertIn(b'quiet $tuned_params iommu=pt\n', result)
        for token in (b'$kernelopts', b'$tuned_params $tuned_params', b'other', b'iommu=off'):
            with self.assertRaises(ValueError):
                self.render(self.install, appended.replace(b'$tuned_params', token))

    def test_default_and_linux_contribute_to_one_grub_line_only(self):
        sample = self.update | {'grub_cmdline_linux_default': 'iommu=pt'}
        with self.assertRaisesRegex(SourceError, 'GRUB 参数重复'):
            self.render(sample, self.existing)
        sample['grub_cmdline_linux'] = 'rhgb quiet'
        self.assertEqual(self.render(sample, self.existing)[1], ())

    def test_each_source_rejects_conflicts_and_ambiguous_syntax(self):
        for name in ('kernel_cmdline', 'grub_cmdline_linux', 'grub_cmdline_linux_default'):
            for arg in ('iommu=pt iommu=pt', 'iommu=off', 'iommu.passthrough=0', 'amd-iommu=off',
                        'initcall-blacklist=tdx_enable', 'gpiolib_acpi.ignore_wake=AMDI0030:00@18',
                        'acpi.ec_no_wakeup=1', 'initrd=/private', 'BOOT_IMAGE=/private', '-- iommu=pt',
                        '$kernelopts', 'quiet\nother', '"iommu=pt"', 'quiet;echo', '$(true)', 1):
                with self.subTest(name=name, arg=arg), self.assertRaises(SourceError):
                    self.render(self.install | {name: arg})

    def test_cmdline_must_match_stock_words_before_projection(self):
        line = self.install['kernel_cmdline']
        self.assertEqual(self.render(self.install | {'kernel_cmdline': '  ' + line + ' '}),
                         self.render(self.install))
        for value in ('', line.replace('11111111', 'aaaaaaaa'), line.replace('quiet', '')):
            with self.assertRaisesRegex(SourceError, '不一致'):
                self.render(self.install | {'kernel_cmdline': value})

    def test_grub_may_trigger_sync_or_inject_extra_parameters_and_images(self):
        plain = self.fresh.replace(b' $tuned_initrd', b'').replace(b' $tuned_params', b'')
        for key, value in (('grub_newer', True), ('grub_newer', 0), ('tuned_params', 'iommu=pt'),
                           ('tuned_params', 'quiet'), ('tuned_initrd', '/private'), ('early_initrd', '/other')):
            for raw in (self.fresh, plain):
                with self.subTest(key=key), self.assertRaises(SourceError):
                    self.render(self.install | {key: value}, raw)

    def test_strict_explicit_sample_no_implicit_empty_environment(self):
        for key in self.install:
            with self.subTest(missing=key), self.assertRaises(SourceError):
                self.render({k: v for k, v in self.install.items() if k != key})
        for extra in ({'schema': True}, {'simulation': 1}, {'stage': 'other'}, {'path': '/private'}):
            with self.assertRaises(SourceError):
                self.render(self.install | extra)

    def preview(self, bls_file, target, sources, status):
        argv = ['preview', '--dump', str(DUMP), '--bls', str(FIXTURES / bls_file), '--target', target,
                '--sources', str(sources)]
        with (redirect_stdout(io.StringIO()) as out, patch('hfl.probe.collect') as collect,
              patch('subprocess.run') as run):
            self.assertEqual(main(argv), status)
            collect.assert_not_called()
            run.assert_not_called()
        result = json.loads(out.getvalue())
        self.assertFalse(result['can_write'])
        for sensitive in ('11111111', 'root=', 'quiet', 'private'):
            self.assertNotIn(sensitive, out.getvalue())
        return result

    @unittest.skipUnless((DUMP / 'dsdt.dat').is_file(), 'requires the local historical dump')
    def test_preview_new_install_preserve_and_new_kernel(self):
        install = self.preview('fedora-45.conf', K, FIXTURES / 'install.toml', 0)
        update = self.preview('fedora-45-update.conf', NEXT, FIXTURES / 'update.toml', 0)
        entry = self.preview('fedora-45-update.conf', NEXT, FIXTURES / 'install.toml', 0)
        self.assertEqual(entry['sources']['iommu_pt'], 'would_persist_entry')
        self.assertEqual(entry['system_additions'], ['iommu=pt'])
        self.assertEqual(entry['bls']['relevant_args'].count('iommu=pt'), 1)
        self.assertEqual(install['sources']['iommu_pt'], 'would_add')
        self.assertEqual(update['sources']['iommu_pt'], 'inherited')
        self.assertEqual(install['system_additions'], ['iommu=pt'])
        self.assertEqual(update['system_additions'], [])
        self.assertEqual(update['checks']['sources']['status'], 'pass')
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sample.toml'
            path.write_text((FIXTURES / 'update.toml').read_text().replace('"update"', '"install"'))
            result = self.preview('fedora-45-update.conf', NEXT, path, 0)
        self.assertEqual(result['sources']['iommu_pt'], 'preserve')
        self.assertEqual(result['system_additions'], [])

    @unittest.skipUnless((DUMP / 'dsdt.dat').is_file(), 'requires the local historical dump')
    def test_conflict_stops_before_archive_and_does_not_disclose_sources(self):
        with patch('hfl.patch._h56_archive') as archive, TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sample.toml'
            path.write_text((FIXTURES / 'install.toml').read_text().replace('tuned_params = ""',
                                                                          'tuned_params = "private"'))
            for fixture in (FIXTURES / 'update.toml', path):
                result = self.preview('fedora-45.conf', K, fixture, 1)
                self.assertEqual(result['checks']['sources']['status'], 'blocked')
                self.assertFalse({'bls', 'cpio', 'system_additions'} & result.keys())
            archive.assert_not_called()

    def test_unreadable_or_malformed_sources_do_not_downgrade_to_bls_only(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'private.toml'
            self.preview('fedora-45.conf', K, path, 2)
            path.write_text('private = "')
            self.preview('fedora-45.conf', K, path, 2)
            link = Path(tmp) / 'link.toml'
            link.symlink_to(FIXTURES / 'install.toml')
            self.preview('fedora-45.conf', K, link, 2)
