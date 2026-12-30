"""Sleep and guidance are bounded public observations, never a boot transaction."""
from copy import deepcopy
import json
import subprocess
import unittest
from unittest.mock import patch

from hfl import catalog, dashboard, matcher
from hfl.tests import test_live


K = '7.3.10-300.fc45.x86_64'


def trial():
    host = test_live.LiveTest()
    host.setUp()
    host.overlay()
    host.complete_kernel()['release'] = K
    host.data.update(platform=matcher.HOST_PLATFORM, hook='replaced', patches={K: {'HFL': 'visible', '0.5.0': 'visible'}})
    return host


def event(message, order, wall):
    return json.dumps(dict(MESSAGE='PM: ' + message, __MONOTONIC_TIMESTAMP=str(order),
                           __REALTIME_TIMESTAMP=str(wall * 1000000), _BOOT_ID='private-data'))


START = event('suspend entry (s2idle)', 10, 10)
DEVICE = event('resume devices took 0.432 seconds', 900010, 25654)
END = event('suspend exit', 1000010, 25655)


class SleepTest(unittest.TestCase):
    def test_wall_interval_not_clock_running_or_resume_phase(self):
        for sequence in ([START, DEVICE, END], [END, DEVICE, START]):
            self.assertEqual(dashboard.recent(sequence), (25645, 432))
        sleep = dashboard.Sleep(1, 0, 25645, 432)
        self.assertEqual((sleep.duration, sleep.resume, sleep.counts), ('7 小时 7 分', '432 毫秒', '1 / 0'))
        self.assertEqual(dashboard.Sleep(1, 0, 76).duration, '1 分 16 秒')
        self.assertEqual(dashboard.Sleep(1, 0, 9, 0).resume, '0 毫秒')
        self.assertEqual(dashboard.Sleep(1, 0, 9).duration, '9 秒')
        self.assertEqual(dashboard.Sleep().duration, '—')

    def test_ignore_older_resume_when_newest_record_has_no_timing(self):
        lines = [START, DEVICE, END, event('suspend entry (deep)', 3000000, 26000)]
        self.assertEqual(dashboard.recent(lines), (None, None))
        lines.append(event('suspend exit', 3200000, 26030))
        self.assertEqual(dashboard.recent(lines), (30, None))

    def test_incomplete_or_malformed_records_do_not_report_a_duration(self):
        for lines in ([], [DEVICE, END], [START, DEVICE], [START, END, 'bad'], ['{}', END],
                      [START, event('suspend exit', 100, 1)], [START, event('suspend exit', 10, 22)],
                      [START, event('resume devices took 45.123 seconds', 55, 11), event('suspend exit', 80, 17)],
                      [START, event('resume devices took 0x432 seconds', 55, 11), END],
                      [START, event('suspend exit', 999000000, 22)]):
            self.assertEqual(dashboard.recent(lines), (None, None))

    def test_current_boot_only_with_fixed_filter_and_no_journal_content_in_output(self):
        with (patch.object(dashboard.probe, 'read', side_effect=['1', '0', '1', '0']) as read,
              patch.object(subprocess, 'check_output', return_value='\n'.join([END, DEVICE, START])) as journal):
            sleep = dashboard.observe()
        self.assertEqual(sleep, dashboard.Sleep(1, 0, 25645, 432))
        self.assertNotIn('private-data', repr(sleep))
        self.assertEqual([c.args[0] for c in read.call_args_list],
                         ['/sys/power/suspend_stats/success', '/sys/power/suspend_stats/fail'] * 2)
        self.assertEqual(journal.call_count, 1)
        cmd, = journal.call_args.args
        self.assertEqual(cmd[:3], ['/usr/bin/journalctl', '-b', '-k'])
        self.assertEqual(cmd[cmd.index('-n')+1], '6')
        self.assertIn('--output-fields=MESSAGE', cmd)
        self.assertIn('^PM:', cmd[-1])
        self.assertLessEqual(journal.call_args.kwargs['timeout'], 4)

    def test_no_events_unknown_and_failures_do_not_query_or_claim_a_recent_success(self):
        with patch.object(subprocess, 'check_output') as journal:
            for raw, expect in ((['0', '0'], (0, 0)), (['2', '1'], (2, 1)),
                                (['na', '-4'], (None, None)), (['2', None], (2, None))):
                with patch.object(dashboard.probe, 'read', side_effect=raw):
                    self.assertEqual(dashboard.observe(), dashboard.Sleep(*expect))
            journal.assert_not_called()

    def test_journal_failure_or_racing_counts_never_reuse_earlier_time(self):
        with (patch.object(dashboard.probe, 'read', side_effect=['1', '0', '1', '0', '1', '1']),
              patch.object(subprocess, 'check_output', side_effect=[OSError(), '\n'.join([START, DEVICE, END])])):
            self.assertEqual(dashboard.observe(), dashboard.Sleep(1, 0))
            self.assertEqual(dashboard.observe(), dashboard.Sleep(1, 1))


class AdviceTest(unittest.TestCase):
    def setUp(self):
        self.host = trial()
        self.sleep = dashboard.Sleep(1, 0, 25645, 432)

    def test_guidance_is_not_a_second_assessment_or_a_write(self):
        report = self.host.assess()
        before = deepcopy(report)
        title, detail = dashboard.guidance(report, self.sleep)
        self.assertIn('已加载', title)
        self.assertNotIn('0.6.0', title)
        self.assertIn('暂缓', detail)
        self.assertEqual(report, before)
        self.assertIs(report['can_write'], False)
        self.assertIn('失败', dashboard.guidance(report, dashboard.Sleep(2, 1))[1])
        self.host.data['firmware']['bios_version'] = 'other'
        self.assertIn('诊断详情', dashboard.guidance(self.host.assess(), self.sleep)[1])

    def test_files_or_parked_plugin_do_not_imply_current_boot(self):
        self.host.data['log'] = None
        self.assertNotIn('已加载', dashboard.guidance(self.host.assess(), self.sleep)[0])
        self.host.data['machine']['cpu_model'] = 'unknown'
        self.assertIn('未匹配', dashboard.guidance(self.host.assess(), self.sleep)[0])
        self.host.setUp()
        self.host.complete_kernel()['release'] = K
        self.host.data.update(hook='replaced', patches={K: {'HFL': 'visible'}})
        title, note = dashboard.guidance(self.host.assess(), self.sleep)
        self.assertIn('未加载', title)
        self.assertIn('GRUB', note)

    def test_actual_verification_overrides_filenames_not_loaded_status(self):
        report = self.host.assess()
        for status, text in (('matched', '暂缓'), ('mismatch', '异常'), ('no-archive', '异常')):
            data = catalog.inventory(K, 'replaced', {K: {'HFL': status, '0.5.0': 'matched'}}, checked=True)
            title, detail = dashboard.guidance(report, self.sleep, data)
            self.assertIn('已加载', title)
            self.assertIn(text, detail)
        self.host.data['patches'][K].pop('0.5.0')
        self.assertIn('待核对', dashboard.guidance(self.host.assess(), self.sleep)[1])


class KernelStatusTest(unittest.TestCase):
    def test_green_is_only_for_confirmed_running_overlay(self):
        host = trial()
        report = host.assess()
        data = catalog.from_live(report)
        self.assertEqual(catalog.kernel_status(report, data, K)[1:], ('修补已加载', 'success'))
        self.assertIn('未核对', catalog.kernel_status(report, data, K)[0])
        data['versions'][K]['HFL'] = 'mismatch'
        text, badge, tone = catalog.kernel_status(report, data, K)
        self.assertIn('待核对', text)
        self.assertEqual(badge, '修补已加载')
        host.data['log'] = None
        self.assertEqual(catalog.kernel_status(host.assess(), data, K)[1:], ('状态待核实', 'warning'))

    def test_matching_pair_on_original_boot_is_not_active(self):
        host = test_live.LiveTest()
        host.setUp()
        host.complete_kernel()['release'] = K
        report = host.assess()
        data = catalog.inventory(K, 'absent', {K: {'HFL': 'matched'}}, checked=True, saved={'release': K, 'kind': 'HFL'})
        text, badge, tone = catalog.kernel_status(report, data, K)
        self.assertEqual(badge, '原厂启动')
        self.assertIn('已核对', text)
        self.assertNotEqual(tone, 'success')
        self.assertIn('HFL', catalog.saved_text(data))

    def test_inactive_archive_matching_missing_and_unknown_are_distinct(self):
        report = trial().assess()
        old = '7.3.9-300.fc45.x86_64'
        for checked, row, expect in [(False, {}, '未见'), (True, {}, '未发现'),
                                     (True, {'0.4.2': 'matched'}, '旧修补 0.4.2 启动项已核对'),
                                     (False, {'0.4.2': 'visible'}, '归档（未核对）'),
                                     (True, {'HFL': 'no-entry'}, '待核对')]:
            data = catalog.inventory(K, 'replaced', {K: {}, old: row}, checked=checked)
            text, badge, tone = catalog.kernel_status(report, data, old)
            self.assertIn(expect, text)
            self.assertIn(badge, ('未运行', '文件异常'))
            self.assertNotEqual(tone, 'success')
            self.assertNotIn('已加载', text)

    def test_backup_is_not_presented_as_a_second_active_entry(self):
        tags = {'HFL': 'matched', '0.5.0': 'matched', 'FAN01': 'matched', '0.4.3': 'mismatch'}
        data = catalog.inventory(K, 'replaced', {K: tags}, checked=True)
        text = str(catalog.patch_details(data, K))
        self.assertIn('回退备份', text)
        self.assertIn('另有旧版', text)
        self.assertIn('内容不符', text)
        self.assertIn('回退备份', catalog.brief(data))
