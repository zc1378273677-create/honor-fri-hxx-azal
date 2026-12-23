#!/usr/bin/python3 -I
"""HONOR FRI-HXX 0.4.4: Fedora 45 classic GRUB kernel-install plugin."""
import argparse
import fcntl
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

BOOT = Path('/boot')
BLS = BOOT / 'loader/entries'
HOOK = Path('/etc/kernel/install.d/99-honor-fri.install')
TABLES = Path('/sys/firmware/acpi/tables')
MODULES = Path('/usr/lib/modules')
TAG = 'honor-044-'
TITLE = ' [HONOR 0.4.4 TDX GPIO18]'
GPIO = 'gpiolib_acpi.ignore_wake=AMDI0030:00@18'
TDX = GPIO + ' initcall_blacklist=tdx_enable'
STOCK = '55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287'
PATCHED = 'a28d3d4d06ae50014f3a252c1c59fa59b45a21755f80a8bb4b92ec6f5c62b450'
SSDT13 = '94e5e29eeef07fd84502e981038fdd22ace2b804bfd04d2c40ecdd69b7c67674'
CPIO = 'f4d47add1e692b863be76b0ed85d9f3dfcfca48f6ceffa4a5a3ba137038a3478'
KERNEL = re.compile(r'(\d+)\.(\d+)\.(\d+)-(\d+)\.fc45\.x86_64')
OPTIONS = re.compile(r'root=UUID=[a-fA-F0-9-]{36} ro rootflags=subvol=root rhgb quiet iommu=pt( \$tuned_params)?')
OWNER = 0


def need(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(*args):
    return subprocess.check_output(args, stdin=subprocess.DEVNULL, text=True, timeout=60).splitlines()


def checked(p, directory=False):
    need(p.is_absolute() and p.resolve(strict=True) == p, '链接或路径异常')
    st = p.stat()
    need(st.st_uid == OWNER and not st.st_mode & 0o022, '属主或写权限异常')
    need(p.is_dir() if directory else p.is_file() and st.st_size > 0, '文件类型或长度异常')
    return p


def version(k):
    match = KERNEL.fullmatch(k)
    need(match, '仅接受标准 Fedora 45 x86_64 内核')
    return tuple(map(int, match.groups()))


def targets(mid, k):
    need(re.fullmatch('[0-9a-f]{32}', mid) and version(k) >= (7, 3, 10, 300), 'ID 或目标内核不支持')
    ident = mid + '-' + k
    return BLS / (ident + '.conf'), BOOT / (TAG + k + '.cpio'), BLS / (TAG + ident + '.conf')


def fields(raw):
    need(all(b in (9, 10) or 32 <= b < 127 for b in raw), '非标准 BLS 编码')
    out = {}
    for line in raw.decode('ascii').splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        key, val = line.split(None, 1)
        need(key not in out and key in ('title', 'version', 'linux', 'initrd', 'options',
             'grub_users', 'grub_arg', 'grub_class', 'sort-key', 'machine-id'), '未知或重复 BLS 字段')
        out[key] = val.strip()
    return out


def render(raw, k):
    version(k)
    f = fields(raw)
    need(f['version'] == k and f['linux'] == '/vmlinuz-' + k and
         f['title'].startswith('Fedora Linux (' + k + ') 45 ') and 'HONOR' not in f['title']
         and 'TEST]' not in f['title'], '原厂标题或版本不匹配')
    init = '/initramfs-' + k + '.img'
    need(f['initrd'] in (init, init + ' $tuned_initrd') and OPTIONS.fullmatch(f['options']),
         '拒绝叠加归档、黑名单、GPIO 或其他非基线参数')
    f['title'] += TITLE
    f['initrd'] = '/' + TAG + k + '.cpio ' + f['initrd']
    f['options'] = TDX + ' ' + f['options']
    return encode(f)


def encode(f):
    return ''.join(f'{key} {val}\n' for key, val in f.items()).encode('ascii')


def platform(initial):
    for key, value in {'sys_vendor': 'HONOR', 'product_name': 'FRI-HXX',
                       'board_name': 'FRI-HXX-PCB', 'bios_version': '1.15'}.items():
        need((Path('/sys/class/dmi/id') / key).read_text().strip() == value, key)
    need(set(re.findall(r'^vendor_id\s*:\s*(\S+)', Path('/proc/cpuinfo').read_text(), re.M)) ==
         {'AuthenticAMD'}, 'CPU 不匹配')
    secure = Path('/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c').read_bytes()
    need(len(secure) == 5 and secure[-1] == 0 and '[none]' in Path('/sys/kernel/security/lockdown').read_text(),
         '安全状态不支持；不要降低安全设置')
    grub = Path('/etc/default/grub').read_text().splitlines()
    need('GRUB_DEFAULT=saved' in grub and 'GRUB_ENABLE_BLSCFG=true' in grub and
         not any(re.match(r'\s*GRUB_SAVEDEFAULT=', s) for s in grub) and
         'blscfg' in checked(BOOT / 'grub2/grub.cfg').read_text(), 'GRUB 设置不支持')
    need(sha((TABLES / 'SSDT13').read_bytes()) == SSDT13, 'SSDT13 变化')
    need(sha((TABLES / 'SSDT22').read_bytes()) == 'ef4d776d5ffb682e0d0a30ded7e1fa4c1cfc145938066f14056bed47c5b6a212'
         and Path('/sys/bus/platform/drivers/amd_gpio/AMDI0030:00').is_dir(), 'GPIO 平台变化')
    live = (TABLES / 'DSDT').read_bytes()
    if initial:
        need(sha(live) == STOCK and 'initcall_blacklist' not in Path('/proc/cmdline').read_text().replace('-', '_'),
             '首次安装须从原厂启动')
    return archive(live)


def check_target(k, mid):
    version(k)
    for name in ('config', 'System.map', 'vmlinuz'):
        p = checked(BOOT / (name + '-' + k))
        need(sha(p.read_bytes()) == sha(checked(MODULES / k / name).read_bytes()), '目标内核文件不一致: ' + name)
    cfg = (BOOT / ('config-' + k)).read_text().splitlines()
    for flag in ('ACPI_TABLE_UPGRADE', 'KALLSYMS', 'BLK_DEV_INITRD', 'AMD_IOMMU', 'SUSPEND',
                 'GPIO_ACPI', 'GPIOLIB', 'PINCTRL_AMD'):
        need('CONFIG_' + flag + '=y' in cfg, '目标缺少 ' + flag)
    with (BOOT / ('System.map-' + k)).open() as syms:
        need(sum(s.split()[1:] == ['t', 'tdx_enable'] for s in syms) == 1, '目标 tdx_enable 不唯一或不存在')
    init = checked(BOOT / ('initramfs-' + k + '.img'))
    need(os.access(init, os.R_OK), '需要 root 检查 initramfs')
    listing = run('/usr/bin/lsinitrd', str(init))
    need(any('lib/modules/' + k + '/' in s for s in listing) and
         not any('kernel/firmware/acpi/' in s for s in listing), 'initramfs 版本不符或已有 ACPI 表')
    rescue = fields(checked(BLS / (mid + '-0-rescue.conf')).read_bytes())
    for key, value in [('linux', '/vmlinuz-0-rescue-' + mid), ('initrd', '/initramfs-0-rescue-' + mid + '.img')]:
        need(rescue[key] == value, 'Rescue 异常')
        checked(BOOT / value[1:])


def menu():
    return {p: checked(p).read_bytes() for p in checked(BLS, True).iterdir() if p.name.lower().endswith('.conf')}


def saved():
    env = dict(s.split('=', 1) for s in run('/usr/bin/grub2-editenv', '-', 'list') if '=' in s)
    need(not any(env.get(s) for s in ('next_entry', 'prev_saved_entry', 'tmp_saved_entry', 'blsdir',
                                     'menu_auto_hide', 'tuned_params', 'tuned_initrd')), '一次性启动或 GRUB 环境冲突')
    return env['saved_entry']


def verify(expected, default):
    need(menu() == expected and saved() == default, '菜单内容或 saved_entry 发生变化')
    for what, ids in [('DEFAULT', [default]), ('ALL', [p.stem for p in expected])]:
        seen = [l for l in run('/usr/bin/grubby', '--info=' + what) if l.startswith('id=')]
        need(sorted(seen) == sorted('id="' + i + '"' for i in ids), 'grubby 核验失败: ' + what)


def select(old, new, files):
    verify(files, old)
    try:
        run('/usr/bin/grub2-editenv', '-', 'set', 'saved_entry=' + new)
        verify(files, new)
    except BaseException:
        if saved() == new:
            run('/usr/bin/grub2-editenv', '-', 'set', 'saved_entry=' + old)
        verify(files, old)
        raise


def publish(p, data, mode):
    checked(p.parent, True)
    need(p.resolve() == p and not os.path.lexists(p), '目标已有文件或链接')
    with tempfile.NamedTemporaryFile(dir=p.parent, prefix='.honor-new-') as f:
        f.write(data)
        f.flush()
        os.fchmod(f.fileno(), mode)
        os.fsync(f.fileno())
        os.link(f.name, p)


def discard(p, data):
    need(checked(p).read_bytes() == data and p.stat().st_nlink == 1, '内容或引用变化，保留文件')
    if p.parent == BOOT:
        need(not any(p.name.encode() in b for b in menu().values()), 'CPIO 仍被引用')
    p.unlink()


def add(mid, k, blob, deploy=None, preview=False):
    stock, image, entry = targets(mid, k)
    check_target(k, mid)
    before = menu()
    if deploy is not None:
        fallback = '7.3.9-300.fc45.x86_64'
        base = BLS / (mid + '-' + fallback + '.conf')
        old = BLS / ('honor-042-' + base.name)
        old_image = checked(BOOT / ('honor-042-' + fallback + '.cpio'))
        checked(BOOT / ('vmlinuz-' + fallback))
        checked(BOOT / ('initramfs-' + fallback + '.img'))
        expected = fields(render(before[base], fallback))
        expected['title'] = expected['title'].removesuffix(TITLE) + ' [HONOR 0.4.2 TDX TEST]'
        expected['initrd'] = expected['initrd'].replace('/' + TAG, '/honor-042-', 1)
        expected['options'] = expected['options'].removeprefix(GPIO + ' ')
        need(fields(before[old]) == expected and sha(old_image.read_bytes()) == CPIO,
             '7.3.9 + 0.4.2 TDX 回退路径不匹配')
    default = saved()
    need(default in (stock.stem, entry.stem), '目标不是 Fedora 当前默认内核，保留原选择')
    verify(before, default)
    raw = render(before[stock], k)
    need(sha(blob) == CPIO and not any(image.name.encode() in b for p, b in before.items() if p != entry),
         '归档不匹配或存在其他引用')
    exists = entry in before or os.path.lexists(image)
    if exists:
        need(before.get(entry) == raw and checked(image).read_bytes() == blob, '已有残缺或改动过的实验项')
    else:
        need(default == stock.stem, '原厂默认项不匹配')
    if deploy is not None:
        need(not os.path.lexists(HOOK), '插件已存在，请先核实状态')
    print(f'{k}: {len(before)} 项 → {len(before) + int(not exists)} 项；默认目标：{fields(raw)["title"]}', flush=True)
    if preview:
        return
    made = []
    try:
        items = [] if exists else [(image, blob, 0o600), (entry, raw, 0o600)]
        if deploy is not None:
            items.append((HOOK, deploy, 0o755))
        for p, data, mode in items:
            publish(p, data, mode)
            made.append((p, data))
            run('/usr/bin/restorecon', str(p))
            need(checked(p).read_bytes() == data, '回读失败')
        after = before | {entry: raw}
        if default != entry.stem:
            select(default, entry.stem, after)
        else:
            verify(after, default)
    except BaseException:
        if saved() == stock.stem:
            for p, data in reversed(made):
                discard(p, data)
        raise


def owned(mid, k, files):
    stock, image, entry = targets(mid, k)
    raw = files[entry]
    if stock in files:
        original = files[stock]
    else:
        # Fedora 20-grub.install already removed the stock BLS on kernel removal.
        f = fields(raw)
        f['title'] = f['title'].removesuffix(TITLE)
        f['options'] = f['options'].removeprefix(TDX + ' ')
        f['initrd'] = f['initrd'].removeprefix('/' + image.name + ' ')
        original = encode(f)
    need(render(original, k) == raw, '非本版生成的启动项')
    blob = checked(image).read_bytes()
    need(sha(blob) == CPIO and not any(image.name.encode() in b for p, b in files.items() if p != entry),
         '归档不匹配或被共享')
    return [(entry, raw), (image, blob)]


def remove_kernel(mid, k):
    stock, image, entry = targets(mid, k)
    files = menu()
    if entry not in files:
        return
    need(k != os.uname().release and saved() not in (entry.stem, stock.stem), '拒绝清理运行中或默认内核')
    for p, data in owned(mid, k, files):
        discard(p, data)


def uninstall(mid, source, apply):
    files = menu()
    need(checked(HOOK).read_bytes() == source, '插件已改变')
    current = os.uname().release
    stock, _, _ = targets(mid, current)
    need(sha((TABLES / 'DSDT').read_bytes()) == STOCK, '请先手选当前内核原厂项')
    render(files[stock], current)
    checked(BOOT / ('vmlinuz-' + current))
    checked(BOOT / ('initramfs-' + current + '.img'))
    affected = []
    for p in files:
        if p.stem.startswith(TAG + mid + '-'):
            affected.extend(owned(mid, p.stem.removeprefix(TAG + mid + '-'), files))
    default = saved()
    verify(files, default)
    need(default == stock.stem or default in [p.stem for p, _ in affected if p.parent == BLS], '默认项不属于本版')
    print('撤销插件及本版启动项数:', len(affected) // 2, '；恢复原厂默认:', current)
    if not apply:
        return
    if default != stock.stem:
        select(default, stock.stem, files)
    discard(HOOK, source)
    for path, data in affected:
        discard(path, data)
        files.pop(path, None)
    verify(files, stock.stem)


def main():
    os.umask(0o077)
    os.environ.update(PATH='/usr/sbin:/usr/bin', LC_ALL='C')
    need(os.geteuid() == 0 and checked(BOOT, True).is_mount(), '需要 root 和独立 /boot')
    mid = Path('/etc/machine-id').read_text().strip()
    need(re.fullmatch('[0-9a-f]{32}', mid), '机器 ID 格式异常')
    src = Path(__file__).resolve()
    plugin = src == HOOK and sys.argv[1:2] in (['add'], ['remove'])
    fd = os.open(BOOT, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if plugin:
            check_env(mid)
            action, k = sys.argv[1:3]
            if action == 'remove':
                remove_kernel(mid, k)
            else:
                add(mid, k, platform(False))
            return
        parser = argparse.ArgumentParser(allow_abbrev=False)
        parser.add_argument('action', choices=['preview', 'install', 'status', 'uninstall'], default='preview', nargs='?')
        parser.add_argument('--apply', action='store_true')
        args = parser.parse_args()
        k = os.uname().release
        if args.action == 'uninstall':
            uninstall(mid, src.read_bytes(), args.apply)
        elif args.action == 'status':
            files = menu()
            default = saved()
            verify(files, default)
            print('默认:', fields(files[BLS / (default + '.conf')])['title'])
            print('插件:', '匹配' if checked(HOOK).read_bytes() == src.read_bytes() else '不匹配')
            for path in files:
                if path.stem.startswith(TAG + mid + '-'):
                    ver = path.stem.removeprefix(TAG + mid + '-')
                    owned(mid, ver, files)
                    print('已核对:', ver)
        else:
            need(not args.apply, '安装必须交互确认')
            blob = platform(True)
            source = src.read_bytes()
            add(mid, k, blob, source, preview=True)
            print('将安装 kernel-install 插件，兼容更新自动设为 HONOR 默认；保留原厂、Rescue，不重启。')
            if args.action == 'install':
                print('ACPI 覆盖可能影响音频与唤醒，iommu=pt 降低 DMA 隔离；静态校验不保证能启动。')
                if input('已验证救援并接受自动切换默认项，输入 INSTALL，其他取消：').strip() != 'INSTALL':
                    return
                add(mid, k, platform(True), source)
                print('安装、菜单和默认项复核通过。')
    finally:
        os.close(fd)


def check_env(mid):
    # On this Fedora host systemd detects the ESP, but 20-grub.install explicitly
    # writes classic BLS under /boot. Never use the supplied ESP as our output path.
    need(os.getenv('KERNEL_INSTALL_MACHINE_ID') == mid and os.getenv('KERNEL_INSTALL_LAYOUT') == 'other'
         and os.getenv('KERNEL_INSTALL_BOOT_ROOT') in ('/boot', '/boot/efi')
         and os.getenv('KERNEL_INSTALL_BOOT_ENTRY_TYPE') != 'type2'
         and os.getenv('KERNEL_INSTALL_ROOT', '/') in ('', '/'), '非本机传统 Fedora 启动环境')


def seal(data,rev):
    x=bytearray(data); x[4:8]=len(x).to_bytes(4,'little'); x[24:28]=rev.to_bytes(4,'little')
    x[9]=(x[9]-sum(x))%256
    return bytes(x)

def build(stock):
    need(sha(stock)==STOCK,'需要匹配的原厂 DSDT。请先从未覆盖的原厂条目启动。')
    x=bytearray(stock)
    for i in (0x5a8,0x5be,0x5d4,0x762):
        need(x[i:i+4]==b'SCMD','Unexpected SCMD reference'); x[i]=ord('Z')
    x+=b'\x10\x1e\x5c\x2f\x03_SB_PCI0GP17\x5b\x82\x0cAZAL\x08_ADR\x0a\x06'
    x+=b'\x10\x12\x5c_SB_\x14\x0bSCMD\x00\x5cZCMD'
    result=seal(x,4)
    need(sha(result)==PATCHED and sum(result)%256==0,'Unexpected candidate')
    return result

def cpio(aml):
    out=bytearray()
    items=[(n,0o40755,b'') for n in ('kernel','kernel/firmware','kernel/firmware/acpi')]
    items += [('kernel/firmware/acpi/DSDT.aml',0o100600,aml),('TRAILER!!!',0,b'')]
    for num,(name,mode,body) in enumerate(items,1):
        fields=(num,mode,0,0,2 if mode==0o40755 else 1,0,len(body),0,0,0,0,len(name)+1,0)
        out.extend(('070701'+''.join(f'{v:08x}' for v in fields)+name+'\0').encode())
        out.extend(bytes(-len(out)%4));out.extend(body);out.extend(bytes(-len(out)%4))
    return bytes(out)+bytes(-len(out)%512)

def archive(live):
    # A verified Rev 4 table may already be active during an update. Never patch it twice.
    aml = live if sha(live) == PATCHED else build(live)
    blob = cpio(aml)
    need(sha(blob) == CPIO, '归档不匹配')
    return blob


if __name__ == '__main__':
    try:
        main()
    except (ValueError, EOFError, OSError, KeyError, subprocess.SubprocessError) as exc:
        print('HONOR STOP:', re.sub('[0-9a-f]{32}', '<id>', str(exc)), file=sys.stderr)
        # Never abort a distribution kernel transaction because the optional profile failed.
        if not (Path(__file__).resolve() == HOOK and sys.argv[1:2] in (['add'], ['remove'])):
            raise SystemExit(1)
