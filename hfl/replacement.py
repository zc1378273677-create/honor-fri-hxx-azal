"""Reversible, same-kernel 0.5.0 → HFL trial. Only the installed writer calls switch.

The GRUB ID stays put. Both archives exist at every menu exchange. The original
archive is only compared, never used to generate the new one. No grubenv writes.
"""
from hashlib import sha256
import os
import re

from . import audit, bls, catalog, config, entries, fedora, menu, persistence, probe
from .changes import SWITCH, Scope


class Refused(ValueError):
    def __init__(self, code='legacy'):
        self.code = code
        super().__init__(code)


def _exists(path):
    try:
        path.lstat()
        return True
    except FileNotFoundError:
        return False


def switch(release, action, confirm):
    fedora._require_host()
    if (action not in SWITCH or release != os.uname().release or not callable(confirm)
            or catalog.number(release) < catalog.PLUGIN_FLOOR):
        raise Refused()
    with entries.locked(fedora.BOOT) as fd:
        return _locked(fd, release, action, confirm)


def _locked(fd, release, action, confirm):
    boot, hook = fedora.BOOT, fedora.LEGACY_HOOKS[0]
    installing = action == 'replace'
    mid = fedora._read(fedora.MACHINE_ID).decode('ascii').strip()
    if not re.fullmatch('[a-f0-9]{32}', mid):
        raise Refused()
    stock = f'{mid}-{release}'
    prefix = catalog.PREFIX['0.5.0']
    entry = boot / 'loader/entries' / (prefix + stock + '.conf')
    old_image = boot / (prefix + release + '.cpio')
    image = boot / bls.archive_name(release)
    parked, backup = probe.parked(hook), probe.parked(entry)
    plugin = hook if installing else parked
    expected_hook = '0.5.0' if installing else 'replaced'

    def inventory():
        if installing:
            from . import retention
            retention.guard()
        # Never silently suspend a second kernel's update mechanism. Do not touch
        # earlier experiments, even if their archive bytes happen to be identical.
        if (not os.path.samestat(os.fstat(fd), entries.checked(boot, directory=True).stat())
                or any(_exists(p) for p in fedora.LEGACY_HOOKS[1:])):
            raise Refused()
        entries.checked(hook.parent, directory=True)
        files = entries._files(boot, release, True)
        for path, raw in files.items():
            if path not in (entry, image) and (path.name.lower().startswith((prefix, bls.TAG))
                    or b'/hfl-' in raw.lower() or old_image.name.encode() in raw.lower() or not raw.strip()):
                raise Refused()
        if any(p.name.lower().startswith(prefix) and p != old_image for p in boot.iterdir()):
            raise Refused()
        for path in (old_image, hook, parked, backup):
            if _exists(path):
                files[path] = fedora._read(path)
        return files

    expected = inventory()
    if (plugin not in expected or (parked if installing else hook) in expected
            or sha256(expected[plugin]).hexdigest() != probe.HOOK_050
            or not plugin.stat().st_mode & 0o100 or entry not in expected or old_image not in expected
            or (backup in expected) == installing or (image in expected) == installing):
        raise Refused()
    identities = entries._identities(expected)
    files = {p.name: data for p, data in expected.items() if p.parent == entry.parent and p != backup}
    menu.check_fallbacks(files, stock + '.conf', mid)
    previous = expected[entry if installing else backup]
    profile, = [p for p in config.profiles() if p['id'] == 'FRI-H56']
    if audit._pair(files | {entry.name: previous}, mid, release, '0.5.0',
                   sha256(expected[old_image]).hexdigest(), profile) != 'matched':
        raise Refused()
    snapshot = menu.Menu(stock, files, None)
    protected = fedora._inputs(mid, (release,))
    params = persistence.Parameters(fedora.DEFAULTS, fedora.CMDLINE, mid)
    packages = fedora._manifests((release,))
    saved = fedora._saved(snapshot)
    if saved not in (stock, entry.stem):
        raise Refused('default')
    # Use the same host, firmware, kernel, image and inheritance checks as an
    # update. This accepts a complete stock or known Rev 4 boot, never a dump.
    candidate = fedora._prepare(snapshot, mid, release, release, 'update', params, (release,), packages,
                                expected_hook=expected_hook)[release]
    if (params.anchor is not None or params.change or candidate.system_additions
            or candidate.archive != expected[old_image]
            or (not installing and (expected[image] != candidate.archive or expected[entry] != candidate.entry))):
        raise Refused()

    def check(*, full=False):
        fedora._require_host()
        if (os.uname().release != release or inventory() != expected
                or entries._identities(expected) != identities or not params.unchanged()
                or fedora._inputs(mid, (release,)) != protected):
            raise Refused('changed')
        if full and (fedora._manifests((release,)) != packages or fedora._saved(snapshot) != saved):
            raise Refused('changed')

    kind = 'stock' if saved == stock else ('0.5.0' if installing else 'hfl')
    scope = Scope(action, release, release, (release,), kind, None)
    check()
    if confirm(action, scope) is not True:
        raise Refused()
    check(full=True)

    # One reversible sequence. Each inverse is recorded before label and fsync,
    # and is attempted only while the menu and all tracked inodes still match.
    done = []
    def step(op, undo=False):
        check()
        forward = installing != undo
        if op == 'hook':
            src, dst = (hook, parked) if forward else (parked, hook)
            persistence.move_exclusive(src, dst)
            expected[dst] = expected.pop(src)
            touched = (src, dst)
        elif op == 'exchange':
            persistence._exchange(entry, backup)
            expected[entry], expected[backup] = expected[backup], expected[entry]
            touched = (entry, backup)
        else:
            path, data = (image, candidate.archive) if op == 'archive' else (backup, candidate.entry)
            if forward:
                entries._publish(path, data)
                expected[path] = data
            else:
                entries._discard(path, data)
                del expected[path]
            touched = (path,)
        if not undo:
            done.append(op)
        for path in touched:
            identities.pop(path, None)
        identities.update(entries._identities(p for p in touched if p in expected))
        if op == 'exchange' or (op == 'archive' and forward):
            active = entry if op == 'exchange' else image
            if forward:
                fedora._label(active)
                identities.update(entries._identities((active,)))
            else:
                fedora._verify_label(active)
        elif op == 'hook' and not forward:
            fedora._verify_label(hook)
        entries._sync(touched[0].parent)

    stages = ('hook', 'archive', 'stage', 'exchange')
    try:
        for op in (stages if installing else reversed(stages)):
            step(op)
        check(full=True)
    except BaseException:
        for op in reversed(done):
            step(op, True)
        check(full=True)
        raise
    return True
