"""Offline subset of v0.5.0 persist050.targets/menu/add/owned. No boot manager."""
from dataclasses import dataclass
import os
import re
import stat
import tomllib

from . import bls


class MenuError(ValueError):
    def __init__(self, reason, state='invalid'):
        super().__init__(reason)
        self.state = state


@dataclass(frozen=True, repr=False)
class Menu:
    stock_id: str
    entries: dict[str, bytes]
    archive: bytes | None

    @property
    def stock(self):
        return self.entries[self.stock_id + '.conf']

    @property
    def entry(self):
        return self.entries.get(bls.TAG + self.stock_id + '.conf')

    @property
    def entry_ids(self):
        return tuple(name.rpartition('.')[0] for name in self.entries)

    def compare(self, candidate):
        """Ownership requires both names and both byte strings, not a title or a known digest."""
        if self.entry is None and self.archive is None:
            return {'state': 'absent', 'owned': False, 'action': 'would_create'}
        if self.entry is not None and self.entry != candidate.entry:
            raise MenuError('同名 BLS 与原厂派生副本不一致', 'conflict')
        if self.archive is not None and self.archive != candidate.archive:
            raise MenuError('同名归档与重建结果不一致', 'conflict')
        if self.entry is None or self.archive is None:
            raise MenuError('独立 BLS 和归档仅有其一，不补写', 'partial')
        return {'state': 'identical', 'owned': True, 'action': 'unchanged'}


def read_file(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > 1 << 20:
            raise MenuError('菜单样本须为无其他硬链接且不超过 1 MiB 的普通文件')
        data = stream.read(st.st_size)
        if len(data) != st.st_size or os.fstat(fd).st_ctime_ns != st.st_ctime_ns:
            raise MenuError('菜单样本在读取时发生变化')
        return data


def _metadata(directory, previous):
    sample = tomllib.loads(read_file(directory / 'menu.toml').decode('utf-8'))
    keys = {'schema', 'simulation', 'machine_id'}
    if previous:
        keys.update(('stable_entry', 'stable_sha256'))
    if (sample.keys() != keys or type(sample['schema']) is not int
            or sample['schema'] != 1 or sample['simulation'] is not True
            or not isinstance(sample['machine_id'], str) or not re.fullmatch('[0-9a-f]{32}', sample['machine_id'])):
        raise MenuError('菜单须声明 schema=1、simulation=true 和 32 位小写十六进制模拟 machine_id')
    return sample


def check_fallbacks(files, stock, mid):
    rescue = f'{mid}-0-rescue.conf'
    if stock not in files or rescue not in files:
        raise MenuError('缺少同机同版原厂 BLS 或 Rescue，不从修补项反推')
    try:
        original, recovery = bls.fields(files[stock]), bls.fields(files[rescue])
    except ValueError as exc:
        raise MenuError('原厂或 Rescue 的 BLS 字段异常') from exc
    if any(f.get('machine-id', mid) != mid for f in (original, recovery)):
        raise MenuError('原厂或 Rescue 的 machine-id 与模拟菜单不一致')
    if (recovery['linux'] != f'/vmlinuz-0-rescue-{mid}'
            or recovery['initrd'] != f'/initramfs-0-rescue-{mid}.img'):
        raise MenuError('Rescue 的内核或 initramfs 路径异常')


def read_snapshot(directory, *, image=None):
    """Read all BLS bytes once. Previous menus have a stability record and no image input."""
    try:
        if (directory.absolute().is_relative_to('/boot') or directory.is_symlink()
                or directory.resolve().is_relative_to('/boot')):
            raise MenuError('仅接受独立模拟目录，不读取实机菜单')
        meta = _metadata(directory, previous=image is None)
        entries = {}
        archive = None
        size = 0
        for path in sorted(directory.iterdir()):
            name = path.name
            if name == 'menu.toml':
                continue
            if name == image:
                archive = read_file(path)
            elif name.lower() == image:
                raise MenuError('存在仅大小写不同的同名文件', 'conflict')
            elif name.lower().endswith('.conf'):
                raw = read_file(path)
                size += len(raw)
                if size > 8 << 20:
                    raise MenuError('模拟菜单 BLS 总大小超过 8 MiB')
                entries[name] = raw
            elif not name.endswith('.cpio') or path.is_symlink() or not path.is_file():
                raise MenuError('模拟目录仅接受 menu.toml、BLS 和归档普通文件')
        return meta, entries, archive
    except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
        raise OSError('无法读取模拟菜单，请检查目录、menu.toml、文件类型及权限') from exc


def load(directory, release):
    if not bls.KERNEL.fullmatch(release):
        raise MenuError('模拟菜单目标内核格式无效')
    image = bls.archive_name(release)
    meta, entries, archive = read_snapshot(directory, image=image)
    return from_entries(meta['machine_id'], release, entries, archive)


def from_entries(mid, release, entries, archive):
    """Common ownership rules for both the preview and the file transaction."""
    image = bls.archive_name(release)
    stock_id = f'{mid}-{release}'
    stock = stock_id + '.conf'
    entry = bls.TAG + stock
    targets = {stock, entry, f'{mid}-0-rescue.conf'}
    for name, raw in entries.items():
        if name.lower() in targets and name not in targets:
            raise MenuError('存在仅大小写不同的同名文件', 'conflict')
        # Like add/owned, scan all other entries, even unknown formats and comments.
        if name != entry and image.encode('ascii') in raw.lower():
            raise MenuError('其他 BLS 提及目标归档，不能确认独占', 'shared')
        if name != entry and not raw.strip():
            raise MenuError('存在空白 BLS，不能确认菜单完整')
    check_fallbacks(entries, stock, mid)
    return Menu(stock_id, entries, archive)
