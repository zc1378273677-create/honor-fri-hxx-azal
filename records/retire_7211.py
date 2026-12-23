"""One-host Fedora 45 maintenance, 2026-12-21. No boot selection or reboot."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

BOOT = Path('/boot')
BLS = BOOT / 'loader/entries'
OLD, FALLBACK, CURRENT = (v + '-300.fc45.x86_64' for v in ('7.2.11', '7.3.8', '7.3.9'))
PACKAGES = ['kernel' + suffix + '-' + OLD for suffix in
            ('', '-core', '-modules', '-modules-core', '-modules-extra')]
TDX = 'initcall_blacklist=tdx_enable '
PRE = 'honor-042pre1-'
SHARED = f'honor-041pre1-{FALLBACK}.cpio'
AZAL = 'fri-hxx-azal-v0.2.cpio'
SCMD = 'fri-hxx-scmd-v03-rc1.cpio'
RETAIN = f'{PRE}{FALLBACK}.cpio'
HASH = 'f4d47add1e692b863be76b0ed85d9f3dfcfca48f6ceffa4a5a3ba137038a3478'
ARCHIVES = {SHARED: HASH, RETAIN: HASH,
            AZAL: 'c3ed08aa53c55ccb16fd2f705e9b1d2dc964df6330825096eadb4ea71867dcbb',
            SCMD: '67e8f6cd577e56e4cc980ae6cb0661127cda2e7d26596b866381ca764b3b50a7'}
# The first two entries refer to the same file. Retire both before that archive.
PROFILES = {'honor-0415-': ('HONOR 0.4.1.5 TDX', SHARED, TDX),
            'honor-041pre1-': ('HONOR 0.4.1-pre.1', SHARED, ''),
            'scmd-test-v03-rc1-': ('SCMD v0.3 RC1', SCMD, ''),
            'azal-test-v02-': ('AZAL v0.2', AZAL, ''),
            PRE: ('HONOR 0.4.2-pre.1 TDX', RETAIN, TDX)}
DNF = ['/usr/bin/dnf5', '--cacheonly', '--disable-repo=*',
       '--setopt=clean_requirements_on_remove=False', '-y']


def require(ok, why):
    if not ok:
        raise ValueError(why)


def run(*cmd):
    return subprocess.check_output(cmd, text=True, stdin=subprocess.DEVNULL).splitlines()


def checked(p):
    require(p.is_absolute() and p.resolve(strict=True) == p and p.is_file() and
            not p.is_symlink() and p.stat().st_uid == 0 and not p.stat().st_mode & 0o022
            and p.stat().st_size > 0, 'unexpected file or owner')
    return p


def fields(raw):
    out = {}
    for line in raw.decode('ascii').splitlines():
        parts = line.split()
        if parts and not parts[0].startswith('#'):
            require(len(parts) >= 2 and parts[0] not in out, 'ambiguous BLS')
            out[parts[0]] = ' '.join(parts[1:])
    return out


def validate(entries, mid):
    ref = mid + '-' + FALLBACK
    stock = fields(entries[ref])
    require(stock['title'] == f'Fedora Linux ({FALLBACK}) 45 (Workstation Edition)' and
            re.fullmatch(r'root=UUID=[0-9a-fA-F-]{36} ro rootflags=subvol=root rhgb quiet iommu=pt \$tuned_params',
                         stock['options']), 'unexpected stock template')
    for k in (CURRENT, FALLBACK, OLD):
        item = fields(entries[mid + '-' + k])
        require(item['version'] == k and item['linux'] == '/vmlinuz-' + k and
                item['initrd'] == f'/initramfs-{k}.img $tuned_initrd' and
                item['options'] == stock['options'] and 'TEST' not in item['title'], 'stock mismatch: ' + k)
    for tag, (label, image, extra) in PROFILES.items():
        expected = dict(stock, title=stock['title'] + ' [' + label + ' TEST]',
                        initrd='/' + image + ' ' + stock['initrd'], options=extra + stock['options'])
        require(fields(entries[tag + ref]) == expected, 'changed entry: ' + tag)
    rescue = fields(entries[mid + '-0-rescue'])
    require(rescue['linux'] == '/vmlinuz-0-rescue-' + mid and
            rescue['initrd'] == '/initramfs-0-rescue-' + mid + '.img', 'rescue mismatch')
    for key, raw in entries.items():
        if key != mid + '-' + OLD:
            require(OLD.encode() not in raw, 'another entry references 7.2.11')


def check_menu(ids, default):
    env = dict(s.split('=', 1) for s in run('/usr/bin/grub2-editenv', '-', 'list') if '=' in s)
    require(env.get('saved_entry') == default and not any(env.get(k) for k in (
        'next_entry', 'prev_saved_entry', 'tmp_saved_entry', 'blsdir', 'tuned_initrd', 'tuned_params')),
        'GRUB environment changed')
    for what, expected in [('DEFAULT', [default]), ('ALL', ids)]:
        lines = run('/usr/bin/grubby', '--info=' + what)
        require(sorted(s for s in lines if s.startswith('id=')) == sorted(f'id="{i}"' for i in expected),
                'grubby mismatch: ' + what)


def snapshot(ids):
    require({p.name for p in BLS.iterdir() if p.name.lower().endswith('.conf')} ==
            {i + '.conf' for i in ids}, 'unexpected BLS list')
    return {i: checked(BLS / (i + '.conf')).read_bytes() for i in ids}


def check_plan(plan):
    expected = [{'nevra': name, 'action': 'Remove', 'reason': 'User', 'repo_id': '@System'}
                for name in PACKAGES]
    require(set(plan) == {'version', 'rpms'} and plan['version'] == '1.0' and
            sorted(plan['rpms'], key=lambda x: x['nevra']) == sorted(expected, key=lambda x: x['nevra']),
            'DNF transaction is not exactly the five 7.2.11 packages')


def retire(entries, ref, backup, verify):
    targets = [(BLS / (tag + ref + '.conf'), entries[tag + ref]) for tag in PROFILES if tag != PRE]
    targets += [(BOOT / n, None) for n in (SHARED, SCMD, AZAL)]
    moved = []
    try:
        for path, expected in targets:
            data = checked(path).read_bytes()
            require(path.stat().st_nlink == 1 and (data == expected if expected is not None else
                    sha256(data).hexdigest() == ARCHIVES[path.name]), 'target changed')
            if expected is None:
                require(not any(path.name.encode() in checked(p).read_bytes() for p in BLS.iterdir()
                                if p.name.lower().endswith('.conf')), 'archive still referenced')
            dst = backup / path.name
            require(dst.resolve() == dst and not os.path.lexists(dst), 'backup collision')
            path.rename(dst)
            moved.append((path, dst, data))
        verify()
    except BaseException:
        # Restore archives first. Never overwrite a concurrently created file.
        for path, dst, data in reversed(moved):
            require(checked(dst).read_bytes() == data and path.resolve() == path and
                    not os.path.lexists(path), 'rollback conflict; inspect backup')
            dst.rename(path)
        print('已回退本次实验项移动；DNF 事务独立。')
        raise


def main():
    require(sys.argv[1:] in ([], ['--apply']), 'usage: retire_7211.py [--apply]')
    require(os.geteuid() == 0 and os.uname().release == CURRENT, 'run as root on 7.3.9')
    os.umask(0o077)
    os.environ.update(PATH='/usr/sbin:/usr/bin', LC_ALL='C')
    require(BOOT.is_mount() and BLS.resolve() == BLS and BLS.is_dir() and BLS.stat().st_uid == 0
            and not BLS.stat().st_mode & 0o022, 'unexpected boot layout')
    mid = Path('/etc/machine-id').read_text().strip()
    require(re.fullmatch('[a-f0-9]{32}', mid), 'machine ID')
    ref, default, old = [mid + '-' + k for k in (FALLBACK, CURRENT, OLD)]
    keep = {default, ref, PRE + ref, mid + '-0-rescue'}
    ids = keep | {old} | {tag + ref for tag in PROFILES}
    entries = snapshot(ids)
    validate(entries, mid)
    check_menu(ids, default)
    for name, digest in ARCHIVES.items():
        require(sha256(checked(BOOT / name).read_bytes()).hexdigest() == digest, 'archive mismatch: ' + name)
    for k in (OLD, CURRENT, FALLBACK, '0-rescue-' + mid):
        checked(BOOT / ('vmlinuz-' + k))
        checked(BOOT / ('initramfs-' + k + '.img'))
    require(sha256(Path('/sys/firmware/acpi/tables/DSDT').read_bytes()).hexdigest() ==
            '55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287', 'not stock DSDT')
    require(sorted(run('/usr/bin/rpm', '-q', *PACKAGES)) == sorted(PACKAGES), 'old RPM mismatch')
    print('已核对 9 个启动项、原厂表和 4 个归档。默认 7.3.9 原厂，无一次性启动。', flush=True)
    if not sys.argv[1:]:
        return
    backup = Path(tempfile.mkdtemp(prefix='.honor-retired-', dir=BOOT))
    require(backup.resolve() == backup and backup.parent == BOOT, 'backup directory')
    print('仅 root 可读的备份目录：', backup, flush=True)
    plan = backup / 'plan'
    run(*DNF, 'remove', '--no-autoremove', '--store=' + str(plan), *PACKAGES)
    check_plan(json.loads(checked(plan / 'transaction.json').read_text()))
    require(snapshot(ids) == entries, 'BLS changed before DNF')
    check_menu(ids, default)
    print('DNF：仅卸载 7.2.11 的 5 个包。', flush=True)
    subprocess.run([*DNF, 'replay', str(plan)], check=True, stdin=subprocess.DEVNULL)
    require(not set(PACKAGES).intersection(run('/usr/bin/rpm', '-qa')), 'old RPM remains')
    print('7.2.11 已卸载；复核其余启动项。', flush=True)

    def verify(wanted):
        require(snapshot(wanted) == {i: entries[i] for i in wanted}, 'BLS content changed')
        check_menu(wanted, default)
        for k in (CURRENT, FALLBACK, '0-rescue-' + mid):
            checked(BOOT / ('vmlinuz-' + k))
            checked(BOOT / ('initramfs-' + k + '.img'))
        require(sha256(checked(BOOT / RETAIN).read_bytes()).hexdigest() == HASH, '0.4.2-pre.1 CPIO')

    verify(ids - {old})
    retire(entries, ref, backup, lambda: verify(keep))
    print('完成：仅保留 7.3.9 原厂（默认）、7.3.8 原厂、7.3.8 + 0.4.2-pre.1 TDX、Rescue。')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        raise SystemExit('STOP: ' + re.sub('[0-9a-f]{32}', '<id>', str(exc)))
