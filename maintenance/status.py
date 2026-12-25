"""Non-privileged, compact handoff snapshot. Never runs sudo or changes boot state."""
from datetime import datetime
from pathlib import Path
import os
import re
import subprocess


def read(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return '?'


def query(*args):
    try:
        return subprocess.check_output(args, text=True, errors='replace', timeout=12,
                                       stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL).splitlines()
    except (OSError, subprocess.SubprocessError):
        return []


def main():
    k = os.uname().release
    installed = query('/usr/bin/rpm', '-q', '--qf', '%{VERSION}-%{RELEASE}.%{ARCH}\\n', 'kernel-core')
    print(datetime.now().astimezone().isoformat(timespec='seconds'), '运行:', k)
    print('已装:', ', '.join(installed) or '未知')
    hook = Path('/etc/kernel/install.d/99-honor-fri.install')
    try:
        data = hook.read_bytes()
        version = next((v for v, name in [('050', 'persist050.py'), ('044', 'persist044.py'), ('043', 'persist.py')]
                        if Path(__file__).with_name(name).is_file() and data == Path(__file__).with_name(name).read_bytes()), None)
        state = '.'.join(version) + ' 与工作区一致' if version else '与工作区不同'
        if not os.access(hook, os.X_OK):
            state += '，不可执行'
    except OSError:
        state = '缺失或不可读'
    print('插件:', state, '；本内核可见归档:', [v for v in ('043', '044', 'fan01', '050') if Path('/boot/honor-' + v + '-' + k + '.cpio').is_file()])
    for dev in Path('/sys/bus/acpi/devices').glob('PNP0C0B:*'):
        if read(dev / 'path') == r'\_SB_.HFN0':
            print('HFN0 风扇 RPM:', [read(h / 'fan1_input') for h in Path('/sys/class/hwmon').glob('hwmon*') if read(h / 'name') == 'acpi_fan'])
    words = read('/proc/cmdline').split()
    if words != ['?']:
        print('参数次数: iommu=pt', words.count('iommu=pt'), 'TDX 跳过', words.count('initcall_blacklist=tdx_enable'))
    logs = query('/usr/bin/journalctl', '-b', '-k', '--no-pager', '-o', 'cat', '-g',
                 r'^Linux version |^ACPI: DSDT |^ACPI (BIOS )?Error|^initcall tdx_enable blacklisted|^PM: resume devices took|^iommu: Default domain type:')
    if any(l.startswith('Linux version ' + k + ' ') for l in logs):
        rev = re.findall(r'^ACPI: DSDT .*?EDK2\s+([A-Fa-f0-9]{8})\b', '\n'.join(logs), re.M)
        print('DSDT Rev:', int(rev[-1], 16) if rev else '?', '；内核明确跳过 TDX:',
              'initcall tdx_enable blacklisted' in logs, '；Passthrough:',
              any(l.startswith('iommu: Default domain type: Passthrough') for l in logs),
              '；ACPI 错误行:', sum(l.startswith(('ACPI Error', 'ACPI BIOS Error')) for l in logs))
        times = [l for l in logs if l.startswith('PM: resume devices took')]
        if times:
            print('最近一次:', times[-1])
    else:
        print('本次内核日志不完整，启动证据未知')
    print('电源:', read('/sys/class/power_supply/BATT/capacity') + '%', read('/sys/class/power_supply/BATT/status'),
          'AC:', read('/sys/class/power_supply/ACAD/online'), '；挂起成功/失败:',
          read('/sys/power/suspend_stats/success'), '/', read('/sys/power/suspend_stats/fail'))
    print('ec_no_wakeup:', read('/sys/module/acpi/parameters/ec_no_wakeup'),
          'ignore_wake:', read('/sys/module/gpiolib_acpi/parameters/ignore_wake'),
          'PM debug:', read('/sys/power/pm_debug_messages'))
    names = {'daily_probe.py', 'sleep_probe.py', 'c5_trace.py'}
    seen = set()
    for proc in Path('/proc').glob('[0-9]*/cmdline'):
        try:
            args = proc.read_bytes().split(b'\0')
        except OSError:
            continue
        if args and os.path.basename(args[0]).startswith(b'python'):
            seen.update(os.path.basename(os.fsdecode(a)) for a in args[1:] if os.path.basename(os.fsdecode(a)) in names)
    print('可见同名探针:', ', '.join(sorted(seen)) or '未发现', '；未核验 BLS、默认项或实时表摘要。')


if __name__ == '__main__':
    main()
