"""Migrate the verified C6 boot without editing existing permanent BLS files."""
import fcntl
import os
from pathlib import Path
import sys
import tempfile

sys.path.append(str(Path(__file__).resolve().parent))
import persist044 as p

K = '7.3.10-300.fc45.x86_64'
OLD = '63642f4c1c201254149aa236912a423b7210c0cfaaff98b2b661d02e11db83bb'


def swap(old, new):
    with tempfile.TemporaryDirectory(dir=p.HOOK.parent, prefix='.honor-') as tmp:
        candidate = Path(tmp) / 'plugin'
        p.publish(candidate, new, 0o755)
        p.need(p.checked(p.HOOK).read_bytes() == old and p.HOOK.stat().st_nlink == 1, '插件变化')
        os.replace(candidate, p.HOOK)


def label(path, data):
    p.run('/usr/bin/restorecon', str(path))
    p.need(p.checked(path).read_bytes() == data, '写入回读失败')


def migrate(mid, blob, old, new, apply):
    stock, image, entry = p.targets(mid, K)
    base = p.BLS / ('honor-043-' + stock.name)
    trial = p.BLS / ('c6-once-' + stock.name)
    before = p.menu()
    p.verify(before, base.stem)
    p.need(p.checked(p.HOOK).read_bytes() == old and p.sha(old) == OLD, '旧插件不符')
    p.need(p.sha(blob) == p.CPIO and p.checked(p.BOOT / ('honor-043-' + K + '.cpio')).read_bytes() == blob, '旧归档不符')
    raw = p.render(before[stock], K)
    f = p.fields(raw)
    f['title'] = f['title'].removesuffix(p.TITLE) + ' [HONOR 0.4.3 TDX TEST]'
    f['initrd'] = f['initrd'].replace('/honor-044-', '/honor-043-', 1)
    f['options'] = f['options'].removeprefix(p.GPIO + ' ')
    p.need(before[base] == p.encode(f), '旧回退项不匹配')
    f['title'] += ' [C6 GPIO18 ONCE]'
    f['options'] = p.GPIO + ' ' + f['options']
    p.need(before[trial] == p.encode(f) and trial.stat().st_nlink == 1, 'C6 临时项不匹配')
    p.need(not any(os.path.lexists(q) for q in (image, entry)) and
           not any(image.name.encode() in b for b in before.values()), '新目标冲突')
    print('已核对原厂、0.4.3、C6 和默认项；计划创建 0.4.4、切换插件和默认、移除 C6。', flush=True)
    if not apply:
        return
    made = []
    after = before | {entry: raw}
    try:
        for path, data in [(image, blob), (entry, raw)]:
            p.publish(path, data, 0o600)
            made.append((path, data))
            label(path, data)
        p.verify(after, base.stem)
        swap(old, new)
        label(p.HOOK, new)
        p.select(base.stem, entry.stem, after)
        p.discard(trial, before[trial])
        after.pop(trial)
        p.verify(after, entry.stem)
        p.owned(mid, K, after)
    except BaseException:
        if not os.path.lexists(trial):
            p.publish(trial, before[trial], 0o600)
            label(trial, before[trial])
        if p.saved() == entry.stem:
            p.select(entry.stem, base.stem, before | {entry: raw})
        p.need(p.saved() == base.stem, '默认项冲突，保留现场')
        if p.checked(p.HOOK).read_bytes() == new:
            swap(new, old)
            label(p.HOOK, old)
        for path, data in reversed(made):
            p.discard(path, data)
        p.verify(before, base.stem)
        raise
    print('0.4.4 READY：默认项、插件与新归档已核对，C6 已移除；保留原厂及 0.4.3。')


def main():
    os.umask(0o077)
    os.environ.update(PATH='/usr/sbin:/usr/bin', LC_ALL='C')
    p.need(sys.argv[1:] in ([], ['--apply']) and os.geteuid() == 0 and os.uname().release == K
           and p.checked(p.BOOT, True).is_mount(), '仅限当前 C6 实机')
    fd = os.open(p.BOOT, os.O_DIRECTORY | os.O_RDONLY)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    mid = Path('/etc/machine-id').read_text().strip()
    p.targets(mid, K)
    p.need(p.sha((p.TABLES / 'DSDT').read_bytes()) == p.PATCHED and
           Path('/sys/module/gpiolib_acpi/parameters/ignore_wake').read_text().strip() == 'AMDI0030:00@18'
           and Path('/sys/module/acpi/parameters/ec_no_wakeup').read_text().strip() == 'N', '非 C6 环境')
    blob = p.platform(False)
    p.check_target(K, mid)
    migrate(mid, blob, p.checked(p.HOOK).read_bytes(), Path(p.__file__).read_bytes(), bool(sys.argv[1:]))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        raise SystemExit(f'升级 STOP：{exc}；请保留现场，先勿重启。')
