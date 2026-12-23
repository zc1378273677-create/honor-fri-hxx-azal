"""FRI-HXX 7.3.10: preview or add one persistent GPIO18 TDX BLS entry."""
import argparse
import fcntl
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.append(str(HERE))  # local maintenance module under python -I
import cleanup as c

VERSION = '0.4.3-pre.1'
SSDT22 = 'ef4d776d5ffb682e0d0a30ded7e1fa4c1cfc145938066f14056bed47c5b6a212'
GENERATOR = '6c038227d4cc85661d686511eba0423dec24a558e7bf0c6a799bee8151c77239'
LIVE = Path('/sys/firmware/acpi/tables')


def archive(dsdt):
    # Reuse only the verified AML/newc builder, never the old kernel's CPIO or installer.
    path = HERE.parent / 'github-v0.4.2/source/honor.py'
    code = path.read_bytes()
    c.need(hashlib.sha256(code).hexdigest() == GENERATOR, 'v0.4.2 生成器校验失败')
    ns = {'__name__': 'aml_builder'}
    exec(compile(code, str(path), 'exec'), ns)
    data = ns['cpio'](ns['build'](dsdt))
    c.need(hashlib.sha256(data).hexdigest() == c.CPIO, '归档摘要异常')
    return data


def platform_check():
    c.require_stock()
    for key, value in {'sys_vendor': 'HONOR', 'product_name': 'FRI-HXX',
                       'board_name': 'FRI-HXX-PCB', 'bios_version': '1.15'}.items():
        c.need((Path('/sys/class/dmi/id') / key).read_text().strip() == value, key)
    c.need(hashlib.sha256((LIVE / 'SSDT22').read_bytes()).hexdigest() == SSDT22, 'SSDT22 不匹配')
    secure = Path('/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c').read_bytes()
    c.need(len(secure) == 5 and secure[4] == 0 and '[none]' in Path('/sys/kernel/security/lockdown').read_text(),
           '安全状态不支持；不要降低设置')
    config = c.checked(c.BOOT / ('config-' + c.K10)).read_text().splitlines()
    for flag in ('ACPI_TABLE_UPGRADE', 'KALLSYMS', 'GPIO_ACPI', 'GPIOLIB', 'PINCTRL_AMD'):
        c.need('CONFIG_' + flag + '=y' in config, flag)
    c.need(set(re.findall(r'^vendor_id\s*:\s*(\S+)', Path('/proc/cpuinfo').read_text(), re.M)) ==
           {'AuthenticAMD'}, 'CPU 不匹配')
    with Path('/proc/kallsyms').open() as syms:
        c.need(sum(l.split()[1:] == ['t', 'tdx_enable'] for l in syms) == 1, 'TDX 符号不匹配')
    c.need('blscfg' in (c.BOOT / 'grub2/grub.cfg').read_text(), '不是传统 GRUB BLS')
    c.need(not any(s.startswith('menu_auto_hide=') and s.split('=', 1)[1]
                   for s in c.run('/usr/bin/grub2-editenv', '-', 'list')), 'GRUB 菜单隐藏')
    c.need(Path('/sys/bus/platform/drivers/amd_gpio/AMDI0030:00').is_dir() and
           re.search(r'\bamd_gpio\s+18\s+ACPI:Event\s*$', Path('/proc/interrupts').read_text(), re.M),
           '未核实 GPIO 18')
    for dev, name in [('00:02.2', 'GPP6'), ('02:00.0', 'GPP6.WLAN')]:
        path = Path('/sys/bus/pci/devices/0000:' + dev + '/firmware_node/path')
        c.need(path.read_text().strip() == '\\_SB_.PCI0.' + name, 'PCI 路由变化')
    for module, param, value in [('acpi', 'ec_no_wakeup', 'N'), ('gpiolib_acpi', 'ignore_wake', '(null)'),
                                 ('gpiolib_acpi', 'ignore_interrupt', '(null)')]:
        path = Path('/sys/module') / module / 'parameters' / param
        c.need(path.read_text().strip() == value, '已有唤醒策略: ' + param)


def plan(before, mid, versions, blob):
    active = c.validate(before, mid, versions)
    c.need(VERSION not in active and '0.4.2' in active, '已安装或缺少 7.3.9 回退项')
    fallback = c.fields(before[active['0.4.2'].entry(mid)])
    c.need(c.TDX in fallback['options'].split(), '7.3.9 TDX 回退项不匹配')
    p = c.PROFILES[VERSION]
    src = c.fields(before[c.original(mid, c.K10)])
    c.need('iommu=pt' in src['options'].split(), '原厂项未保留 iommu=pt')
    src['title'] += ' [HONOR 0.4.3-pre.1 GPIO18 TDX TEST]'
    src['initrd'] = '/' + p.image + ' ' + src['initrd']
    src['options'] = f'{c.TDX} {c.GPIO18} ' + src['options']
    entry = ''.join(f'{k} {v}\n' for k, v in src.items()).encode('ascii')
    items = {c.BOOT / p.image: blob, p.entry(mid): entry}
    c.need(not before.keys() & items.keys(), '目标已存在')
    c.need(not any(p.image.encode() in data for path, data in before.items() if path.parent == c.BLS),
           '归档已被引用')
    c.validate(before | items, mid, versions)
    return items


def publish(items, verify):
    image, entry = items
    made = []
    try:
        for path, data in items.items():
            c.need(path.resolve() == path and not os.path.lexists(path), '目标冲突')
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.honor-stage-') as tmp:
                tmp.write(data)
                tmp.flush()
                os.fsync(tmp.fileno())
                os.link(tmp.name, path)
                made.append((path, os.fstat(tmp.fileno()).st_ino))
            c.run('/usr/bin/restorecon', str(path))
            c.need(c.checked(path).read_bytes() == data, '回读失败')
        verify()
    except BaseException:
        for path, ino in reversed(made):
            if path == image:
                c.need(not os.path.lexists(entry) and all(image.name.encode() not in c.checked(other).read_bytes()
                       for other in c.bls_files()), '仍有引用，保留归档')
            c.need(c.checked(path).stat().st_ino == ino and path.stat().st_nlink == 1 and
                   path.read_bytes() == items[path], '目标改变，停止回滚')
            path.unlink()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--install', action='store_true', help='预览后交互确认；默认只读')
    args = parser.parse_args()
    os.umask(0o077)
    os.environ.update(PATH='/usr/sbin:/usr/bin', LC_ALL='C')
    c.need(os.geteuid() == 0 and os.uname().release == c.K10, '请在 7.3.10 原厂项使用 sudo')
    mid = Path('/etc/machine-id').read_text().strip()
    c.need(re.fullmatch('[a-f0-9]{32}', mid) and c.checked(c.BOOT, True).is_mount(), 'ID 或 /boot 异常')
    versions = c.kernel_versions()
    def snapshot():
        return c.snapshot(mid, versions, c.K10)
    platform_check()
    before = snapshot()
    c.inventory(before, mid, versions, c.K10)
    items = plan(before, mid, versions, archive((LIVE / 'DSDT').read_bytes()))
    image, entry = items
    print(c.fields(items[entry])['title'])
    print('新归档:', image.name, '；原有文件不变。')
    print(c.TDX, c.GPIO18, 'iommu=pt；不禁用 EC，不改默认，不重启。')
    if not args.install:
        return
    print('可能影响 Wi-Fi 唤醒、音频及电源管理，iommu=pt 可能减弱 DMA 隔离。')
    if input('已验证救援、接受风险并安装请输入 INSTALL，其他输入取消：').strip() != 'INSTALL':
        print('已取消，无写入。')
        return
    fd = os.open(c.BOOT, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        platform_check()
        c.need(snapshot() == before, '菜单已变化')
        def verify():
            after = snapshot()
            c.need(after == before | items, '安装后菜单与计划不符')
            c.inventory(after, mid, versions, c.K10)
        publish(items, verify)
        print('安装完成；原有启动项逐字节未变，等待手选测试。')
    finally:
        os.close(fd)


if __name__ == '__main__':
    try:
        main()
    except (OSError, EOFError, KeyError, ValueError, subprocess.SubprocessError) as exc:
        raise SystemExit('STOP: ' + re.sub(r'[0-9a-f]{32}', '<id>', str(exc)))
