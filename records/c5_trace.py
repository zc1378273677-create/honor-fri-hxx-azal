"""C5-A: one attended full-charge resume. Output goes to the calling terminal."""
import os
from pathlib import Path
import re
import signal
import subprocess
import time
from contextlib import ExitStack

ROOT = Path('/sys/kernel/tracing')
DEBUG = Path('/proc/dynamic_debug/control')
PM = Path('/sys/power/pm_debug_messages')
SUCCESS = Path('/sys/power/suspend_stats/success')
FUNCS = ('pm_system_irq_wakeup', 'pm_system_wakeup', 'pm_system_cancel_wakeup',
         'acpi_ec_dispatch_gpe', 'acpi_ec_event_handler', 'acpi_s2idle_wake')


def check(ok, why):
    if not ok:
        raise ValueError(why)


def put(path, value):
    path.write_text(value + '\n')


def query_sites():
    with DEBUG.open() as stream:
        return [s for s in stream if s.startswith('drivers/acpi/ec.c:') and 'Query(0x%02x)' in s]


def event_text(line):
    # Exclude process names, PIDs and unrelated trace records.
    match = re.search(r'\s(\d+\.\d+):\s+(.*)', line)
    if not match:
        return None
    text = match[2]
    if text.startswith(('irq_handler_entry:', 'wakeup_source_activate:', 'wakeup_source_deactivate:',
                        'suspend_resume:', *FUNCS)):
        return match[1] + ' ' + text.strip()
    return None


def stop(*_):
    raise KeyboardInterrupt


def main():
    check(os.geteuid() == 0 and os.uname().release == '7.3.9-300.fc45.x86_64', 'root / kernel')
    for path, expected in [(PM, '0'), (Path('/sys/module/acpi/parameters/ec_no_wakeup'), 'N'),
                           (Path('/sys/module/gpiolib_acpi/parameters/ignore_wake'), '(null)'),
                           (Path('/sys/class/power_supply/ACAD/online'), '1'),
                           (Path('/sys/class/power_supply/BATT/capacity'), '100')]:
        check(path.read_text().strip() == expected, 'baseline changed: ' + path.name)
    check(ROOT.is_mount() and ROOT.resolve() == ROOT, 'tracefs not mounted')
    sites = query_sites()
    check(len(sites) == 3 and all(' =_ ' in s for s in sites), 'EC query debug sites unavailable or busy')
    inst = ROOT / 'instances' / ('honor-c5a-' + str(os.getpid()))
    for sig in (signal.SIGHUP, signal.SIGTERM):
        signal.signal(sig, stop)
    start = int(time.time())
    count = int(SUCCESS.read_text())
    with ExitStack() as stack:
        inst.mkdir()
        stack.callback(inst.rmdir)
        put(inst / 'tracing_on', '0')
        put(inst / 'buffer_size_kb', '512')
        put(inst / 'trace_clock', 'boot')
        put(inst / 'set_ftrace_filter', ' '.join(FUNCS))
        names = {s.split()[0] for s in (inst / 'set_ftrace_filter').read_text().splitlines() if s.strip()}
        check(names == set(FUNCS), 'function filter mismatch')
        put(inst / 'current_tracer', 'function')
        stack.callback(put, inst / 'current_tracer', 'nop')
        irq = inst / 'events/irq/irq_handler_entry'
        check(re.search(r'\birq;', (irq / 'format').read_text()), 'unexpected IRQ format')
        put(irq / 'filter', 'irq == 7 || irq == 9 || irq == 30')
        for item in (irq, *(inst / 'events/power' / n for n in
                             ('wakeup_source_activate', 'wakeup_source_deactivate', 'suspend_resume'))):
            put(item / 'enable', '1')
            stack.callback(put, item / 'enable', '0')
        for site in sites:
            line = int(site.split(':', 1)[1].split()[0])
            rule = f'file drivers/acpi/ec.c line {line} '
            put(DEBUG, rule + '+p')
            stack.callback(put, DEBUG, rule + '-p')
        check(sum(' =p ' in s for s in query_sites()) == 3, 'EC debug readback')
        put(PM, '1')
        stack.callback(put, PM, '0')
        put(inst / 'tracing_on', '1')
        stack.callback(put, inst / 'tracing_on', '0')
        print('C5-A READY: 保持接电，合盖 45 秒后开盖。', flush=True)
        deadline = time.monotonic() + 180
        while int(SUCCESS.read_text()) == count and time.monotonic() < deadline:
            time.sleep(1)
        time.sleep(2)
        put(inst / 'tracing_on', '0')
        with (inst / 'trace').open() as stream:
            lines = [s for line in stream if (s := event_text(line))]
        delta = int(SUCCESS.read_text()) - count
    check(PM.read_text().strip() == '0' and sorted(query_sites()) == sorted(sites) and not inst.exists(),
          'check cleanup')
    print('C5-A restored; suspend delta:', delta, 'trace records:', len(lines))
    print(*lines, sep='\n')
    subprocess.run(['/usr/bin/journalctl', '-k', '-b', '--since', '@' + str(start), '--no-pager',
                    '-o', 'short-monotonic', '-g', r'Query\(0x|Triggering wakeup|GPIO .*is active|ACPI EC GPE|Wakeup after ACPI|PM: (suspend entry|suspend exit|resume from suspend-to-idle|resume devices took)'], check=True)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyboardInterrupt) as exc:
        raise SystemExit('STOP: ' + str(exc))
