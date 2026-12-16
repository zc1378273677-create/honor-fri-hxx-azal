"""Read-only filtered journal view, never modifies kernel or journal settings."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

NOTICE = 'virt/tdx: TDX not supported by the host platform'

def known(row, amd):
    return amd and row.get('_TRANSPORT') == 'kernel' and row.get('MESSAGE') == NOTICE

def main():
    p = argparse.ArgumentParser(description='当前启动的错误，默认只跳过 AMD 上的一条已知 TDX 提示')
    p.add_argument('--raw', action='store_true', help='显示所有错误，包括 TDX 提示')
    args = p.parse_args()
    amd = any(line.partition(':')[0].strip() == 'vendor_id' and line.partition(':')[2].strip() == 'AuthenticAMD' for line in Path('/proc/cpuinfo').read_text().splitlines())
    result = subprocess.run(['/usr/bin/journalctl','-b','-p','err','--no-pager','-o','json','--all'], capture_output=True, text=True)
    if result.stderr: print(result.stderr, file=sys.stderr, end='')
    if result.returncode: raise SystemExit(result.returncode)
    hidden = shown = 0
    for line in result.stdout.splitlines():
        row = json.loads(line)
        if not args.raw and known(row, amd):
            hidden += 1
            continue
        shown += 1
        print(json.dumps({k:row.get(k) for k in ('__REALTIME_TIMESTAMP','SYSLOG_IDENTIFIER','MESSAGE')},ensure_ascii=False))
    print(f'当前可读错误：显示 {shown} 条；过滤 AMD 平台已知 TDX 提示 {hidden} 条。',file=sys.stderr)

if __name__ == '__main__': main()
