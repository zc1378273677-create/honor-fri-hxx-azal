"""Confirmed Fedora kernel + repair pairs. Never choose a fallback by version order."""
from hashlib import file_digest, sha256
import os
from pathlib import Path
import re
import stat

from . import audit, bls, catalog, config, entries, fedora, menu, persistence, probe, retention, startup
from .changes import STABILITY, StableChoice
from .selection import SelectionError


def _fail(code):
    raise SelectionError('无法核实稳定版', code=code)


def _headers(release):
    specs = [f'{name}-{release}' for name in retention.PACKAGES]
    rows = fedora._run('/usr/bin/rpm', '-q', '--qf',
                       r'%{NAME}-%{VERSION}-%{RELEASE}.%{ARCH}\t%{EPOCHNUM}\t%{SHA256HEADER}\n', *specs)
    if len(rows) != len(specs) or any(not re.fullmatch(re.escape(name) + r'\t0\t[a-f0-9]{64}', row)
                                     for name, row in zip(specs, rows)):
        _fail('pin_modules')
    return '\n'.join(rows).encode('ascii')


def _digest(path):
    with entries.checked(path).open('rb') as stream:
        return file_digest(stream, 'sha256').digest()


def _module_stamps(paths):
    stamps = {}
    for path in paths:
        st = path.lstat()
        if not stat.S_ISREG(st.st_mode) or not st.st_size:
            _fail('pin_modules')
        stamps[path] = (st.st_dev, st.st_ino, st.st_ctime_ns, st.st_size)
    return stamps


def _modules(release):
    """Verify the module payloads, not just the existence of /usr/lib/modules."""
    names = retention.PACKAGES[2:]
    rows = fedora._run('/usr/bin/rpm', '-q', '--qf', r'[%{=NAME}\t%{FILENAMES}\t%{FILEDIGESTS}\n]',
                       *(f'{name}-{release}' for name in names))
    digests, seen = {}, set()
    for row in rows:
        name, path, digest = row.split('\t')
        if not re.search(r'\.ko(?:\.(?:xz|zst|gz))?$', path):
            continue
        relative = Path(path.removeprefix('/usr')).relative_to(f'/lib/modules/{release}/kernel')
        module = fedora.MODULES / release / 'kernel' / relative
        if ('..' in relative.parts or name not in names or module in digests
                or not re.fullmatch('[0-9a-f]{64}', digest)):
            _fail('pin_modules')
        seen.add(name)
        digests[module] = digest
    stamps = _module_stamps(digests)
    if seen != set(names) or any(_digest(path).hex() != digest for path, digest in digests.items()):
        _fail('pin_modules')
    return stamps


def _record(mid, target, hook, files, candidate, headers):
    """Both forms of the trial's ID must certify the *same* payload and options.

    Pin the exact native entry, or the exact 0.5.0 entry AND its HFL rendering.
    A subsequent explicit restore can then use that exact same-version backup.
    """
    boot = fedora.BOOT
    stock = f'{mid}-{target}'
    raw = {p.name: value for p, value in files.items() if p.parent == boot / 'loader/entries' and p.suffix == '.conf'}
    prefix = catalog.PREFIX['0.5.0']
    old, native = prefix + stock + '.conf', bls.TAG + stock + '.conf'
    legacy = b''
    if hook != 'absent':
        if native in raw or old not in raw:
            _fail('pin_changed')
        family = 'honor-050'
        image = files[boot / (prefix + target + '.cpio')]
        legacy = files[probe.parked(boot / 'loader/entries' / old)] if hook == 'replaced' else raw[old]
        profile, = [p for p in config.profiles() if p['id'] == 'FRI-H56']
        if (image != candidate.archive or audit._pair(raw | {old: legacy}, mid, target, '0.5.0',
                                                     sha256(image).hexdigest(), profile) != 'matched'):
            _fail('pin_changed')
        if hook == 'replaced':
            raw[native] = raw.pop(old)
    else:
        family = 'hfl'
        if old in raw:
            _fail('pin_changed')
    if hook != '0.5.0':
        view = menu.from_entries(mid, target, raw, files[boot / bls.archive_name(target)])
        if not view.compare(candidate)['owned']:
            _fail('pin_changed')
    fingerprint = sha256()
    for data in (headers, raw[stock + '.conf'], raw[mid + '-0-rescue.conf'], legacy, candidate.entry, candidate.archive):
        fingerprint.update(sha256(data).digest())
    for name in (f'vmlinuz-{target}', f'initramfs-{target}.img', f'vmlinuz-0-rescue-{mid}',
                 f'initramfs-0-rescue-{mid}.img'):
        fingerprint.update(_digest(boot / name))
    return retention.Record(target, family, fingerprint.hexdigest())


def _inventory(hook, target, stock, factory):
    boot = fedora.BOOT
    if probe.hook() != hook:
        _fail('changed')
    # A broken archive on the *new* kernel is not an input to recovery of the old one.
    paths = entries.checked(entries.checked(boot / 'loader', directory=True) / 'entries', directory=True)
    files = {p: fedora._read(p) for p in paths.iterdir() if p.name.lower().endswith('.conf')}
    if not all(p.name.endswith('.conf') and raw.strip() for p, raw in files.items()):
        _fail('pin_changed')
    if hook == 'absent':
        fedora._exclusive()
    else:
        active = fedora.LEGACY_HOOKS[0]
        if hook == 'replaced':
            fedora._exclusive(allow_parked=True)
            active = probe.parked(active)
        else:
            for p in (*fedora.LEGACY_HOOKS[1:], probe.parked(active)):
                if retention._exists(p):
                    _fail('legacy')
        files[active] = fedora._read(active)
        if not active.stat().st_mode & 0o100 or sha256(files[active]).hexdigest() != probe.HOOK_050:
            _fail('legacy')
    if not factory:
        prefix = catalog.PREFIX['0.5.0']
        expected = {prefix + target + '.cpio', bls.archive_name(target)}
        if any(p.name.lower() in expected and p.name not in expected for p in boot.iterdir()):
            _fail('pin_changed')
        if hook != 'absent':
            old = boot / (prefix + target + '.cpio')
            files[old] = fedora._read(old)
        if hook == 'replaced':
            parked = probe.parked(paths / (prefix + stock + '.conf'))
            files[parked] = fedora._read(parked)
        if hook != '0.5.0':
            image = boot / bls.archive_name(target)
            files[image] = fedora._read(image)
    return files, entries._identities(files)


def apply(running, target, action, confirm):
    fedora._require_host()
    catalog.number(running)
    catalog.number(target)
    if (action not in STABILITY or not callable(confirm) or running != os.uname().release
            or (action in ('mark-stable', 'boot-stock') and running != target)):
        _fail('selection')
    boot = fedora.BOOT
    with entries.locked(boot) as fd:
        def locked():
            fedora._require_host()
            if (not os.path.samestat(os.fstat(fd), entries.checked(boot, directory=True).stat())
                    or os.uname().release != running):
                _fail('changed')

        original, records = retention.read()
        previous = next((item for item in records if item.release == target), None)
        if action in ('unpin-stable', 'rollback-stable') and not previous:
            _fail('pin_missing')
        if action == 'unpin-stable':
            if confirm(action, StableChoice(action, running, target, '', False)) is not True:
                return False
            remaining = tuple(item for item in records if item != previous)
            with retention.publish(original, remaining, locked) as same:
                locked()
                same()
            return True
        return _choose(running, target, action, confirm, original, records, previous, locked)


def _choose(running, target, action, confirm, original, records, previous, locked):
    mark, factory = action == 'mark-stable', action == 'boot-stock'
    mid = fedora._read(fedora.MACHINE_ID).decode('ascii').strip()
    hook = probe.hook()
    if not re.fullmatch('[a-f0-9]{32}', mid) or hook not in ('absent', '0.5.0', 'replaced'):
        _fail('platform')
    stock = f'{mid}-{target}'
    kind = {'absent': 'HFL', 'replaced': 'HFL 0.6.0', '0.5.0': 'HONOR 0.5.0'}[hook]
    desired = stock if factory else (bls.TAG if hook == 'absent' else catalog.PREFIX['0.5.0']) + stock
    versions = {running, target}
    path = fedora.BOOT / 'grub2/grubenv'
    stamps = fedora._inputs(mid, versions)
    block = persistence._read(path)
    files, identities = _inventory(hook, target, stock, factory)
    raw = {p.name: value for p, value in files.items() if p.parent == fedora.BOOT / 'loader/entries'
           and p.suffix == '.conf'}
    snapshot = menu.Menu(stock, raw, None)
    saved = fedora._saved(snapshot)
    source = re.fullmatch(r'(?:hfl-|honor-050-)?' + mid + '-(.+)', saved)
    if not source or not bls.KERNEL.fullmatch(source[1]) or desired + '.conf' not in raw:
        _fail('default')
    # Never displace Rescue, foreign machines or a custom menu. The default may
    # be the newer kernel even when the user has manually booted the older one.
    menu.check_fallbacks(raw, f'{mid}-{source[1]}.conf', mid)
    versions.add(source[1])
    values = startup._settings(path, block, saved)
    params = persistence.Parameters(fedora.DEFAULTS, fedora.CMDLINE, mid)
    packages = fedora._manifests(versions)
    candidate = fedora._prepare(snapshot, mid, running, target, 'prefer-stock' if factory else 'prefer-hfl',
                                params, (target,), packages, expected_hook=hook, require_loaded=mark)[target]
    if params.change or candidate.system_additions:
        raise persistence.SourceError('不能在切换时更改参数')
    updated, kept, retired = records, '', ''
    if not factory:
        if mark:
            startup._check_sleep()
            retention.preflight()
        try:
            headers = _headers(target)
            modules = _modules(target)
        except (OSError, ValueError):
            _fail('pin_modules')
        record = _record(mid, target, hook, files, candidate, headers)
        if previous and record != previous:
            _fail('pin_changed')
        if mark:
            others = tuple(item for item in records if item.release != target)
            updated = (record, *others[:1])
            kept = others[0].release if others else ''
            retired = others[1].release if len(others) > 1 else ''

    def verify(expected):
        locked()
        if mark:
            startup._check_sleep()
        if not factory and (_headers(target) != headers or _module_stamps(modules) != modules):
            _fail('changed')
        pinned = stamps if expected is block else stamps | {path: (expected.dev, expected.ino, expected.ctime,
                                                                   len(expected.data))}
        if (fedora._saved(snapshot) != (saved if expected is block else desired)
                or fedora._manifests(versions) != packages or not params.unchanged()
                or fedora._inputs(mid, {running, target}) != pinned or persistence._read(path) != expected
                or _inventory(hook, target, stock, factory) != (files, identities)):
            _fail('changed')

    def unchanged():
        if retention.read()[0] != original:
            _fail('changed')

    verify(block)
    unchanged()
    if updated == records and saved == desired:
        if mark:
            retention._effective(records)
        return False
    choice = StableChoice(action, running, target, '原厂' if factory else kind, saved != desired, kept, retired)
    if confirm(action, choice) is not True:
        return False

    def commit(same):
        def recheck(expected):
            verify(expected)
            same()
        recheck(block)
        if saved != desired:
            startup._change(path, block, values, desired, recheck)
        return True

    if not mark:
        return commit(unchanged)
    with retention.publish(original, updated, lambda: verify(block)) as same:
        return commit(same)
