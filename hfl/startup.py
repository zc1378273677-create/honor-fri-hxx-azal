"""Explicit, reversible saved-entry choice for the running Fedora kernel only."""
from hashlib import sha256
import os
import re

from . import audit, bls, catalog, config, entries, fedora, grub_menu, menu, persistence, probe
from .changes import BOOT_CHOICES, DefaultChoice
from .selection import SelectionError


def _check_sleep():
    success = probe.read('/sys/power/suspend_stats/success')
    failed = probe.read('/sys/power/suspend_stats/fail')
    if not re.fullmatch('[1-9][0-9]{0,9}', success or '') or failed != '0':
        raise SelectionError('本次未验证成功挂起', code='not_tested')


def _check_backup(paths, snapshot, mid, release):
    # A trial is NOT a new hfl-<id> entry. Its active ID is the previous
    # 0.5.0 ID, and the disabled BLS and plugin must still be recoverable.
    parked, backup, image = paths
    name = catalog.PREFIX['0.5.0'] + snapshot.stock_id + '.conf'
    files = snapshot.entries | {name: fedora._read(backup)}
    profile, = [p for p in config.profiles() if p['id'] == 'FRI-H56']
    if (not entries.checked(parked).stat().st_mode & 0o100
            or sha256(fedora._read(parked)).hexdigest() != probe.HOOK_050
            or audit._pair(files, mid, release, '0.5.0', sha256(fedora._read(image)).hexdigest(), profile) != 'matched'):
        raise SelectionError('旧版回退文件不符', code='legacy')


def choose(release, action, confirm):
    """No caller-selected ID, menu index, kernel path or inactive version."""
    fedora._require_host()
    if (action not in BOOT_CHOICES or not callable(confirm) or not bls.KERNEL.fullmatch(release)
            or os.uname().release != release):
        raise SelectionError('仅可选择当前内核的默认项')
    with entries.locked(fedora.BOOT) as fd:
        return _locked(fd, release, action, confirm)


def _locked(fd, release, action, confirm):
    boot = fedora.BOOT
    mid = fedora._read(fedora.MACHINE_ID).decode('ascii').strip()
    hook = probe.hook()
    if not re.fullmatch('[a-f0-9]{32}', mid) or hook not in ('replaced', 'absent'):
        raise SelectionError('本机或插件不符合条件', code='platform')
    trial = hook == 'replaced'
    stock = f'{mid}-{release}'
    old = catalog.PREFIX['0.5.0'] + stock
    native = bls.TAG + stock
    active = old if trial else native
    target = active if action == 'prefer-hfl' else stock
    path = boot / 'grub2/grubenv'
    backup = ()
    if trial:
        backup = (probe.parked(fedora.LEGACY_HOOKS[0]), probe.parked(boot / 'loader/entries' / (old + '.conf')),
                  boot / (catalog.PREFIX['0.5.0'] + release + '.cpio'))

    def inventory():
        if hook != probe.hook():
            raise SelectionError('旧插件状态变化', code='changed')
        fedora._exclusive(allow_parked=trial)
        files = entries._files(boot, release, False)
        if trial:
            for item in boot.iterdir():
                if (item.name.lower().startswith((catalog.PREFIX['0.5.0'], bls.TAG))
                        and item not in (backup[2], boot / bls.archive_name(release))):
                    raise SelectionError('存在额外修补归档', code='legacy')
        return files, entries._identities((*files, *backup))

    stamps = fedora._inputs(mid, (release,))
    original = persistence._read(path)
    files, identities = inventory()
    raw = {p.name: data for p, data in files.items() if p.parent != boot}
    if (active + '.conf' not in raw or (native if trial else old) + '.conf' in raw
            or (boot / bls.archive_name(release)) not in files):
        raise menu.MenuError('未找到唯一的同版 HFL 启动项和归档')
    normalized = raw.copy()
    normalized[native + '.conf'] = normalized.pop(active + '.conf')
    view = menu.from_entries(mid, release, normalized, files[boot / bls.archive_name(release)])
    snapshot = menu.Menu(stock, raw, view.archive)
    if trial:
        # Keep the replacement transaction reversible; it only owns a single
        # version. A second managed release needs a different recovery plan.
        prefix = catalog.PREFIX['0.5.0']
        if fedora._other_hfl(view, release) or any(n.lower().startswith(prefix) for n in normalized):
            raise SelectionError('不止一份旧版或 HFL 修补项', code='legacy')
        _check_backup(backup, snapshot, mid, release)
    saved = fedora._saved(snapshot)
    if saved not in (stock, active):
        raise SelectionError('默认项不属于当前内核', code='default')
    values = _settings(path, original, saved)
    params = persistence.Parameters(fedora.DEFAULTS, fedora.CMDLINE, mid)
    packages = fedora._manifests((release,))
    promoting = action == 'prefer-hfl' and target != saved
    candidate = fedora._prepare(view, mid, release, release, action, params, (release,), packages,
                                expected_hook=hook, require_loaded=promoting)[release]
    if not view.compare(candidate)['owned'] or params.change or candidate.system_additions:
        raise menu.MenuError('未核实当前启动项')

    def verify(block):
        fedora._require_host()
        if promoting:
            _check_sleep()
        expected = saved if block is original else target
        pinned = stamps if block is original else stamps | {path: (block.dev, block.ino, block.ctime, len(block.data))}
        if (os.uname().release != release or not os.path.samestat(os.fstat(fd), entries.checked(boot, directory=True).stat())
                or fedora._saved(snapshot) != expected or fedora._manifests((release,)) != packages
                or inventory() != (files, identities) or not params.unchanged() or persistence._read(path) != block
                or fedora._inputs(mid, (release,)) != pinned):
            raise SelectionError('复核期间启动文件变化', code='changed')

    verify(original)
    if saved == target or confirm(action, DefaultChoice(action, release, trial)) is not True:
        return False
    verify(original)
    return _change(path, original, values, target, verify)


def _settings(path, original, saved):
    cfg = fedora._defaults()
    grub_menu._layout(cfg, once=True)
    for raw_line in cfg.splitlines():
        line = ' '.join(raw_line.split())
        if (not line.startswith('#') and re.search(r'\bsaved_entry\s*=', line)
                and line not in ('set saved_entry="${prev_saved_entry}"', 'saved_entry="${chosen}"')):
            raise SelectionError('另有保存项设置', code='grub_selectors')
    _, values = grub_menu._block(original.data)
    if (values.get('saved_entry') != saved or original.attrs.keys() - {persistence.LABEL}
            or original.mode & ~0o644 or values.get('fastboot') == '1' or values.get('env_block')
            or values.get('menu_show_once') or values.get('menu_show_once_timeout')):
        raise SelectionError('存在额外引导安排', code='grub_menu')
    fedora._verify_label(path)
    return values


def _change(path, original, values, target, verify):
    data, actual = grub_menu._block(original.data, saved=target)
    if actual != values | {'saved_entry': target} or data == original.data:
        raise SelectionError('默认项以外的环境变量发生变化', code='grub_env')
    grub_menu._publish(path, original, data, verify)
    return True
