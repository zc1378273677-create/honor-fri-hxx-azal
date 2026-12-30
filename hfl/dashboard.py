"""Read-only home page. No authorization, background service or persistent history."""
from dataclasses import dataclass
import json
import re
import subprocess

from . import probe


@dataclass(frozen=True)
class Sleep:
    success: int | None = None
    failed: int | None = None
    seconds: int | None = None
    devices_ms: int | None = None

    @property
    def duration(self):
        if self.seconds is None:
            return '—'
        hours, remaining = divmod(self.seconds, 3600)
        if hours:
            return f'{hours} 小时 {remaining // 60} 分'
        if remaining >= 60:
            return f'{remaining // 60} 分 {remaining % 60} 秒'
        return f'{remaining} 秒'

    @property
    def counts(self):
        return ' / '.join('—' if n is None else str(n) for n in (self.success, self.failed))

    @property
    def resume(self):
        return '—' if self.devices_ms is None else f'{self.devices_ms} 毫秒'


ENTRY = r'PM: suspend entry \((s2idle|shallow|deep)\)'
DEVICES = r'PM: resume devices took ([0-9]{1,5})\.([0-9]{3}) seconds'
EXIT = 'PM: suspend exit'


def _event(line):
    record = json.loads(line)
    if (not isinstance(record, dict) or not isinstance(record.get('MESSAGE'), str)
            or not all(re.fullmatch('[0-9]{1,20}', str(record.get(key)))
                       for key in ('__MONOTONIC_TIMESTAMP', '__REALTIME_TIMESTAMP'))):
        raise ValueError('incomplete journal record')
    return int(record['__MONOTONIC_TIMESTAMP']), int(record['__REALTIME_TIMESTAMP']), record['MESSAGE']


def recent(lines):
    """Keep only a single complete entry→exit pair. Never borrow an earlier resume."""
    try:
        rows = sorted(_event(line) for line in lines)
    except (ValueError, TypeError, RecursionError):
        return None, None
    if len(rows) < 2 or rows[-1][2] != EXIT:
        return None, None
    start = -2
    devices = re.fullmatch(DEVICES, rows[start][2])
    if devices:
        start -= 1
    if len(rows) < -start or not re.fullmatch(ENTRY, rows[start][2]):
        return None, None
    pair = rows[start:]
    if any(a[0] >= b[0] or a[1] >= b[1] for a, b in zip(pair, pair[1:])):
        return None, None
    # Wall time includes sleep. Device resume is only one kernel phase.
    delta = pair[-1][1] - pair[0][1]
    ms = int(devices[1]) * 1000 + int(devices[2]) if devices else None
    if delta < pair[-1][0] - pair[0][0] - 1_000_000 or (ms and ms * 1000 > delta):
        return None, None
    return (delta + 500_000) // 1_000_000, ms


def _count(name):
    raw = probe.read('/sys/power/suspend_stats/' + name)
    return int(raw) if re.fullmatch('[0-9]{1,10}', raw or '') else None


def observe():
    success, failed = _count('success'), _count('fail')
    # Suspend exit is also logged after a failed attempt. Counters alone don't
    # identify which cycle failed; in that case do not report a successful duration.
    if not success or failed != 0:
        return Sleep(success, failed)
    try:
        raw = subprocess.check_output(
            ['/usr/bin/journalctl', '-b', '-k', '--no-pager', '-o', 'json', '--output-fields=MESSAGE',
             '-n', '6', '-g', r'^PM: (suspend entry |resume devices took |suspend exit$)'],
            stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, timeout=4)
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return Sleep(success, failed)
    counts = _count('success'), _count('fail')
    if counts != (success, failed):
        return Sleep(*counts)
    return Sleep(success, failed, *recent(raw.splitlines()))


def guidance(report, sleep, inventory=None, *, pins=()):
    """One next step, never a decision to write or a guess about the saved entry."""
    env, info = report['environment'], report['evidence']
    hook = info['hook']
    rows = inventory['versions'] if inventory else info.get('patches') or {}
    patches = rows.get(report['target'], {})
    verified = bool(inventory and inventory['checked'])
    present = 'matched' if verified else 'visible'
    if not report['profile']:
        return '机型未匹配', '仅显示检测结果，不建议安装修补。'
    if env == 'override_050_like' and report['checks']['runtime']['status'] == 'pass':
        title = '睡眠修补已加载'
        if sleep.failed:
            if pins and any(v != report['target'] for v in pins):
                return title, '本次有挂起失败。可到「修补」核对并回退到之前的稳定版。'
            return title, '本次开机有挂起失败记录，暂不建议更改修补。'
        if any(report['checks'][key]['status'] != 'pass' for key in ('firmware', 'kernel_capabilities')):
            return title, '固件或内核条件待核对，请先查看诊断详情。'
        if any(value != present for value in patches.values()):
            return title, '启动文件有异常，请先在「内核」中核对，不要重复安装。'
        if hook == 'replaced':
            if any(patches.get(tag) != present for tag in ('HFL', '0.5.0')):
                return title, '试用文件待核对，请在「内核」中检查启动文件。'
            if pins and report['target'] in pins:
                return title, '已记录稳定版。更新内核前，请先在「修补」恢复 0.5.0 更新插件。'
            return title, '在「修补」中确认稳定版。插件暂停，请暂缓更新内核。'
        return title, '本次启动符合修补特征，无需重新安装。'
    if env == 'stock_candidate':
        if hook == 'replaced' and patches.get('HFL') != present:
            return '本次未加载修补', '未能确认试用文件，请先在「内核」中核对启动文件。'
        if patches.get('HFL') == present:
            return '本次未加载修补', '如需试用，开机时在 GRUB 选择同版 HFL 启动项。'
        if hook == '0.5.0':
            return '本次未加载修补', '已安装 HONOR 0.5.0 插件，可在「修补」查看选项。'
        return '当前为原厂启动', '未检测到睡眠修补。可在「修补」中查看适用条件。'
    if env in ('override', 'override_050_like'):
        return '修补状态待核对', '检测到覆盖，但特征不完整。请先查看诊断详情。'
    return '启动状态待确认', '检测信息不足，请勿重复修补。'
