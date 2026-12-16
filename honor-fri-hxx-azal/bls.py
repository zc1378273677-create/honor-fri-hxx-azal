"""Fedora 45 BLS experiment. Default is read-only; never selects a boot entry."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tempfile

K = '7.3.8-300.fc45.x86_64'
STOCK = '55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287'
CPIO = 'fri-hxx-azal-v0.2.cpio'
DIGEST = 'c3ed08aa53c55ccb16fd2f705e9b1d2dc964df6330825096eadb4ea71867dcbb'
TAG = 'azal-test-v02-'


def check(ok, why):
    if not ok:
        raise ValueError(why)


def command(*args):
    return subprocess.check_output(args, text=True, timeout=15).strip()


def render(raw):
    text = raw.decode('utf8')
    title = f'title Fedora Linux ({K}) 45 (Workstation Edition)'
    init = f'initrd /initramfs-{K}.img $tuned_initrd'
    required = [title, 'version '+K, 'linux /vmlinuz-'+K, init,
                'grub_users $grub_users', 'grub_arg --unrestricted', 'grub_class fedora']
    expected = {line.split()[0]: line.split() for line in required}
    keys = set(expected) | {'options'}
    seen = set()
    lines = text.split('\n')
    for i, line in enumerate(lines):
        check(re.fullmatch(r'[\t -~]*\r?', line), f'Invalid characters at BLS line {i+1}')
        tokens = list(re.finditer(r'[^ \t\r]+', line))
        if not tokens or tokens[0].group().startswith('#'):
            continue
        words = [t.group() for t in tokens]
        key = words[0]
        check(key in keys, f'Unknown BLS field at line {i+1}')
        check(key not in seen, f'Duplicate {key} at BLS line {i+1}')
        seen.add(key)
        if key == 'options':
            check(re.fullmatch(r'options root=UUID=[0-9a-fA-F-]{36} ro rootflags=subvol=root rhgb quiet iommu=pt \$tuned_params', ' '.join(words)), f'Unexpected options at BLS line {i+1}')
        else:
            check(words == expected[key], f'Unexpected {key} at BLS line {i+1}')
        if key in ('title', 'initrd'):
            pos = tokens[-1].end() if key == 'title' else tokens[1].start()
            addition = ' [AZAL v0.2 TEST]' if key == 'title' else '/'+CPIO+' '
            lines[i] = line[:pos] + addition + line[pos:]
    check(seen == keys, 'Missing BLS fields: '+', '.join(sorted(keys-seen)))
    return '\n'.join(lines).encode()


def publish(path, content):
    # Publish a complete file without replacing any existing directory entry.
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.azal-', delete=True) as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
        os.link(f.name, path)


def remove_matching(path, content):
    check(not path.is_symlink() and path.is_file() and path.read_bytes()==content, 'Not ours: '+str(path))
    check(path.resolve()==path and path.name.startswith((TAG, 'fri-hxx-azal-')), 'Unexpected target')
    path.unlink()


def change(boot, entry_id, blob, action, label, verify):
    check(re.fullmatch('[0-9a-f]{32}-'+re.escape(K), entry_id), 'Wrong saved_entry')
    check(sha256(blob).hexdigest()==DIGEST, 'Archive mismatch')
    folder = boot/'loader/entries'
    check(folder.resolve()==folder and folder.is_dir(), 'Unexpected BLS path')
    source = folder/(entry_id+'.conf')
    check(source.is_file() and not source.is_symlink(), 'Missing stock entry')
    raw = source.read_bytes()
    test = folder/(TAG+entry_id+'.conf')
    image = boot/CPIO
    wanted = [(image, blob), (test, render(raw))]
    for path, data in wanted:
        check(not path.is_symlink(), 'Symlink refused')
        if path.exists():
            check(path.is_file() and path.read_bytes()==data, 'Unexpected existing file: '+str(path))
    if action == 'remove':
        for path,data in reversed(wanted):
            if path.exists():
                remove_matching(path, data)
        return
    check(not any(p.exists() for p,_ in wanted), 'Already staged or incomplete; inspect first')
    if action == 'preview':
        print('READ ONLY:', image, test, sep='\n')
        print('\n'.join(l for l in wanted[1][1].decode().splitlines() if l.startswith(('title ', 'initrd '))))
        return
    check(action=='install', 'Invalid action')
    created = []
    try:
        for path,data in wanted:
            publish(path,data)
            created.append((path,data))
            label(path)
        check(source.read_bytes()==raw, 'Stock entry changed')
        verify(test.stem)
    except BaseException:
        for path,data in reversed(created):
            if path.exists() and not path.is_symlink() and path.is_file() and path.read_bytes()==data:
                remove_matching(path,data)
        raise


def environment():
    env = dict(l.split('=',1) for l in command('/usr/bin/grub2-editenv','-','list').splitlines() if '=' in l)
    check(not any(env.get(k) for k in ('next_entry','prev_saved_entry','blsdir','tuned_initrd')), 'Pending boot or custom initrd/BLS directory')
    return env.get('saved_entry','')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('action', nargs='?', default='preview', choices=['preview','install','remove'])
    p.add_argument('--recovery-tested',action='store_true')
    args = p.parse_args()
    check(os.geteuid()==0, 'Requires local administrator for protected BLS and DSDT reads')
    os.environ['PATH'] = '/usr/sbin:/usr/bin'
    boot = Path('/boot')
    check(boot.is_mount() and boot.resolve()==boot, 'Expected separate /boot')
    entry = environment()
    if args.action != 'remove':
        check(os.uname().release==K, 'Unexpected kernel')
        for key,val in [('sys_vendor','HONOR'),('product_name','FRI-HXX'),('board_name','FRI-HXX-PCB'),('bios_version','1.15')]:
            check((Path('/sys/class/dmi/id')/key).read_text().strip()==val,'DMI mismatch: '+key)
        check(sha256(Path('/sys/firmware/acpi/tables/DSDT').read_bytes()).hexdigest()==STOCK, 'Not stock DSDT')
        check('[none]' in Path('/sys/kernel/security/lockdown').read_text(), 'Kernel lockdown')
        check('CONFIG_ACPI_TABLE_UPGRADE=y' in (boot/('config-'+K)).read_text().splitlines(), 'Kernel lacks override support')
        for name in ['vmlinuz-'+K,'initramfs-'+K+'.img']:
            check((boot/name).is_file() and (boot/name).stat().st_size>0, 'Missing '+name)
        check(command('/usr/bin/grubby','--default-kernel')=='/boot/vmlinuz-'+K, 'Wrong default')
        check('id="'+entry+'"' in command('/usr/bin/grubby','--info=DEFAULT').splitlines(), 'Default ID mismatch')
        check('blscfg' in (boot/'grub2/grub.cfg').read_text(), 'Cannot verify blscfg')
    if args.action=='install':
        check(args.recovery_tested,'First verify manual GRUB access and recovery')
    def verify(test_id):
        check(environment()==entry, 'Saved entry changed')
        info = command('/usr/bin/grubby','--info=ALL').splitlines()
        check('id="'+test_id+'"' in info, 'Test entry not detected')
        check('id="'+entry+'"' in command('/usr/bin/grubby','--info=DEFAULT').splitlines(), 'Default ID changed')
    change(boot,entry,((boot/CPIO) if args.action=='remove' and (boot/CPIO).is_file() else Path(__file__).resolve().with_name(CPIO)).read_bytes(),args.action,
           lambda path: command('/usr/bin/restorecon',str(path)),verify)
    print(args.action, 'OK; no boot scheduled')


if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        raise SystemExit(f'STOP: {exc}')
