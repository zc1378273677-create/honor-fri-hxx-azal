"""Internal file transaction for Fedora BLS pairs. No CLI, hook or default selection.

Adapted from persist050.add/publish/discard. The caller supplies an authorized
boot root and binds its host-only builder, boot policy and file labelling.
Never interpret a BLS path or a preview JSON report as an authorization.
"""
from contextlib import contextmanager, nullcontext
import fcntl
import os
import re
import stat
import tempfile

from . import bls, menu


def checked(path, *, directory=False):
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if (not kind(info.st_mode) or path.resolve(strict=True) != path
            or info.st_uid != os.geteuid() or info.st_mode & 0o022):
        raise menu.MenuError('启动文件或目录的路径、属主或权限异常')
    return path


def _files(boot, release, batch):
    """Read all BLS files, but only the explicitly scoped HFL archives."""
    loader = checked(boot / 'loader', directory=True)
    directory = checked(loader / 'entries', directory=True)
    files = {p: menu.read_file(checked(p)) for p in directory.iterdir() if p.name.lower().endswith('.conf')}
    image = bls.archive_name(release)
    for p in boot.iterdir():
        if not (p.name.lower() == image or (batch and p.name.lower().startswith(bls.TAG))):
            continue
        version = p.name.removeprefix(bls.TAG).removesuffix('.cpio')
        if not bls.KERNEL.fullmatch(version) or p.name != bls.archive_name(version):
            raise menu.MenuError('未知 HFL 归档名或大小写冲突')
        files[p] = menu.read_file(checked(p))
    return files


def _view(files, boot, mid, release):
    entries = {path.name: data for path, data in files.items() if path.parent != boot}
    return menu.from_entries(mid, release, entries, files.get(boot / bls.archive_name(release)))


def _all_versions(files, boot, mid):
    """Like cleanup.profile_plan, validate every pair before moving any of them."""
    versions = []
    prefix = bls.TAG + mid + '-'
    for path, raw in files.items():
        if path.parent == boot:
            continue
        if not path.name.lower().startswith(bls.TAG):
            if b'/hfl-' in raw.lower():
                raise menu.MenuError('其他 BLS 引用 HFL，保留全部文件')
            continue
        version = path.name.removeprefix(prefix).removesuffix('.conf')
        if not bls.KERNEL.fullmatch(version) or path.name != prefix + version + '.conf':
            raise menu.MenuError('存在其他机器或未知的 HFL 启动项')
        versions.append(version)
    images = {p.name for p in files if p.parent == boot}
    if images != {bls.archive_name(v) for v in versions}:
        raise menu.MenuError('HFL 启动项与归档不成对，保留全部文件')
    return tuple(sorted(versions))


def _publish(path, data):
    # Same-directory link, never replace an existing file, including dangling links.
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.hfl-') as tmp:
        tmp.write(data)
        tmp.flush()
        os.fchmod(tmp.fileno(), 0o600)
        os.fsync(tmp.fileno())
        os.link(tmp.name, path)


def _discard(path, data):
    if menu.read_file(checked(path)) != data:
        raise menu.MenuError('撤销前内容已变，保留文件')
    path.unlink()


def _sync(directory):
    fd = os.open(directory, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _identities(files):
    # Equality of bytes alone misses a remove-and-replace during user interaction.
    result = {}
    for path in files:
        st = checked(path).stat()
        result[path] = (st.st_dev, st.st_ino, st.st_ctime_ns, st.st_size)
    return result


def _plan(boot, mid, before, versions, candidates, action, persistent):
    """Build the exact private writes. No caller-provided filenames, no side effects."""
    if candidates.keys() != set(versions):
        raise menu.MenuError('候选版本范围不符')
    create = action in ('install', 'update')
    images, configs = {}, {}
    for version in versions:
        view = _view(before, boot, mid, version)
        candidate = candidates[version]
        owned = view.compare(candidate)['owned']
        if candidate.system_additions and (not persistent or action != 'install' or owned):
            raise menu.MenuError('须先完成系统参数持久化，不在副本中补参')
        if owned == create:
            if len(versions) != 1:
                raise menu.MenuError('多版本撤销范围发生变化')
            return {}
        images[boot / bls.archive_name(version)] = candidate.archive
        configs[boot / 'loader/entries' / (bls.TAG + view.stock_id + '.conf')] = candidate.entry
    return images | configs if create else configs | images


@contextmanager
def locked(boot):
    """Share the non-blocking, directory-bound lock with the 0.5.0 plug-in."""
    fd = os.open(checked(boot, directory=True), os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield fd
    finally:
        os.close(fd)


def reconcile(boot, mid, release, *, action, guard, prepare, confirm, label, persist=None, finalize=None):
    """Return affected releases only; confirm=None always stops before the write phase.

    Archive bytes, paths and the commit step stay private to this lock acquisition.
    Inspection is not a ticket: a later commit must prepare a fresh plan.
    """
    if (not re.fullmatch('[0-9a-f]{32}', mid) or not bls.KERNEL.fullmatch(release)
            or action not in ('install', 'update', 'remove', 'uninstall', 'uninstall-all')):
        raise menu.MenuError('目标机器、版本或操作无效')
    batch = action == 'uninstall-all'
    with locked(boot) as fd:
        before = _files(boot, release, batch)
        identities = _identities(before)
        current = _view(before, boot, mid, release)
        versions = _all_versions(before, boot, mid) if batch else (release,)
        if guard(current, versions) is not True:
            raise menu.MenuError('启动策略未授权本次操作')

        def check(expected=before):
            if (not os.path.samestat(os.fstat(fd), checked(boot, directory=True).stat())
                    or _files(boot, release, batch) != expected
                    or guard(_view(expected, boot, mid, release), versions) is not True):
                raise menu.MenuError('操作期间菜单或启动策略变化，停止并保留现场')

        def check_pending():
            check()
            if _identities(before) != identities:
                raise menu.MenuError('复核期间菜单或归档被替换，停止')

        if not versions or (action == 'uninstall' and current.entry is None and current.archive is None):
            check_pending()
            return ()
        candidates = prepare(current, versions)
        changes = _plan(boot, mid, before, versions, candidates, action, persist is not None)
        check_pending()
        if not changes:
            return ()
        if confirm is None:
            return versions
        if confirm(versions) is not True:
            raise menu.MenuError('未获本次操作确认')
        check_pending()
        create = action in ('install', 'update')
        with (persist(check, check_pending) if persist else nullcontext(())) as applied:
            if (candidates[release].system_additions if create else ()) != applied:
                raise menu.MenuError('持久参数与独立启动项不一致，停止')
            _change_files(before, changes, create, check, label, finalize)
        return versions


def _change_files(before, changes, present, check, label, finalize):
    # Retire every BLS before its archive; on rollback restore all archives first.
    completed = []
    expected = before.copy()
    try:
        for path, data in changes.items():
            check(expected)
            if present:
                _publish(path, data)
                expected[path] = data
            else:
                _discard(path, data)
                del expected[path]
            completed.append(path)
            if present:
                label(path)
            _sync(path.parent)
        check(expected)
        if finalize is not None:
            # Publish a one-boot menu request only after the new pair is valid.
            # Keep both file and parameter rollback active through the last check.
            finalize(lambda: check(expected))
    except BaseException:
        for path in reversed(completed):
            check(expected)
            if present:
                _discard(path, changes[path])
                del expected[path]
            else:
                _publish(path, changes[path])
                expected[path] = changes[path]
                label(path)
            _sync(path.parent)
        if completed:
            check(before)
        raise
