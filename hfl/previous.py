"""Continuity of a recorded stable BLS, not evidence that rollback will boot."""
from hashlib import sha256

from . import bls, menu


class PreviousError(menu.MenuError):
    """A missing, changed or unverified previous menu. Never include the raw ID."""


def _compare(directory, current, saved):
    meta, entries, _ = menu.read_snapshot(directory)
    mid = meta['machine_id']
    if not current.stock_id.startswith(mid + '-'):
        raise PreviousError('更新前后不是同一模拟机器')
    if len({name.lower() for name in entries}) != len(entries):
        raise PreviousError('更新前菜单有重复或仅大小写不同的 BLS ID')
    stable = meta['stable_entry']
    if not isinstance(stable, str) or stable + '.conf' not in entries:
        raise PreviousError('更新前菜单缺少明确记录的稳定项')
    raw = entries[stable + '.conf']
    if sha256(raw).hexdigest() != meta['stable_sha256']:
        raise PreviousError('更新前稳定项与记录的 SHA-256 不符')

    fields = bls.fields(raw)
    release = fields['version']
    stock_id = f'{mid}-{release}'
    stock = stock_id + '.conf'
    prefix = stable.removesuffix(stock_id)
    kinds = {'': 'stock', bls.TAG: 'hfl', 'honor-050-': 'honor_050'}
    if not bls.KERNEL.fullmatch(release) or not stable.endswith(stock_id) or prefix not in kinds:
        raise PreviousError('稳定项须为同机同版原厂、HFL 或 0.5.0 的完整 BLS ID')
    menu.check_fallbacks(entries, stock, mid)
    original = bls.stock_fields(entries[stock], release)
    extra = f'/{prefix}{release}.cpio ' if prefix else ''
    if (fields.get('machine-id', mid) != mid or fields['linux'] != original['linux']
            or fields['initrd'] != extra + original['initrd']):
        raise PreviousError('稳定项的机器、内核或归档路径与原厂项不一致')

    rescue = f'{mid}-0-rescue.conf'
    protected = {stock: '同版原厂项', rescue: 'Rescue', stable + '.conf': '上次稳定项'}
    for name, role in protected.items():
        if name not in current.entries:
            raise PreviousError(f'更新后缺少{role}', 'missing')
        if current.entries[name] != entries[name]:
            raise PreviousError(f'更新后{role}内容发生变化', 'changed')
    return {'state': 'unchanged', 'stable': kinds[prefix], 'release': release, 'checked_bls': len(protected),
            'is_default': saved == stable}


def verify(directory, current, sources, selection):
    """Use the already checked current selection; never derive the stable ID from it."""
    if (current is None or selection is None or not isinstance(sources, dict)
            or sources.get('stage') != 'update'):
        raise PreviousError('对比更新前菜单须配合 --menu、--selection 和 update 阶段的 --sources')
    try:
        return _compare(directory, current, selection['saved_entry'])
    except PreviousError:
        raise
    except ValueError as exc:
        raise PreviousError('更新前菜单、稳定项记录或原厂回退证据不完整') from exc
