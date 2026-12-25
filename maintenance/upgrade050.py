"""Migrate the verified FAN01 boot without editing existing permanent BLS files."""
import fcntl
import os
from pathlib import Path
import sys
import tempfile

sys.path.append(str(Path(__file__).resolve().parent))
import persist050 as p
import persist044 as prev

K = '7.3.10-300.fc45.x86_64'
OLD = 'f1b73a03b1c7733d833b235a5195cb3716b31b4a10d3de910ee30b6c64e4c568'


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
    base = p.BLS / ('honor-044-' + stock.name)
    trial = p.BLS / ('honor-fan01-' + stock.name)
    before = p.menu()
    p.verify(before, base.stem)
    p.need(p.checked(p.HOOK).read_bytes() == old and p.sha(old) == OLD, '旧插件不符')
    p.need(p.sha(blob) == p.CPIO and p.sha(p.checked(p.BOOT / ('honor-044-' + K + '.cpio')).read_bytes()) == prev.CPIO, '旧归档不符')
    raw = p.render(before[stock], K)
    p.need(before[base] == prev.render(before[stock], K), '0.4.4 回退项不匹配')
    f = p.fields(raw)
    f['title'] = f['title'].removesuffix(p.TITLE) + ' [HONOR FAN01 TEST]'
    f['initrd'] = f['initrd'].replace('/honor-050-', '/honor-fan01-', 1)
    p.need(before[trial] == p.encode(f) and p.checked(p.BOOT / ('honor-fan01-' + K + '.cpio')).read_bytes() == blob, 'FAN01 不匹配')
    p.need(not any(os.path.lexists(q) for q in (image, entry)) and
           not any(image.name.encode() in b for b in before.values()), '新目标冲突')
    print('已核对原厂、0.4.4、FAN01 和默认项；计划创建 0.5.0、切换插件和默认、保留 FAN01。', flush=True)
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
        p.verify(after, entry.stem)
        p.owned(mid, K, after)
    except BaseException:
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
    print('0.5.0 READY：默认项、插件与新归档已核对，FAN01 已保留；保留原厂及 0.4.4。')


def main():
    os.umask(0o077)
    os.environ.update(PATH='/usr/sbin:/usr/bin', LC_ALL='C')
    p.need(sys.argv[1:] in ([], ['--apply']) and os.geteuid() == 0 and os.uname().release == K
           and p.checked(p.BOOT, True).is_mount(), '仅限当前 FAN01 实机')
    fd = os.open(p.BOOT, os.O_DIRECTORY | os.O_RDONLY)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    mid = Path('/etc/machine-id').read_text().strip()
    p.targets(mid, K)
    p.need(p.sha((p.TABLES / 'DSDT').read_bytes()) == p.PATCHED and
           Path('/sys/module/gpiolib_acpi/parameters/ignore_wake').read_text().strip() == 'AMDI0030:00@18'
           and Path('/sys/module/acpi/parameters/ec_no_wakeup').read_text().strip() == 'N', '非 FAN01 环境')
    p.need(p.sha(Path(prev.__file__).read_bytes()) == OLD, '旧版基线源码不匹配')
    blob = p.platform(False)
    p.check_target(K, mid)
    migrate(mid, blob, p.checked(p.HOOK).read_bytes(), Path(p.__file__).read_bytes(), bool(sys.argv[1:]))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        raise SystemExit(f'升级 STOP：{exc}；请保留现场，先勿重启。')
