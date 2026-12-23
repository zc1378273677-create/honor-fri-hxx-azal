"""Stage or retire only the FRI-HXX C6 BLS clone."""
import fcntl
import os
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

K = '7.3.10-300.fc45.x86_64'
ARG = 'gpiolib_acpi.ignore_wake=AMDI0030:00@18'
HOOK = Path('/etc/kernel/install.d/99-honor-fri.install')


def env(p):
    return dict(x.split('=', 1) for x in p.run('/usr/bin/grub2-editenv', '-', 'list') if '=' in x)


def retire(p, target, data, default):
    state = env(p)
    p.need(state.get('saved_entry') == default and state.get('next_entry', '') in ('', target.stem), 'GRUB 环境变化')
    p.need(p.checked(target).read_bytes() == data, '临时项变化')
    if state.get('next_entry'):
        p.run('/usr/bin/grub2-editenv', '-', 'unset', 'next_entry')
    p.need(p.saved() == default, '默认项变化')
    p.discard(target, data)


def main():
    os.umask(0o077)
    os.environ.update(PATH='/usr/sbin:/usr/bin', LC_ALL='C')
    if os.geteuid() or sys.argv[1:] not in (['stage'], ['cleanup']) or os.uname().release != K:
        raise SystemExit('需要 root、7.3.10 和 stage 或 cleanup')
    if HOOK.resolve(strict=True) != HOOK or HOOK.stat().st_uid or HOOK.stat().st_mode & 0o022 or HOOK.read_bytes() != Path(__file__).with_name('persist.py').read_bytes():
        raise SystemExit('插件不匹配')
    p = SimpleNamespace(**runpy.run_path(str(HOOK)))
    p.need(p.checked(p.BOOT, True).is_mount(), '需要独立 /boot')
    fd = os.open(p.BOOT, os.O_DIRECTORY | os.O_RDONLY)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    mid = Path('/etc/machine-id').read_text().strip()
    stock, archive, base = p.targets(mid, K)
    files = p.menu()
    p.need(files[base] == p.render(files[stock], K), '原 HONOR 项不符')
    target = p.BLS / ('c6-once-' + mid + '-' + K + '.conf')
    fields = p.fields(files[base])
    fields['title'] += ' [C6 GPIO18 ONCE]'
    fields['options'] = ARG + ' ' + fields['options']
    data = p.encode(fields)
    if sys.argv[1] == 'cleanup':
        retire(p, target, data, base.stem)
        del files[target]
        p.verify(files, base.stem)
        print('C6 REMOVED')
        return
    p.need(p.platform(False) == p.checked(archive).read_bytes(), '归档不匹配')
    p.need(Path('/sys/module/gpiolib_acpi/parameters/ignore_wake').read_text().strip() == '(null)', '已启用过滤')
    cfg = p.checked(p.BOOT / 'grub2/grub.cfg').read_text()
    p.need('save_env next_entry' in cfg and 'next_entry' in cfg.partition('blscfg')[0], '未确认 GRUB 单次选择')
    p.check_target(K, mid)
    p.verify(files, base.stem)
    before = env(p)
    p.need(not before.get('next_entry') and before.get('saved_entry') == base.stem, '已有启动计划')
    p.publish(target, data, 0o600)
    try:
        expected = files | {target: data}
        p.verify(expected, base.stem)
        p.run('/usr/bin/grub2-reboot', target.stem)
        p.need(env(p) == before | {'next_entry': target.stem} and p.menu() == expected, '回读不符')
    except BaseException:
        retire(p, target, data, base.stem)
        p.verify(files, base.stem)
        raise
    print('C6 READY：仅下次启动，原默认项未变。可正常重启。')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        raise SystemExit(f'C6 STOP：{exc}；不要重启，先核对状态。')
