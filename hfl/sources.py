"""Shared Fedora 45 parameter rules. Simulated inputs have a separate strict schema."""
import re

from .boot import cmdline_defaults, source_args
from .matcher import system_additions


GRUB = ('grub_cmdline_linux', 'grub_cmdline_linux_default')
ENV = ('tuned_params', 'tuned_initrd', 'early_initrd')
KEYS = {'schema', 'simulation', 'stage', 'kernel_cmdline', 'grub_newer', *GRUB, *ENV}


class SourceError(ValueError):
    """An unsafe or incomplete parameter source, never including its raw value."""


def _args(sample, name):
    line = sample[name]
    args = source_args(line) if isinstance(line, str) else None
    if (args is None or not re.fullmatch(r'[a-zA-Z0-9 ./=_:@,+-]*', line)
            or any(w == '--' or w.startswith(('initrd=', 'BOOT_IMAGE=')) for w in line.split())):
        raise SourceError(f'{name} 不是受支持的单行持久参数')
    return args


def verify(sample, stock, fixes):
    """Compare the unmodified BLS, not the result of projecting a missing iommu=pt."""
    if (not isinstance(sample, dict) or sample.keys() != KEYS
            or type(sample['schema']) is not int or sample['schema'] != 1 or sample['simulation'] is not True
            or sample['stage'] not in ('install', 'update')):
        raise SourceError('参数样本须符合 schema=1、simulation=true，完整声明来源和 install 或 update 阶段')
    if sample['grub_newer'] is not False:
        raise SourceError('GRUB 配置较新或时序不明，不能假定同步后的参数')
    for key in ENV:
        if sample[key] != '':
            raise SourceError(f'{key} 非空或未核实，不能排除额外参数或归档')

    return verify_persistent(sample, stock, fixes, require_pt=sample['stage'] == 'update')


def from_defaults(defaults, cmdline):
    """Read literal assignments, distinguishing an omitted optional key from an invalid one."""
    return {'kernel_cmdline': cmdline, **cmdline_defaults(defaults)}


def verify_persistent(sample, stock, fixes, *, require_pt):
    # 20-grub.install reads /etc/kernel/cmdline as words. Do not fall back to /proc/cmdline.
    kernel = _args(sample, 'kernel_cmdline')
    additions = system_additions(kernel, fixes)
    if additions is None:
        raise SourceError('/etc/kernel/cmdline 存在重复、冲突或已修补参数')
    base = sample['kernel_cmdline'].split()
    # fix-honor-wake.sh used grubby on one kernel without updating /etc. Only
    # permit that one exact extra word on install. Never infer who added it.
    entry_only = not require_pt and additions == ('iommu=pt',) and stock == [*base, 'iommu=pt']
    if base != stock and not entry_only:
        raise SourceError('目标原厂 BLS 与 /etc/kernel/cmdline 不一致')

    # 10_linux composes these two fields into ONE prospective line. Neither is
    # appended to the existing BLS or to the independent kernel/cmdline evidence.
    grub = [arg for key in GRUB for arg in _args(sample, key)]
    if system_additions(grub, fixes) is None:
        raise SourceError('GRUB 参数重复、冲突或已有修补')
    if grub != kernel:
        raise SourceError('GRUB 相关参数与 /etc/kernel/cmdline 不一致')
    if require_pt and additions:
        raise SourceError('原厂项未继承 iommu=pt，拒绝在修补项中补参')
    return additions


# Unlike a diagnostic, a change must be byte-reversible. No shell evaluation,
# reserialization of the rest of the file, or guessing how an expression expands.
_LINUX = re.compile(r'''(?m)^[ \t]*GRUB_CMDLINE_LINUX=(["'])([a-zA-Z0-9 ./=_:@,+-]*)\1[ \t]*$''')


def edit_persistent(defaults, cmdline, *, remove):
    """Insert/remove one literal suffix, preserving quotes, spaces and final LF."""
    line = cmdline.removesuffix('\n')
    params = from_defaults(defaults, line)
    matches = list(_LINUX.finditer(defaults))
    if (len(matches) != 1 or matches[0][2] != params['grub_cmdline_linux']
            or '\\\n' in defaults or '\r' in defaults or '\0' in defaults):
        raise SourceError('仅支持单行、带引号的 GRUB_CMDLINE_LINUX 字面赋值')
    match = matches[0]
    suffix = ' iommu=pt'

    def edit(value):
        if not remove:
            return value + suffix
        if not value.endswith(suffix):
            raise SourceError('参数位置已变化，不撤销')
        return value[:-len(suffix)]

    grub = defaults[:match.start(2)] + edit(match[2]) + defaults[match.end(2):]
    return grub, edit(line) + cmdline[len(line):]
