"""Current-boot lid/suspend log. No timers, inhibitors or system changes."""
import datetime as dt
import json
import os
from pathlib import Path
import signal
import subprocess
import time
from sleep_probe import snapshot, read


def classify(msg, kernel, logind):
    if logind and msg in ('Lid closed.', 'Lid opened.'):
        return 'close' if msg == 'Lid closed.' else 'open'
    if kernel:
        if msg.startswith('PM: suspend entry'):
            return 'entry'
        if msg.startswith('PM: suspend exit'):
            return 'resume'
        if msg.startswith('PM: resume devices took'):
            return 'resume_time'
    return None


def main():
    os.umask(0o077)
    start = time.time()
    path = Path(dt.datetime.now().strftime('daily-%Y%m%d-%H%M%S.jsonl'))
    with path.open('x') as out:
        def save(event, row=None):
            item = {'event': event, 'trigger_us': int(row['__REALTIME_TIMESTAMP']) if row else int(time.time()*1e6)}
            if event == 'resume_time':
                item['message'] = row['MESSAGE']
            else:
                item.update(snapshot())
                item['hda'] = read('/sys/bus/pci/devices/0000:c1:00.6/power_state')
                item['acp'] = read('/sys/bus/pci/devices/0000:c1:00.5/power_state')
                item['lag_ms'] = round(time.time()*1000-item['trigger_us']/1000)
            out.write(json.dumps(item)+'\n'); out.flush()
            print(event, path, flush=True)
        def stop(*_):
            raise KeyboardInterrupt
        signal.signal(signal.SIGTERM, stop)
        with subprocess.Popen(['journalctl','-b','-f','--no-tail','--since',f'@{int(start)}','-o','json','--no-pager','-g',r'^Lid (closed|opened)\.|^PM: (suspend (entry|exit)|resume devices took)'],stdout=subprocess.PIPE,text=True) as proc:
            try:
                save('start')
                for line in proc.stdout:
                    r = json.loads(line)
                    if int(r['__REALTIME_TIMESTAMP']) < start*1e6:
                        continue
                    kind = classify(r.get('MESSAGE',''), r.get('_TRANSPORT')=='kernel', r.get('_SYSTEMD_UNIT')=='systemd-logind.service' or r.get('SYSLOG_IDENTIFIER')=='systemd-logind')
                    if kind:
                        save(kind, r)
                raise RuntimeError('journal stream ended')
            except KeyboardInterrupt:
                pass
            finally:
                proc.terminate()
                save('end')


if __name__ == '__main__':
    main()
