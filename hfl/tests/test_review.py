"""The preflight consumes the live assessment, never an installer or a boot manager."""
from unittest import TestCase

from hfl import matcher, review
from hfl.tests import test_live


RUN = '7.3.10-300.fc45.x86_64'
NEXT = '7.3.11-300.fc45.x86_64'


class ReviewTest(TestCase):
    def setUp(self):
        self.host = test_live.LiveTest()
        self.host.setUp()
        kernel = self.host.complete_kernel()
        kernel['release'] = RUN
        self.other = dict(kernel, release=NEXT)
        self.layout = dict(efi_loader='GRUB', efi_markers=[], boot_image_matches_release=True,
                           bootctl_types={RUN: 'pe', NEXT: 'pe'}, etc_kernel_cmdline=['iommu=pt'],
                           grub_cmdline_linux=['iommu=pt'], grub_cmdline_linux_default=[])
        self.host.data.update(boot=self.layout, platform=matcher.HOST_PLATFORM, other_kernels=[self.other])
        self.host.readable(self.host.references['FRI-H56'], 2)

    def inspect(self, action='install', release=None):
        return review.assess(self.host.assess(), action, release)

    def test_public_observations_do_not_assert_default_ownership_or_consent(self):
        result = self.inspect()
        self.assertFalse(result.blocked)
        self.assertIn('默认', ''.join(result.pending))
        self.assertIn(RUN, result.files)
        self.assertIn('不重复', result.parameters)
        self.assertIn('GPIO 18', result.fixes)
        self.host.data['hook'] = '0.5.0'
        for action in review.ACTIONS:
            self.assertIn('0.5.0', self.inspect(action).blocked[0])
        self.host.data['machine']['cpu_model'] = 'unsupported'
        self.assertNotIn('/boot/', self.inspect().brief())
        self.assertFalse(self.inspect().fixes)

    def test_only_explicit_installed_targets_and_no_kernel_count_as_hfl_count(self):
        report = self.host.assess()
        self.assertEqual(review.targets(report, 'remove'), (NEXT,))
        for action, target in [('install', RUN), ('remove', RUN), ('remove', '7.3.11'),
                               ('update', '../private'), ('uninstall-all', NEXT), ('apply', None)]:
            with self.subTest(action=action), self.assertRaises(ValueError):
                review.assess(report, action, target)
        for bad in [dict(report, mode='dump'), dict(report, can_write=True)]:
            with self.assertRaises(ValueError):
                review.assess(bad, 'install')
        self.assertIn('数量未核实', self.inspect('uninstall-all').target)
        self.assertIn('归属', self.inspect('uninstall-all').parameters)
        self.assertIn('保留该内核', self.inspect('remove', NEXT).files)
        self.host.data['other_kernels'] = None
        self.assertEqual(review.targets(self.host.assess(), 'update'), ())

    def test_update_checks_each_target_and_distinguishes_unknown_from_uki(self):
        self.other['tdx_enable_symbols'] = []
        self.assertIn('目标内核', ''.join(self.inspect('update', NEXT).blocked))
        self.assertFalse(self.inspect().blocked)
        self.layout['bootctl_types'][NEXT] = 'uki'
        self.assertIn('镜像', ''.join(self.inspect('update', NEXT).blocked))
        self.layout['bootctl_types'][NEXT] = None
        self.assertIn('镜像', ''.join(self.inspect('update', NEXT).pending))
        self.host.data['kernel']['tdx_enable_symbols'] = []
        self.assertIn('运行内核', ''.join(self.inspect('update', NEXT).blocked))

    def test_only_update_can_consider_known_overlay(self):
        self.host.overlay()
        self.host.data['hook'] = 'absent'
        self.host.data['acpi']['sha256'] = {}
        self.host.data['acpi']['headers'] = {}
        self.host.data['acpi']['dsdt_oem_revision'] = None
        self.assertFalse(self.inspect('update', NEXT).blocked)
        self.assertIn('ACPI', ''.join(self.inspect('update', NEXT).pending))
        for action in ('install', 'remove', 'uninstall-all'):
            self.assertIn('原厂环境', ''.join(self.inspect(action).blocked))

    def test_only_new_install_can_propose_separately_confirmed_persistence(self):
        self.layout.update(etc_kernel_cmdline=[], grub_cmdline_linux=[])
        self.assertFalse(self.inspect().blocked)
        self.assertIn('另行确认', self.inspect().parameters)
        self.assertIn('只有新装', ''.join(self.inspect('update', NEXT).blocked))
        self.layout['grub_cmdline_linux'] = None
        self.assertIn('未知', ''.join(self.inspect().pending))
        self.layout['grub_cmdline_linux'] = ['iommu=pt']
        self.assertIn('冲突', ''.join(self.inspect().blocked))
        self.layout['etc_kernel_cmdline'] = ['private-data']
        self.assertNotIn('private-data', self.inspect().brief())
