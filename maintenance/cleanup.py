"""HONOR FRI-HXX / Fedora 45: inventory, retire or restore one explicit selection."""

import argparse
from dataclasses import dataclass
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


BOOT = Path('/boot')
BLS = BOOT / 'loader/entries'
OWNER = 0
KERNEL = re.compile(r'([0-9]+)\.([0-9]+)\.([0-9]+)-([0-9]+)\.fc45\.x86_64')
BACKUP = re.compile(r'\.honor-retired-[a-z0-9_]{8}')
STOCK = '55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287'
SSDT13 = '94e5e29eeef07fd84502e981038fdd22ace2b804bfd04d2c40ecdd69b7c67674'
CPIO = 'f4d47add1e692b863be76b0ed85d9f3dfcfca48f6ceffa4a5a3ba137038a3478'
TDX = 'initcall_blacklist=tdx_enable'
K8 = '7.3.8-300.fc45.x86_64'
K9 = '7.3.9-300.fc45.x86_64'
K10 = '7.3.10-300.fc45.x86_64'
GPIO18 = 'gpiolib_acpi.ignore_wake=AMDI0030:00@18'


@dataclass(frozen=True)
class Profile:
    kernel: str
    prefix: str
    title: str
    image: str
    digest: str = CPIO
    modes: tuple = (False, True)
    extra: tuple = ()

    def entry(self, mid):
        return BLS / f'{self.prefix}{mid}-{self.kernel}.conf'


# Only known release/kernel pairs. Move children before parents; restore in reverse.
PROFILES = {
    '0.4.1.5': Profile(K8, 'honor-0415-', 'HONOR 0.4.1.5', f'honor-041pre1-{K8}.cpio', modes=(True,)),
    '0.4.1-pre.1': Profile(K8, 'honor-041pre1-', 'HONOR 0.4.1-pre.1', f'honor-041pre1-{K8}.cpio', modes=(False,)),
    'scmd': Profile(K8, 'scmd-test-v03-rc1-', 'SCMD v0.3 RC1', 'fri-hxx-scmd-v03-rc1.cpio',
                    '67e8f6cd577e56e4cc980ae6cb0661127cda2e7d26596b866381ca764b3b50a7', (False,)),
    'azal': Profile(K8, 'azal-test-v02-', 'AZAL v0.2', 'fri-hxx-azal-v0.2.cpio',
                    'c3ed08aa53c55ccb16fd2f705e9b1d2dc964df6330825096eadb4ea71867dcbb', (False,)),
    '0.4.2-pre.1': Profile(K8, 'honor-042pre1-', 'HONOR 0.4.2-pre.1', f'honor-042pre1-{K8}.cpio'),
    '0.4.2': Profile(K9, 'honor-042-', 'HONOR 0.4.2', f'honor-042-{K9}.cpio'),
    '0.4.3-pre.1': Profile(K10, 'honor-043pre1-', 'HONOR 0.4.3-pre.1 GPIO18',
                           f'honor-043pre1-{K10}.cpio', modes=(True,), extra=(GPIO18,)),
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def run(*args):
    return subprocess.check_output(args, stdin=subprocess.DEVNULL, text=True).splitlines()


def kernel_versions():
    versions = run('/usr/bin/rpm', '-q', '--qf', '%{VERSION}-%{RELEASE}.%{ARCH}\\n', 'kernel-core')
    need(versions and len(versions) == len(set(versions)) and all(map(KERNEL.fullmatch, versions)),
         '内核不是标准 Fedora 45 x86_64 版本，或有重复包')
    return sorted(versions, key=lambda k: tuple(map(int, KERNEL.fullmatch(k).groups())), reverse=True)


def checked(path, directory=False):
    need(path.is_absolute() and path.resolve(strict=True) == path, '路径或符号链接异常')
    st = path.stat()
    need(st.st_uid == OWNER and not st.st_mode & 0o022, '所有者或写权限异常')
    need(path.is_dir() if directory else path.is_file() and st.st_size > 0, '不是预期目录或非空文件')
    return path


def fields(raw):
    out = {}
    for line in raw.decode('ascii').splitlines():
        words = line.split()
        if not words or words[0].startswith('#'):
            continue
        need(len(words) > 1 and words[0] not in out and words[0] in (
            'title', 'version', 'linux', 'initrd', 'options', 'grub_users', 'grub_arg',
            'grub_class', 'sort-key', 'machine-id'), '未知或重复 BLS 字段')
        out[words[0]] = ' '.join(words[1:])
    return out


def original(mid, k):
    return BLS / f'{mid}-{k}.conf'


def profile_matches(p, source, found):
    opts = source['options']
    if 'iommu=pt' not in opts.split():
        opts = 'iommu=pt ' + opts
    for tdx in p.modes:
        expected = dict(source, title=f"{source['title']} [{p.title}{' TDX' if tdx else ''} TEST]",
                        initrd=f"/{p.image} {source['initrd']}",
                        options=' '.join((*((TDX,) if tdx else ()), *p.extra, opts)))
        if found == expected:
            return True
    return False


def managed(versions):
    # Persistent entries are inspected here, but retired only by their own plugin.
    profiles = dict(PROFILES)
    for k in versions:
        if tuple(map(int, KERNEL.fullmatch(k).groups())) >= (7, 3, 10, 300):
            profiles['0.4.3:' + k] = Profile(k, 'honor-043-', 'HONOR 0.4.3',
                                           f'honor-043-{k}.cpio', modes=(True,))
    return profiles


def validate(files, mid, versions):
    """Check the whole live or proposed menu, never just a particular filename."""
    rescue = original(mid, '0-rescue')
    expected = {rescue} | {original(mid, k) for k in versions}
    need(expected <= files.keys(), '缺少原厂或 Rescue 启动项')
    r = fields(files[rescue])
    need(r.get('linux') == f'/vmlinuz-0-rescue-{mid}' and
         r.get('initrd') == f'/initramfs-0-rescue-{mid}.img', 'Rescue 镜像链异常')
    stock = {}
    for k in versions:
        s = fields(files[original(mid, k)])
        image = '/initramfs-' + k + '.img'
        need(s.get('version') == k and s.get('linux') == '/vmlinuz-' + k and
             s.get('title', '').startswith('Fedora ') and 'TEST' not in s['title'] and
             s.get('initrd') in (image, image + ' $tuned_initrd') and
             re.fullmatch(r'root=UUID=[a-fA-F0-9-]{36} ro rootflags=subvol=root rhgb quiet'
                          r'( iommu=pt)?( \$tuned_params)?', s.get('options', '')), '原厂项异常: ' + k)
        stock[k] = s
    active = {}
    for key, p in managed(versions).items():
        entry, image = p.entry(mid), BOOT / p.image
        if entry not in files:
            continue
        need(p.kernel in stock and profile_matches(p, stock[p.kernel], fields(files[entry])),
             '实验项与对应原厂项不匹配: ' + key)
        need(image in files and sha256(files[image]).hexdigest() == p.digest, '归档不匹配: ' + key)
        expected.update((entry, image))
        active[key] = p
    need('0.4.1.5' not in active or '0.4.1-pre.1' in active, '请先处理依赖 0.4.1-pre.1 的 0.4.1.5')
    need(files.keys() == expected, '存在未知 BLS 或无主项目归档，保留现场')
    return active


def check_menu(files, default):
    env = dict(s.split('=', 1) for s in run('/usr/bin/grub2-editenv', '-', 'list') if '=' in s)
    need(env.get('saved_entry') == default and not any(env.get(k) for k in (
        'next_entry', 'prev_saved_entry', 'tmp_saved_entry', 'blsdir', 'tuned_initrd', 'tuned_params')),
        '当前内核原厂项不是 saved_entry，或有一次性启动/自定义环境')
    for what, ids in [('DEFAULT', [default]), ('ALL', [p.stem for p in files if p.parent == BLS])]:
        lines = run('/usr/bin/grubby', '--info=' + what)
        need(sorted(s for s in lines if s.startswith('id=')) == sorted(f'id="{i}"' for i in ids),
             'grubby 核对失败: ' + what)


def bls_files():
    return [p for p in checked(BLS, True).iterdir() if p.name.lower().endswith('.conf')]


def snapshot(mid, versions, current):
    need(kernel_versions() == versions and current in versions, '内核列表变更')
    files = {p: checked(p).read_bytes() for p in bls_files()}
    for p in {BOOT / spec.image for spec in managed(versions).values()}:
        if os.path.lexists(p):
            files[p] = checked(p).read_bytes()
    validate(files, mid, versions)
    default = original(mid, current).stem
    managed_default = 'honor-043-' + default
    if BLS / (managed_default + '.conf') in files and 'saved_entry=' + managed_default in run('/usr/bin/grub2-editenv', '-', 'list'):
        default = managed_default
    check_menu(files, default)
    for k in [*versions, '0-rescue-' + mid]:
        checked(BOOT / ('vmlinuz-' + k))
        checked(BOOT / ('initramfs-' + k + '.img'))
    return files


def inventory(files, mid, versions, current):
    active = validate(files, mid, versions)
    name = 'HONOR 0.4.3' if 'saved_entry=honor-043-' + original(mid, current).stem in run('/usr/bin/grub2-editenv', '-', 'list') else '原厂'
    print(f'已核对 {len(bls_files())} 个启动项。默认：{current} {name}；Rescue 在；无一次性启动。')
    for k in versions:
        labels = []
        for key, p in active.items():
            if p.kernel == k:
                tdx = TDX in fields(files[p.entry(mid)])['options'].split()
                labels.append(key + (' TDX' if tdx else ''))
        status = '保护' if k in versions[:2] or k == current else '有引用，保留' if labels else '可预览卸载'
        print(f'  {k}  {status}  实验项：{", ".join(labels) or "无"}')
    backups = sorted(p.name for p in BOOT.iterdir() if BACKUP.fullmatch(p.name) and p.is_dir()
                     and not p.is_symlink() and any(q.suffix == '.conf' for q in p.iterdir()))
    print('实验项备份:', ', '.join(backups) or '无')


def require_stock():
    tables = Path('/sys/firmware/acpi/tables')
    need(sha256((tables / 'DSDT').read_bytes()).hexdigest() == STOCK and
         sha256((tables / 'SSDT13').read_bytes()).hexdigest() == SSDT13 and
         'initcall_blacklist' not in Path('/proc/cmdline').read_text().replace('-', '_'),
         '请先从匹配的原厂项启动，检查实时表和黑名单')


def profile_plan(files, mid, versions, keys):
    active = validate(files, mid, versions)
    need(keys and len(keys) == len(set(keys)) and set(keys) <= active.keys(), '选项重复或实验项不在菜单')
    chosen = [p for key, p in active.items() if key in keys]
    paths = [p.entry(mid) for p in chosen]
    retained = {p.image for key, p in active.items() if key not in keys}
    paths += sorted({BOOT / p.image for p in chosen if p.image not in retained})
    after = {p: data for p, data in files.items() if p not in paths}
    validate(after, mid, versions)
    for path in paths:
        if path.parent == BOOT:
            need(not any(path.name.encode() in b for p, b in after.items() if p.parent == BLS),
                 '归档仍有引用')
    return paths, after


def restore_plan(files, mid, versions, name):
    need(BACKUP.fullmatch(name), '只接受备份目录短名')
    backup = checked(BOOT / name, True)
    need(not backup.stat().st_mode & 0o077, '备份目录须为 root 私有')
    # Old retire_7211.py backups also have a DNF plan. Never replay it.
    allowed = {p.entry(mid) for p in PROFILES.values()} | {BOOT / p.image for p in PROFILES.values()}
    by_name = {p.name: p for p in allowed}
    saved = {}
    for src in backup.iterdir():
        if src.name == 'plan':
            checked(src, True)
            continue
        dst = by_name.get(src.name)
        need(dst is not None and dst not in files and not os.path.lexists(dst), '备份含未知文件或目标已存在')
        saved[dst] = checked(src).read_bytes()
    need(saved, '备份中无可恢复的实验项')
    after = files | saved
    validate(after, mid, versions)
    keys = [key for key, p in PROFILES.items() if p.entry(mid) in saved]
    paths, before = profile_plan(after, mid, versions, keys)
    need(before == files, '备份不是完整的可逆变更')
    return list(reversed(paths)), after


def move_one(src, dst, data):
    need(checked(src).read_bytes() == data and src.stat().st_nlink == 1 and
         dst.resolve() == dst and not os.path.lexists(dst), '文件变化、硬链接或路径冲突')
    if src.parent == BOOT:
        need(not any(src.name.encode() in checked(p).read_bytes() for p in bls_files()), '归档仍有引用')
    # Same filesystem only. Unlike rename(), link() never replaces an existing target.
    os.link(src, dst, follow_symlinks=False)
    try:
        need(src.resolve(strict=True) == src and dst.samefile(src), '移动时文件变化，请检查两条路径')
        src.unlink()
    except BaseException:
        if dst.resolve() == dst and src.exists() and dst.samefile(src):
            dst.unlink()
        raise


def transfer(paths, data, backup, restore, verify):
    moved = []
    try:
        for path in paths:
            src, dst = path, backup / path.name
            if restore:
                src, dst = dst, src
            move_one(src, dst, data[path])
            moved.append((src, dst, data[path]))
            if restore:
                run('/usr/bin/restorecon', str(dst))
        verify()
    except BaseException:
        for src, dst, content in reversed(moved):
            move_one(dst, src, content)
        raise


def kernel_plan(files, mid, versions, current, target):
    need(target in versions and target != current and target not in versions[:2],
         '仅接受已安装的完整旧版本号；保护当前内核和最新两版')
    path = original(mid, target)
    after = {p: b for p, b in files.items() if p != path}
    need(not any(target.encode() in b for p, b in after.items() if p.parent == BLS),
         '仍有其他 BLS 引用此内核，请先单独处理相应实验项')
    kept = [k for k in versions if k != target]
    validate(after, mid, kept)
    packages = [f'kernel{s}-{target}' for s in ('', '-core', '-modules', '-modules-core', '-modules-extra')]
    need(sorted(run('/usr/bin/rpm', '-q', *packages)) == sorted(packages), '未精确匹配五个内核包')
    return packages, kept, after


def check_transaction(plan, packages):
    expected = [{'nevra': n, 'action': 'Remove', 'reason': 'User', 'repo_id': '@System'} for n in packages]
    need(set(plan) == {'version', 'rpms'} and plan['version'] == '1.0' and
         sorted(plan['rpms'], key=lambda r: r['nevra']) == sorted(expected, key=lambda r: r['nevra']),
         'DNF 事务与指定五包不完全一致，未回放')


def uninstall(packages, recheck):
    dnf = ['/usr/bin/dnf5', '--cacheonly', '--disable-repo=*', '--setopt=clean_requirements_on_remove=False', '-y']
    with tempfile.TemporaryDirectory(prefix='honor-kernel-', dir='/run') as tmp:
        plan = checked(Path(tmp), True) / 'plan'
        run(*dnf, 'remove', '--no-autoremove', '--store=' + str(plan), *packages)
        checked(plan, True)
        tx = checked(plan / 'transaction.json')
        content = tx.read_bytes()
        check_transaction(json.loads(content), packages)
        recheck()
        need(checked(tx).read_bytes() == content, 'DNF 预案发生变化，未回放')
        subprocess.run([*dnf, 'replay', str(plan)], check=True, stdin=subprocess.DEVNULL)
    need(not set(packages).intersection(run('/usr/bin/rpm', '-qa')), '卸载不完整，请检查 DNF 历史')


def maintain(args, versions, current, mid):
    before = snapshot(mid, versions, current)
    inventory(before, mid, versions, current)
    if not (args.profiles or args.restore or args.kernel):
        return
    check_menu(before, original(mid, current).stem)
    require_stock()

    def verify(wanted, kernels=versions):
        need(snapshot(mid, kernels, current) == wanted, '启动文件与计划不符，请检查现场')

    if args.kernel:
        packages, kept, after = kernel_plan(before, mid, versions, current, args.kernel)
        print('拟卸载（不备份 RPM）：', *packages, sep='\n  ')
        if args.apply:
            uninstall(packages, lambda: verify(before))
            verify(after, kept)
    else:
        if args.restore:
            paths, after = restore_plan(before, mid, versions, args.restore)
        else:
            paths, after = profile_plan(before, mid, versions, args.profiles)
        sources = [BOOT / args.restore / p.name for p in paths] if args.restore else paths
        need(all(checked(p).stat().st_nlink == 1 for p in sources), '待移动文件存在硬链接')
        print('拟恢复：' if args.restore else '拟移入备份：',
              *(p.name.replace(mid, '<id>') for p in paths), sep='\n  ')
        if args.apply:
            verify(before)
            backup = BOOT / args.restore if args.restore else Path(tempfile.mkdtemp(prefix='.honor-retired-', dir=BOOT))
            checked(backup, True)
            print('备份目录：', backup.name, flush=True)
            transfer(paths, after if args.restore else before, backup, bool(args.restore), lambda: verify(after))
    count = sum(p.parent == BLS for p in after)
    print(f'完成，已复核 {count} 项与默认项。' if args.apply else
          f'仅预览，预计保留 {count} 项。确认后用相同参数加 --apply。')


def main():
    parser = argparse.ArgumentParser(description='Fedora 45 内核与 HONOR 实验项维护，默认只读。', allow_abbrev=False)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--profiles', nargs='+', choices=list(PROFILES), help='移入备份的实验项')
    group.add_argument('--kernel', metavar='KVER', help='卸载一个精确内核版本，保护最新两版')
    group.add_argument('--restore', metavar='NAME', help='恢复一个实验项备份，用目录短名')
    parser.add_argument('--apply', action='store_true', help='执行已核对的明确目标；无此参数不写入')
    args = parser.parse_args()
    selected = args.profiles or args.kernel or args.restore
    need(not args.apply or selected, '必须明确选择一个操作')
    os.umask(0o077)
    os.environ.update(PATH='/usr/sbin:/usr/bin', LC_ALL='C')
    current, versions = os.uname().release, kernel_versions()
    print('运行:', current, '\n已装:', ', '.join(versions))
    if len(versions) <= 2:
        print('已装不超过两版，不卸载内核。')
    if os.geteuid() != 0:
        need(not selected, '目标预览与执行均需本机 sudo')
        print('仅 RPM 概览。完整只读检查：sudo /usr/bin/python3 -I -B maintenance/cleanup.py')
        return
    mid = Path('/etc/machine-id').read_text().strip()
    need(re.fullmatch('[a-f0-9]{32}', mid) and checked(BOOT, True).is_mount(), '需要标准机器 ID 与独立 /boot')
    fd = os.open(BOOT, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, (fcntl.LOCK_EX if args.apply else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        maintain(args, versions, current, mid)
    finally:
        os.close(fd)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        raise SystemExit('STOP: ' + re.sub(r'[0-9a-f]{32}', '<id>', str(exc)))
