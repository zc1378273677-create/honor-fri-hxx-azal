"""HONOR FRI-HXX 睡眠采样：python3 sleep_probe.py history / check / watch"""
import datetime as dt
import json, subprocess, sys, time
from pathlib import Path


def read(p):
    try:
        return Path(p).read_text().strip()
    except OSError:
        return ''


def snapshot():
    bat = Path('/sys/class/power_supply/BATT')
    irq = read('/sys/power/pm_wakeup_irq')
    counters = {}
    for p in Path('/sys/firmware/acpi/interrupts').glob('gpe*'):
        v = read(p).split()
        if v and v[0].isdigit(): counters[p.name] = int(v[0])
    for w in Path('/sys/class/wakeup').glob('wakeup*'):
        for key in ['event_count','wakeup_count']:
            v = read(w/key)
            if v.isdigit(): counters[f'{w.name}:{read(w/"name")}:{key}'] = int(v)
    for k in ['success','fail','total_hw_sleep']:
        v = read('/sys/power/suspend_stats/'+k)
        if v.isdigit(): counters[k] = int(v)
    return dict(time=dt.datetime.now().astimezone().isoformat(), boot_s=time.clock_gettime(time.CLOCK_BOOTTIME),
                battery={k:read(bat/k) for k in ['capacity','status','charge_now','charge_full','voltage_min_design','voltage_now']},
                ac=read('/sys/class/power_supply/ACAD/online'), irq=irq, action=read(f'/sys/kernel/irq/{irq}/actions') if irq.isdigit() else '',
                ec_no_wakeup=read('/sys/module/acpi/parameters/ec_no_wakeup'), counters=counters)


def report(a,b):
    sec=b['boot_s']-a['boot_s']
    delta={k:v-a['counters'][k] for k,v in b['counters'].items() if k in a['counters'] and v!=a['counters'][k]}
    print(f'间隔 {sec:.1f} 秒；计数增量 {delta}')
    x,y=a['battery'],b['battery']
    if sec<60 or any(r['ac']!='0' or r['battery']['status']!='Discharging' for r in [a,b]) or not delta.get('success',0)>0:
        print('间隔过短、非放电或无成功挂起，不计算功耗。');return
    wh=(int(x['charge_now'])-int(y['charge_now']))*int(x['voltage_min_design'])/1e12
    if wh<=0: print('未检测到净放电。');return
    print(f'采样区间估算 {wh:.3f} Wh，平均 {wh*3600/sec:.3f} W（含清醒时间）')


def history():
    raw=subprocess.check_output(['journalctl','-b','-o','json','--no-pager','-g','^Lid (closed|opened)\\.|^PM: suspend (entry|exit)'],text=True)
    start=None; entries=[]; exits=[]
    for line in raw.splitlines():
        r=json.loads(line); t=int(r['__REALTIME_TIMESTAMP'])/1e6; m=r['MESSAGE']
        if m.startswith('Lid closed'): start=t; entries=[]; exits=[]
        elif start and m.startswith('PM: suspend entry'): entries.append(t)
        elif start and m.startswith('PM: suspend exit'): exits.append(t)
        elif start and m.startswith('Lid opened'):
            if entries:
                print(dt.datetime.fromtimestamp(start), '→',dt.datetime.fromtimestamp(t),f'合盖 {t-start:.1f} 秒；挂起 {len(entries)} 次；开盖前已记录恢复 {len(exits)} 次')
                print('中间清醒间隔（秒）:',[round(v-u,1) for u,v in zip(exits,entries[1:])])
            start=None


def watch(*, low_battery=False):
    a=snapshot()
    minimum = 30 if low_battery else 40
    capacity = a['battery']['capacity']
    if not capacity.isdecimal() or not minimum <= int(capacity) <= 100:
        sys.exit(f'电量读数无效或低于 {minimum}%，未启动记录。')
    if a['ac']!='0' or a['battery']['status']!='Discharging':
        sys.exit('请拔掉电源并确认正在放电，未启动记录。')
    if low_battery:
        print('仅限有人看管的 1～2 小时短测。请保存工作并设置外部提醒，勿过夜；挂起期间无法监控电量。', flush=True)
    path=Path(dt.datetime.now().strftime('sleep-%Y%m%d-%H%M%S.jsonl'))
    with path.open('x') as out:
        def save(label,s):
            print(json.dumps(dict(event=label,**s)),file=out,flush=True)
            print(label,s['time'],s['battery']['capacity'],'% IRQ',s['irq'],s['action'],flush=True)
        save('start',a)
        proc=subprocess.Popen(['journalctl','-b','-k','-f','-n','0','-o','cat','--no-pager','-g','^PM: suspend exit'],stdout=subprocess.PIPE,text=True)
        print('记录至',path,'；请手动合盖，最终开盖后 Ctrl+C 结束。',flush=True)
        try:
            for line in proc.stdout:
                if line.startswith('PM: suspend exit'): save('resume',snapshot())
            print('日志监听意外退出，请检查 journalctl。')
        except KeyboardInterrupt: pass
        finally:
            proc.terminate();proc.wait();b=snapshot();save('end',b);report(a,b)


if __name__=='__main__':
    mode=sys.argv[1:]
    if mode==['history']: history()
    elif mode==['check']:
        a=snapshot();print({k:v for k,v in a.items() if k!='counters'});print({k:v for k,v in a['counters'].items() if v and ('gpe' in k or 'wakeup_count' in k or k in ['success','total_hw_sleep'])});report(a,snapshot())
    elif mode==['watch']: watch()
    elif mode==['watch','--low-battery']: watch(low_battery=True)
    else: sys.exit('用法：python3 sleep_probe.py check | history | watch [--low-battery]')
