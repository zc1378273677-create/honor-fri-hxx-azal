"""One Fedora system parameter, scoped to the locked HFL entry transaction.

Never edit stock/Rescue BLS files or GRUB's environment. The two existing
configuration files must agree. Each carries the same ownership receipt, not a
copy of a command line or an instruction for what to remove.
"""
from contextlib import contextmanager
import ctypes
from dataclasses import dataclass, replace
from hashlib import sha256
import os
from pathlib import Path
import re
import stat
import tempfile

from . import entries, menu, sources
from .sources import SourceError


MARK = 'user.hfl.iommu_pt'
LABEL = 'security.selinux'
PT = ('iommu=pt',)


@dataclass(frozen=True, repr=False)
class _File:
    data: bytes
    dev: int
    ino: int
    uid: int
    gid: int
    mode: int
    mtime: int
    ctime: int
    attrs: dict

    def relocated(self, path):
        # renameat2 updates ctime but must not change the file or its contents.
        actual = _read(path)
        if replace(self, ctime=actual.ctime) != actual:
            raise SourceError('交换期间参数文件发生变化，保留现场')
        return actual


def _read(path):
    st = entries.checked(path).stat()
    data = menu.read_file(path)
    attrs = {k: os.getxattr(path, k, follow_symlinks=False) for k in os.listxattr(path, follow_symlinks=False)}
    end = path.lstat()
    if not data or (st.st_dev, st.st_ino, st.st_ctime_ns) != (end.st_dev, end.st_ino, end.st_ctime_ns):
        raise SourceError('持久参数文件为空或读取期间已变化')
    return _File(data, st.st_dev, st.st_ino, st.st_uid, st.st_gid, stat.S_IMODE(st.st_mode),
                 st.st_mtime_ns, st.st_ctime_ns, attrs)


def _anchor(stock_id, stock):
    return sha256(stock_id.encode('ascii') + b'\0' + stock).hexdigest().encode('ascii')


def _receipt(mid, anchor, files):
    # Bind both new inodes, their exact contents and the initial fallback. Never
    # infer ownership from the mere presence of the option, a title or a path.
    digest = sha256(mid.encode('ascii') + anchor)
    for f in files:
        digest.update(f'{f.ino}:{f.uid}:{f.gid}:{f.mode}:{f.mtime}:'.encode('ascii'))
        digest.update(sha256(f.data).digest())
    return b'1:' + anchor + b':' + digest.hexdigest().encode('ascii')


def _rename(path, temp, flags):
    # No destructive fallback for unsupported Linux renameat2 operations.
    rename = ctypes.CDLL(None, use_errno=True).renameat2
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    if rename(-100, os.fsencode(path), -100, os.fsencode(temp), flags):
        raise SourceError('无法安全移动或交换文件，不降级为覆盖写入')


def _exchange(path, temp):
    _rename(path, temp, 2)  # RENAME_EXCHANGE: preserve both inodes


def move_exclusive(source, target):
    _rename(source, target, 1)  # RENAME_NOREPLACE: never overwrite a backup


def _stage(path, original, data):
    entries.checked(path.parent, directory=True)
    if original.attrs.keys() - {MARK, LABEL} or original.mode & ~0o644:
        raise SourceError('持久参数文件含特殊权限或未支持的扩展属性，不替换')
    fd, name = tempfile.mkstemp(prefix='.hfl-', dir=path.parent)
    tmp = Path(name)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            if os.fstat(fd).st_gid != original.gid:
                os.fchown(fd, -1, original.gid)
            os.fchmod(fd, original.mode)
            if LABEL in original.attrs and original.attrs[LABEL] != os.getxattr(fd, LABEL):
                os.setxattr(fd, LABEL, original.attrs[LABEL])
        staged = _read(tmp)
        attrs = {k: v for k, v in original.attrs.items() if k != MARK}
        if (staged.data != data or staged.uid != original.uid or staged.gid != original.gid
                or staged.mode != original.mode or staged.attrs != attrs):
            raise SourceError('暂存参数文件的内容、权限或标签不符')
        return tmp, staged
    except BaseException:
        tmp.unlink()
        raise


class Parameters:
    """Read once under the boot lock. The adapter supplies only fixed paths."""

    def __init__(self, defaults, cmdline, mid):
        self.paths = (defaults, cmdline)
        self.mid = mid
        self.files = {p: _read(p) for p in self.paths}
        grub, kernel = self.files.values()
        if grub.mtime > kernel.mtime:
            raise SourceError('GRUB 配置较新，不能假定持久参数已同步')
        self.defaults = grub.data.decode('utf-8')
        self.cmdline = kernel.data.decode('utf-8')
        self.values = sources.from_defaults(self.defaults, self.cmdline.removesuffix('\n'))
        self.anchor = None
        self.change = None
        mark = grub.attrs.get(MARK)
        if mark is not None or MARK in kernel.attrs:
            match = re.fullmatch(rb'1:([0-9a-f]{64}):[0-9a-f]{64}', mark or b'')
            if (not match or kernel.attrs.get(MARK) != mark
                    or _receipt(mid, match[1], self.files.values()) != mark):
                raise SourceError('HFL 参数归属不完整或配置已变化，不覆盖用户设置')
            self.anchor = match[1]

    def unchanged(self):
        return all(_read(p) == f for p, f in self.files.items())

    def verify(self, stock_id, raw, words, fixes, *, action, target):
        """Only the recorded pre-install fallback may still lack the persisted word."""
        fingerprint = _anchor(stock_id, raw)
        original = self.anchor == fingerprint
        if original and PT[0] not in words and not (target and action == 'update'):
            words = [*words, *PT]
        fresh = action == 'install' and target and self.anchor is None
        additions = sources.verify_persistent(self.values, words, fixes, require_pt=not fresh)
        if not target:
            return
        if additions == PT:
            self.change = 'add-iommu-pt'
        elif action == 'uninstall' and self.anchor is not None:
            self.change = 'revert-iommu-pt'
        else:
            return

        remove = self.change == 'revert-iommu-pt'
        grub, kernel = sources.edit_persistent(self.defaults, self.cmdline, remove=remove)
        projected = sources.from_defaults(grub, kernel.removesuffix('\n'))
        base = [w for w in words if w != PT[0]]
        expected = base if remove else [*base, *PT]
        missing = sources.verify_persistent(projected, expected, fixes, require_pt=not remove)
        if missing != (PT if remove else ()):
            raise SourceError('持久参数变更无法逐词核对')
        self.output = (grub.encode(), kernel.encode())
        self.fingerprint = fingerprint

    @contextmanager
    def transaction(self, check, confirm, verify_label):
        """Wrap publication/removal of the pair. Refuse to undo external changes."""
        if self.change is None:
            yield ()
            return
        if confirm(self.change) is not True:
            raise SourceError('未单独确认系统级 iommu=pt 变更')
        check()
        adding = self.change == 'add-iommu-pt'
        temps, staged, done = {}, {}, []
        try:
            # Prepare defaults first. 20-grub.install must never find them newer
            # than the new kernel/cmdline. Publish cmdline first for the same reason.
            for path, data in zip(self.paths, self.output):
                verify_label(path)
                temps[path], staged[path] = _stage(path, self.files[path], data)
            grub, kernel = staged.values()
            if grub.mtime > kernel.mtime or self.files[self.paths[0]].mtime > kernel.mtime:
                raise SourceError('无法保证持久参数同步时序')
            mark = _receipt(self.mid, self.fingerprint, (grub, kernel)) if adding else None
            for path, temp in temps.items():
                expected = staged[path]
                fd = os.open(temp, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                try:
                    st = os.fstat(fd)
                    if (st.st_dev, st.st_ino, st.st_ctime_ns) != (expected.dev, expected.ino, expected.ctime):
                        raise SourceError('写入归属标记前暂存文件发生变化')
                    if adding:
                        os.setxattr(fd, MARK, mark, os.XATTR_CREATE)
                        expected = replace(expected, attrs=expected.attrs | {MARK: mark})
                    staged[path] = expected.relocated(temp)
                    os.fsync(fd)
                finally:
                    os.close(fd)

            def swap(path):
                check()
                temp = temps[path]
                if _read(temp) != staged[path]:
                    raise SourceError('暂存参数文件发生变化，停止')
                _exchange(path, temp)
                self.files[path], staged[path] = staged[path].relocated(path), self.files[path].relocated(temp)

            try:
                for path in reversed(self.paths):
                    swap(path)
                    done.append(path)
                    verify_label(path)
                    entries._sync(path.parent)
                check()
                yield PT if adding else ()
            except BaseException:
                while done:
                    path = done[-1]
                    swap(path)
                    done.pop()
                    entries._sync(path.parent)
                raise
            done.clear()
        finally:
            # A stopped rollback must leave the displaced inode available. Never
            # unlink an unexpected file substituted for a staged copy.
            for path, tmp in temps.items():
                if path not in done and _read(tmp) == staged[path]:
                    tmp.unlink()
                    entries._sync(path.parent)
