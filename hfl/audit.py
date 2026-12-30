"""One-shot RPM helper. No request data, shell, boot tools, ACPI capture or write operation."""
from hashlib import sha256
import json
import os
import re
import sys

from . import bls, catalog, config, entries, fedora, kernels, menu, patch, probe


OLD_SHA256 = 'f4d47add1e692b863be76b0ed85d9f3dfcfca48f6ceffa4a5a3ba137038a3478'
GPIO = 'gpiolib_acpi.ignore_wake=AMDI0030:00@18'
TDX = 'initcall_blacklist=tdx_enable'
# Only compare the formats actually produced by these releases. No transformation
# of another tool's files. Unlike cleanup.py, retirement is never offered here.
LEGACY = {
    '0.5.0': ('0.5.0 TDX GPIO18 FAN', (GPIO, TDX)),
    'FAN01': ('FAN01 TEST', (GPIO, TDX)),
    '0.4.4': ('0.4.4 TDX GPIO18', (GPIO, TDX)),
    '0.4.3': ('0.4.3 TDX TEST', (TDX,)),
}
TRIAL = {'0.4.2-pre.1': (7, 3, 8, 300), '0.4.2': (7, 3, 9, 300), '0.4.3-pre.1': (7, 3, 10, 300)}


def _renderings(raw, release, tag, profile):
    """Derive the expected BLS from the same kernel's stock entry, not its title alone."""
    stock = bls.stock_fields(raw, release)
    if tag == 'HFL':
        yield bls.render(raw, release, profile)[0]
        return
    options = stock['options']
    words = options.split()
    if tag in TRIAL:
        if catalog.number(release) != TRIAL[tag]:
            return
        extra = (GPIO,) if tag == '0.4.3-pre.1' else ()
        if 'iommu=pt' not in words:
            options = 'iommu=pt ' + options
        name = tag + (' GPIO18' if extra else '')
        variants = [(name + ' TDX TEST', (TDX, *extra))]
        if not extra:
            variants.append((name + ' TEST', ()))
    else:
        if (catalog.number(release) < catalog.PLUGIN_FLOOR or
                not re.fullmatch(bls.BASE_OPTIONS.pattern + r' iommu=pt( \$tuned_params)?', options)):
            return
        variants = [LEGACY[tag]]
    for label, args in variants:
        expected = stock | {'title': stock['title'] + f' [HONOR {label}]',
                            'options': ' '.join((*args, options)),
                            'initrd': f"/{catalog.PREFIX[tag]}{release}.cpio " + stock['initrd']}
        yield ''.join(f'{key} {value}\n' for key, value in expected.items()).encode('ascii')


def _pair(files, mid, release, tag, image, profile):
    stock = f'{mid}-{release}.conf'
    entry = catalog.PREFIX[tag] + stock
    data = files.get(entry)
    if image is None:
        return 'no-archive' if data is not None else None
    if data is None:
        return 'no-entry'
    if stock not in files:
        return 'no-stock'
    name = f'{catalog.PREFIX[tag]}{release}.cpio'.encode()
    if any(name in raw.lower() for key, raw in files.items() if key != entry):
        return 'shared'
    digest = patch.H56_CPIO_SHA256 if tag in ('HFL', 'FAN01', '0.5.0') else OLD_SHA256
    if image != digest:
        return 'mismatch'
    try:
        source = files[stock]
        fields = bls.stock_fields(source, release)
        if fields.get('machine-id', mid) != mid:
            return 'mismatch'
        bls.stock_options(fields['options'], profile['fixes'])
        for candidate in _renderings(source, release, tag, profile):
            if candidate == data or (tag in TRIAL and bls.fields(candidate) == bls.fields(data)):
                return 'matched'
    except ValueError:
        pass
    return 'mismatch'


def _saved(block, mid, versions, files):
    """A literal saved_entry only. Never claim this is GRUB's effective default."""
    header = b'# GRUB Environment Block\n'
    if not block.startswith(header) or b'\\' in block or b'\0' in block:
        return None
    found = set()
    saved = None
    for line in block[len(header):].split(b'\n'):
        if not line or line.startswith(b'#'):
            continue
        key, sep, value = line.partition(b'=')
        if not sep or not re.fullmatch(rb'[a-zA-Z_][a-zA-Z_0-9]*', key) or key in found:
            return None
        found.add(key)
        if key == b'saved_entry':
            saved = value
        if key in (b'next_entry', b'prev_saved_entry', b'tmp_saved_entry', b'blsdir') and value:
            return None
    for release in versions:
        for kind, prefix in {'stock': '', **catalog.PREFIX}.items():
            name = f'{prefix}{mid}-{release}'
            if name.encode() == saved and name + '.conf' in files:
                return {'release': release, 'kind': kind}
    return None


def _stamp(path):
    try:
        st = path.lstat()
    except FileNotFoundError:
        return None
    return st.st_dev, st.st_ino, st.st_ctime_ns, st.st_size


def _snapshot(boot, versions):
    folder = entries.checked(entries.checked(boot / 'loader', directory=True) / 'entries', directory=True)
    paths = [folder, fedora.MACHINE_ID, probe.LEGACY_HOOK, probe.parked(probe.LEGACY_HOOK), boot / 'grub2/grubenv']
    names = [p for p in folder.iterdir() if p.name.lower().endswith('.conf')]
    if len(names) > 512 or len({p.name.lower() for p in names}) != len(names):
        raise ValueError('菜单无法唯一核对')
    paths.extend(names)
    paths.extend(probe.parked(p) for p in names if p.name.startswith(catalog.PREFIX['0.5.0']))
    paths.extend(boot / f'{p}{k}.cpio' for k in versions for p in catalog.PREFIX.values())
    return {p: _stamp(p) for p in paths}, names


def inspect():
    fedora._require_host()
    boot = fedora.BOOT
    running = os.uname().release
    with entries.locked(boot) as fd:
        versions = catalog.ordered(kernels.installed() or {})
        if running not in versions or len(versions) > 64:
            raise ValueError('内核清单不完整')
        mid = fedora._read(fedora.MACHINE_ID).decode('ascii').strip()
        if not re.fullmatch('[0-9a-f]{32}', mid):
            raise ValueError('机器标识不可用')
        stamps, paths = _snapshot(boot, versions)
        if sum(stamps[p][3] for p in paths if stamps[p]) > 8 << 20:
            raise ValueError('菜单超出范围')
        files = {p.name: fedora._read(p) for p in paths}
        profile, = [p for p in config.profiles() if p['id'] == 'FRI-H56']
        hook = probe.hook()
        if hook in ('0.5.0', 'replaced'):
            plugin = probe.LEGACY_HOOK if hook == '0.5.0' else probe.parked(probe.LEGACY_HOOK)
            if sha256(fedora._read(plugin)).hexdigest() != probe.HOOK_050:
                raise ValueError('插件变化')
        # A reversible trial preserves the old BLS ID. Validate the active BLS
        # against HFL and its hidden backup against 0.5.0, never by filename alone.
        trial = set()
        actual = files
        if hook == 'replaced':
            files = actual.copy()
            for version in versions:
                base = f'{mid}-{version}.conf'
                old = catalog.PREFIX['0.5.0'] + base
                parked = probe.parked(boot / 'loader/entries' / old)
                if old in files and stamps.get(parked) is not None and bls.TAG + base not in files:
                    files[bls.TAG + base] = actual[old]
                    files[old] = fedora._read(parked)
                    trial.add(version)
        rows = {}
        for version in versions:
            states = rows[version] = {}
            for tag, prefix in catalog.PREFIX.items():
                path = boot / f'{prefix}{version}.cpio'
                try:
                    image = sha256(fedora._read(path)).hexdigest() if stamps[path] else None
                except (OSError, menu.MenuError):
                    states[tag] = 'unreadable'
                    continue
                state = _pair(files, mid, version, tag, image, profile)
                if state:
                    states[tag] = state
            if hook == 'replaced' and version not in trial and '0.5.0' in states and 'HFL' in states:
                # A paused hook alone does not make a second *active* entry
                # a backup. Never attribute a native/legacy collision to a trial.
                states['0.5.0'] = 'ambiguous'
        grub = boot / 'grub2/grubenv'
        saved = _saved(fedora._read(grub), mid, versions, actual) if stamps[grub] else None
        if saved and saved['kind'] == '0.5.0' and saved['release'] in trial:
            saved['kind'] = 'HFL'
        if (not os.path.samestat(os.fstat(fd), boot.stat()) or _snapshot(boot, versions)[0] != stamps
                or catalog.ordered(kernels.installed() or {}) != versions
                or fedora._read(fedora.MACHINE_ID).decode('ascii').strip() != mid):
            raise ValueError('核对期间系统状态发生变化')
        return catalog.inventory(running, hook, rows, checked=True, saved=saved)


def main():
    if len(sys.argv) != 1 or os.getuid() or os.geteuid():
        return 2
    os.umask(0o077)
    os.chdir('/')
    os.environ.clear()
    os.environ.update(PATH='/usr/sbin:/usr/bin', LC_ALL='C')
    try:
        result = inspect()
    except BlockingIOError:
        return 3
    except (ValueError, OSError):
        return 1
    print(json.dumps(result, separators=(',', ':')))
    return 0
