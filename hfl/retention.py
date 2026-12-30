"""A bounded, self-describing DNF5 drop-in for the last two confirmed boots.

Only this file belongs to HFL. No edits to dnf.conf, installonly_limit, RPMs,
plugins, or other drop-ins. Explicit rpm erasure/overrides can bypass DNF.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import os
from pathlib import Path
import re
import stat
import tempfile

from . import catalog, entries, fedora, menu, persistence
from .selection import SelectionError


POLICY = Path('/etc/dnf/libdnf5.conf.d/90-hfl-stable.conf')
VENDOR = Path('/usr/share/dnf5/libdnf.conf.d') / POLICY.name
PACKAGES = ('kernel', 'kernel-core', 'kernel-modules-core', 'kernel-modules', 'kernel-modules-extra')
HEADER = '# HFL stable v1 - managed by honor-fix-linux; do not edit'


@dataclass(frozen=True)
class Record:
    release: str
    family: str
    digest: str

    def __post_init__(self):
        catalog.number(self.release)
        if self.family not in ('hfl', 'honor-050') or not re.fullmatch('[a-f0-9]{64}', self.digest):
            raise ValueError('稳定版记录不完整')

    @property
    def packages(self):
        return tuple(f'{name}-{self.release}' for name in PACKAGES)


def render(records):
    if not 1 <= len(records) <= 2 or len({r.release for r in records}) != len(records):
        raise ValueError('只保留当前与上一套稳定版')
    specs = ','.join(name for item in records for name in item.packages)
    rows = [f'# {item.release} {item.family} {item.digest}' for item in records]
    return '\n'.join([HEADER, *rows, '[main]', 'excludepkgs=' + specs, '']).encode('ascii')


def _parse(data):
    rows = data.decode('ascii').splitlines()
    if len(rows) not in (4, 5) or any(len(row.split()) != 4 for row in rows[1:-2]):
        raise ValueError('保留规则行格式异常')
    records = tuple(Record(*row.split()[1:]) for row in rows[1:-2])
    if render(records) != data:
        raise ValueError('保留规则不属于 HFL')
    return records


def _exists(path):
    try:
        path.lstat()
        return True
    except FileNotFoundError:
        return False


def observe():
    """Unprivileged hint, never used to authorize a write. Do not expose hashes."""
    try:
        if not _exists(POLICY):
            return ()
        st = POLICY.lstat()
        if (not stat.S_ISREG(st.st_mode) or st.st_uid != 0 or stat.S_IMODE(st.st_mode) != 0o644
                or st.st_nlink != 1 or POLICY.resolve(strict=True) != POLICY):
            return None
        return tuple(item.release for item in _parse(menu.read_file(POLICY)))
    except (OSError, TypeError, ValueError):
        return None


def _refuse():
    raise SelectionError('无法确认稳定版保护规则', code='pin_policy')


def read():
    """Locked writer: reject noncanonical, mislabelled or foreign policy files."""
    try:
        if not _exists(POLICY):
            return None, ()
        entries.checked(POLICY.parent, directory=True)
        original = persistence._read(POLICY)
        if original.mode != 0o644 or original.attrs.keys() - {persistence.LABEL}:
            _refuse()
        fedora._verify_label(POLICY)
        return original, _parse(original.data)
    except (OSError, ValueError, TypeError):
        _refuse()


def guard(versions=None):
    """Never let HFL remove a retained pair or hide its manual recovery path."""
    _, records = read()
    if any(versions is None or item.release in versions for item in records):
        raise SelectionError('请先解除稳定版保护', code='pinned')


def _effective(records):
    # load_config only. No setup, plugins, repository access or DNF transaction.
    try:
        import libdnf5
        base = libdnf5.base.Base()
        base.load_config()
        config = base.get_config()
        if (not config.protect_running_kernel or set(config.disable_excludes) & {'main', '*'}
                or str(config.installroot) != '/' or config.installonly_limit in (1, 2)
                or not {pkg for r in records for pkg in r.packages}.issubset(config.excludepkgs)):
            _refuse()
    except (ImportError, RuntimeError, AttributeError, ValueError, OSError):
        _refuse()


def preflight():
    if _exists(VENDOR) or not POLICY.parent.is_dir():
        _refuse()
    entries.checked(POLICY.parent, directory=True)
    _effective(())


def _stage(data):
    # Hidden stage has no .conf suffix; DNF never reads a partially written list.
    fd, name = tempfile.mkstemp(dir=POLICY.parent, prefix='.hfl-')
    tmp = Path(name)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fchmod(stream.fileno(), 0o644)
            os.fsync(stream.fileno())
        staged = persistence._read(tmp)
        if staged.data != data or staged.attrs.keys() - {persistence.LABEL}:
            _refuse()
        return tmp, staged
    except BaseException:
        tmp.unlink()
        raise


@contextmanager
def publish(original, records, check):
    """Keep the displaced inode until the optional GRUB exchange has verified."""
    parent = entries.checked(POLICY.parent, directory=True)
    identity = parent.stat()

    def same(expected):
        if (_exists(VENDOR) or not os.path.samestat(identity, entries.checked(parent, directory=True).stat())
                or read()[0] != expected):
            _refuse()

    same(original)
    data = render(records) if records else None
    if (original.data if original else None) == data:
        if records:
            _effective(records)
        yield lambda: same(original)
        return
    tmp, staged = _stage(data or b'# retiring\n')
    cleanup = staged
    try:
        check()
        same(original)
        if persistence._read(tmp) != staged:
            _refuse()
        if not data:
            # Reserve a unique non-.conf pathname for the old file.
            tmp.unlink()
            cleanup = None
            persistence.move_exclusive(POLICY, tmp)
        elif original:
            persistence._exchange(POLICY, tmp)
        else:
            persistence.move_exclusive(tmp, POLICY)
        cleanup = None
        try:
            old = original.relocated(tmp) if original else None
            new = staged.relocated(POLICY) if data else None
            entries._sync(parent)
            same(new)
            if records:
                _effective(records)
            yield lambda: same(new)
        except BaseException:
            # Never overwrite a third party's changes on a failed commit.
            if original:
                original.relocated(tmp)
            if data:
                staged.relocated(POLICY)
            if not data:
                persistence.move_exclusive(tmp, POLICY)
            elif original:
                persistence._exchange(POLICY, tmp)
            else:
                persistence.move_exclusive(POLICY, tmp)
            cleanup = staged.relocated(tmp) if data else None
            entries._sync(parent)
            raise
        cleanup = old
    finally:
        if cleanup is not None and persistence._read(tmp) == cleanup:
            tmp.unlink()
            entries._sync(parent)
