"""GRUB environment transactions, auto-hide preference and one-boot display for first installs.

Only grub2-editenv on an anonymous copy can produce the new block. Publish it
atomically on the separate boot partition only if every other field matches.
"""
from dataclasses import dataclass
import fcntl
import os
from pathlib import Path
import re

from . import boot, entries, fedora, persistence, probe
from .changes import GRUB_MENU, MenuChoice
from .selection import SelectionError


_KEY = 'menu_auto_hide'
_HEADER = b'# GRUB Environment Block\n'
_ONCE = [
    'if [ x$feature_timeout_style = xy ] ; then',
    'if [ "${menu_show_once}" ]; then',
    'unset menu_show_once',
    'if [ "${env_block}" ]; then',
    'save_env -f "${env_block}" menu_show_once',
    'else',
    'save_env menu_show_once',
    'fi',
    'set timeout_style=menu',
    'set timeout=60',
]


def _unsupported():
    raise SelectionError('无法核验 Fedora GRUB 菜单规则', code='menu_layout')


def _layout(cfg, *, once=False):
    # Fedora 00_header → 10_reset_boot_success → 12_menu_auto_hide. Check
    # actual generated commands, not comments or just /etc/default/grub.
    lines = [' '.join(line.split()) for line in cfg.splitlines() if line.strip() and not line.lstrip().startswith('#')]
    guard = 'elif [ "${menu_auto_hide}" -a "${menu_hide_ok}" = "1" ]; then'
    undo = 'if [ "${orig_timeout_style}" -a "${menu_auto_hide}" != "2" ]; then'
    if [line for line in lines if _KEY in line] not in ([guard], [guard, undo]):
        _unsupported()
    start = lines.index(guard)
    before, after = lines[:start], lines[start:]
    if once and (before[-len(_ONCE):] != _ONCE or
                 [s for s in lines if re.search(r'\bmenu_show_once\b', s)] !=
                 [s for s in _ONCE if 'menu_show_once' in s]):
        _unsupported()
    expected = ['set orig_timeout_style=${timeout_style}', 'set orig_timeout=${timeout}',
                'if [ "${fastboot}" = "1" ]; then', 'set timeout_style=menu', 'set timeout=0',
                'else', 'set timeout_style=hidden', 'set timeout=1', 'fi', 'fi', 'fi']
    if (after[1:1+len(expected)] != expected or 'set menu_hide_ok=1' not in before
            or 'set menu_hide_ok=0' not in before or 'load_env' not in before):
        _unsupported()
    base = before[:before.index('set menu_hide_ok=1')]
    timers = {line for line in base if line.startswith('set timeout=')}
    if (len(timers) != 1 or not re.fullmatch(r'set timeout=[1-9][0-9]{0,3}', next(iter(timers)))
            or [line for line in base if line.startswith('set timeout_style=')] != ['set timeout_style=menu']):
        _unsupported()
    if once:
        # 14_menu_show_once may override the timeout, but its controlling
        # variable must be absent. Reject additional timer rewrites.
        suffix = after[1+len(expected):]
        timeout = ['if [ x$feature_timeout_style = xy ]; then', 'if [ "${menu_show_once_timeout}" ]; then',
                   'set timeout_style=menu', 'set timeout="${menu_show_once_timeout}"', 'unset menu_show_once_timeout']
        if timeout[1] in suffix:
            pos = suffix.index(timeout[1]) - 1
            if pos < 0 or suffix[pos:pos+len(timeout)] != timeout:
                _unsupported()
            suffix = suffix[:pos] + suffix[pos+len(timeout):]
        if any(re.search(r'\b(?:timeout|timeout_style|menu_show_once_timeout)\s*=', line) for line in suffix):
            _unsupported()
    # 30_os-prober resets menu_auto_hide=1 when another OS is found.
    multiple = undo in after
    if multiple:
        pos = after.index(undo)
        if after[pos+1:pos+4] != ['set timeout_style=${orig_timeout_style}', 'set timeout=${orig_timeout}', 'fi']:
            _unsupported()
    return int(timers.pop().partition('=')[2]), multiple


def _block(raw, *, edit=None, once=False, saved=None):
    if (sum((edit is not None, once, saved is not None)) > 1 or
            (saved is not None and not re.fullmatch(r'(?:hfl-|honor-050-)?[a-f0-9]{32}-[0-9][A-Za-z0-9._-]+', saved))):
        _unsupported()
    if len(raw) != 1024 or not raw.startswith(_HEADER) or b'\0' in raw:
        raise SelectionError('不是标准 GRUB 环境块', code='grub_env')
    with os.fdopen(os.memfd_create('hfl-menu', os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING), 'w+b') as stream:
        stream.write(raw)
        stream.flush()
        fd = stream.fileno()
        source = f'/proc/self/fd/{fd}'
        if saved is not None:
            fedora._run('/usr/bin/grub2-editenv', source, 'set', 'saved_entry=' + saved, pass_fds=(fd,))
        elif once:
            fedora._run('/usr/bin/grub2-editenv', source, 'set', 'menu_show_once=1', pass_fds=(fd,))
        elif edit is not None:
            if edit not in ('', '1', '2'):
                _unsupported()
            # No '-' or real system filename: even an implicit create is isolated.
            args = ('unset', _KEY) if edit == '' else ('set', _KEY + '=' + edit)
            fedora._run('/usr/bin/grub2-editenv', source, *args, pass_fds=(fd,))
        fcntl.fcntl(fd, fcntl.F_ADD_SEALS, fcntl.F_SEAL_WRITE | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_GROW)
        data = os.pread(fd, len(raw) + 1, 0)
        if len(data) != len(raw) or not data.startswith(_HEADER) or b'\0' in data:
            raise SelectionError('环境块大小或格式异常', code='grub_env')
        return data, fedora._environment(source, fd)


def _publish(path, original, data, verify, *, on_restore=None):
    tmp, staged = persistence._stage(path, original, data)
    cleanup = staged
    try:
        with tmp.open('rb') as stream:
            os.fsync(stream.fileno())
        verify(original)
        if persistence._read(tmp) != staged:
            raise SelectionError('暂存文件变化', code='changed')
        persistence._exchange(path, tmp)
        cleanup = None  # retain displaced inode if either side becomes ambiguous
        try:
            new = staged.relocated(path)
            old = original.relocated(tmp)
            entries._sync(path.parent)
            fedora._verify_label(path)
            verify(new)
        except BaseException:
            staged.relocated(path)
            original.relocated(tmp)
            persistence._exchange(path, tmp)
            restored = original.relocated(path)
            if on_restore:
                on_restore(restored)
            cleanup = staged.relocated(tmp)
            entries._sync(path.parent)
            raise
        cleanup = old
    finally:
        if cleanup is not None and persistence._read(tmp) == cleanup:
            tmp.unlink()
            entries._sync(path.parent)


@dataclass(frozen=True, repr=False)
class FirstMenu:
    """Bound to the locked original. No GUI-supplied path, key, timeout or selection."""
    path: Path
    original: persistence._File
    values: dict

    @classmethod
    def inspect(cls, snapshot, cfg, raw, values):
        if (values.get(_KEY) != '1' or values.get('saved_entry') != snapshot.stock_id
                or values.get('fastboot') == '1' or values.get('env_block') or values.get('menu_show_once_timeout')
                or (values.get('menu_show_once') and not (values['menu_show_once'] == '1'
                                                          and snapshot.entry and snapshot.archive))):
            raise SelectionError('非标准自动隐藏或有待处理的菜单安排', code='grub_menu')
        _, multiple = _layout(cfg, once=True)
        if multiple:
            raise SelectionError('多系统菜单请单独核对', code='grub_menu')
        path = fedora.BOOT / 'grub2/grubenv'
        original = persistence._read(path)
        if (original.data != raw or original.attrs.keys() - {persistence.LABEL}
                or original.mode & ~0o644 or len(raw) != 1024 or not raw.startswith(_HEADER) or b'\0' in raw):
            _unsupported()
        fedora._verify_label(path)
        return cls(path, original, values)

    def publish(self, check, pin):
        # Only a fresh pair may reach this point. Existing one-shots belong to
        # the user; even a request for the same value must not be re-issued.
        if self.values.get('menu_show_once'):
            raise SelectionError('已有单次显示安排', code='grub_menu')
        data, actual = _block(self.original.data, once=True)
        if data == self.original.data or actual != self.values | {'menu_show_once': '1'}:
            raise SelectionError('单次显示以外的环境变量发生变化', code='grub_env')

        def verify(expected):
            if persistence._read(self.path) != expected:
                raise SelectionError('GRUB 环境变化', code='changed')
            if expected is not self.original:
                pin(expected)
            check()

        _publish(self.path, self.original, data, verify, on_restore=pin)


def toggle(release, confirm):
    """One fresh, authenticated read → optional inverse. Never set a GRUB entry."""
    fedora._require_host()
    if (release != os.uname().release or not callable(confirm)
            or boot.loader(Path('/sys/firmware/efi/efivars')) != 'GRUB'):
        _unsupported()
    root = fedora.BOOT
    with entries.locked(root) as fd:
        folder = entries.checked(root / 'grub2', directory=True)
        path = folder / 'grubenv'
        inputs = entries._identities((folder / 'grub.cfg', fedora.DEFAULTS))
        seconds, multiple = _layout(fedora._defaults())
        original = persistence._read(path)
        if original.attrs.keys() - {persistence.LABEL}:
            _unsupported()
        _, env = _block(original.data)
        if env.get('env_block') or env.get('blsdir') or env.get(_KEY, '') not in ('', '0', '1', '2'):
            _unsupported()
        setting = env.get(_KEY)
        shown = not setting or (multiple and setting != '2')
        # The GRUB script treats even "0" as true. Showing the menu must unset it.
        desired = ('2' if multiple else '1') if shown else ''
        hook = probe.hook()
        if shown:
            from . import retention
            retention.guard()
            if env.get('fastboot') == '1' or env.get('boot_counter'):
                raise SelectionError('无法保证 Esc 回退入口', code='menu_recovery')
            if hook not in ('absent', 'replaced'):
                raise SelectionError('旧插件要求启动菜单可见', code='menu_hook')
        once = bool(env.get('menu_show_once') or env.get('menu_show_once_timeout'))
        scope = MenuChoice(release, shown, seconds, multiple, once)

        def verify(expected):
            fedora._require_host()
            if shown:
                retention.guard()
            if (not os.path.samestat(os.fstat(fd), entries.checked(root, directory=True).stat())
                    or os.uname().release != release or entries._identities(inputs) != inputs
                    or persistence._read(path) != expected or probe.hook() != hook):
                raise SelectionError('启动配置已变化', code='changed')

        fedora._verify_label(path)
        verify(original)
        if confirm(GRUB_MENU, scope) is not True:
            return False
        verify(original)
        data, actual = _block(original.data, edit=desired)
        expected = env.copy()
        if desired:
            expected[_KEY] = desired
        else:
            expected.pop(_KEY)
        if actual != expected or data == original.data:
            raise SelectionError('菜单设置以外的环境变量发生变化', code='grub_env')
        _publish(path, original, data, verify)
        return True
