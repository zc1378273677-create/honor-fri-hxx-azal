"""Pure GRUB selection rules shared by the offline preview and locked Fedora transaction."""
from . import bls
from .matcher import string_list


# v0.5.0 persist050.saved. TuneD and early_initrd already belong to --sources.
EMPTY = ('next_entry', 'prev_saved_entry', 'tmp_saved_entry', 'blsdir', 'menu_auto_hide')
KEYS = {'schema', 'simulation', 'grub_enable_blscfg', 'grub_default_saved', 'grub_savedefault',
        'saved_entry', 'grubby_default', 'grubby_all', *EMPTY}


class SelectionError(ValueError):
    """No raw IDs, paths, or GRUB values in diagnostics."""

    def __init__(self, message, *, code='selection'):
        super().__init__(message)
        self.code = code



def verify(sample, snapshot):
    """Check the menu *before* any projected additions. Content ownership is a separate check."""
    if snapshot is None:
        raise SelectionError('核对启动选择须同时提供 --menu 和 --sources')
    if (not isinstance(sample, dict) or sample.keys() != KEYS or type(sample['schema']) is not int
            or sample['schema'] != 1 or sample['simulation'] is not True):
        raise SelectionError('启动选择须为完整的 schema=1、simulation=true 模拟样本')
    verify_config(sample)
    for key in EMPTY:
        if sample[key] != '':
            raise SelectionError(f'{key} 非空或未核实，保留已有选择')
    saved = sample['saved_entry']
    verify_ids(snapshot, saved, sample['grubby_default'], sample['grubby_all'])
    kind = target_kind(snapshot, saved)
    return {'default': kind, 'entries': len(snapshot.entry_ids), 'action': 'preserve'}


def verify_config(flags):
    if (flags['grub_enable_blscfg'] is not True or flags['grub_default_saved'] is not True
            or flags['grub_savedefault'] is not False):
        raise SelectionError('未确认启用 BLS、采用 saved 默认且不自动保存选择', code='grub_config')


def verify_ids(snapshot, saved, default, all_ids):
    ids = snapshot.entry_ids
    if len({key.lower() for key in ids}) != len(ids):
        raise SelectionError('菜单含重复或仅大小写不同的 BLS ID', code='grub_list')
    if not saved or saved not in ids:
        raise SelectionError('saved_entry 为空或不对应现有菜单项', code='grub_saved')
    # Like persist050.verify, compare lists, not sets: order is immaterial, duplicates are not.
    if default != [saved]:
        raise SelectionError('grubby DEFAULT 须唯一且与 saved_entry 相同', code='grub_default')
    if not string_list(all_ids) or sorted(all_ids) != sorted(ids):
        raise SelectionError('grubby ALL 与菜单的完整 ID 清单不一致', code='grub_list')


def target_kind(snapshot, saved):
    if saved not in (snapshot.stock_id, bls.TAG + snapshot.stock_id):
        raise SelectionError('默认项不是同机同版原厂或 HFL 项，保留原选择')
    return 'stock' if saved == snapshot.stock_id else 'hfl'
