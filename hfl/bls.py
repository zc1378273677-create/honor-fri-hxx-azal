"""In-memory Fedora BLS copy. Adapted from v0.5.0 persist050.fields/render."""
import re

from . import __version__
from .boot import GPIO_ARG, relevant_args
from .kernels import FEDORA_RELEASE as KERNEL
from .matcher import system_additions
from .sources import verify as verify_sources


TAG = 'hfl-'
TITLE = f' [HFL {__version__}]'
REQUIRED = {'title', 'version', 'linux', 'initrd', 'options'}
ALLOWED = REQUIRED | {'grub_users', 'grub_arg', 'grub_class', 'sort-key', 'machine-id'}
BASE_OPTIONS = re.compile(r'root=UUID=[a-fA-F0-9-]{36} ro rootflags=subvol=root rhgb quiet')


def archive_name(release):
    return f'{TAG}{release}.cpio'


def fields(raw):
    if not all(b in (9, 10) or 32 <= b < 127 for b in raw):
        raise ValueError('非标准 BLS 编码')
    out = {}
    for line in raw.decode('ascii').splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        pair = line.split(None, 1)
        if len(pair) != 2 or pair[0] not in ALLOWED or pair[0] in out:
            raise ValueError('未知、重复或空 BLS 字段')
        out[pair[0]] = pair[1].strip()
    if not REQUIRED <= out.keys():
        raise ValueError('缺少必要 BLS 字段')
    return out


def stock_words(options):
    words = options.split()
    # grubby appends a per-kernel option *after* a pre-existing TuneD placeholder.
    if words[-2:] == ['$tuned_params', 'iommu=pt']:
        return words[:-2] + words[-1:], ['$tuned_params']
    tuned = [words.pop()] if words[-1:] == ['$tuned_params'] else []
    return words, tuned


def stock_options(options, fixes, *, sources=None):
    """Simulate system-wide persistence *before* deriving the independent entry."""
    additions = system_additions(relevant_args(options), fixes)
    if additions is None:
        raise ValueError('原厂参数重复、冲突或已有修补')
    words, tuned = stock_words(options)
    baseline = ' '.join(w for w in words if w != 'iommu=pt')
    if not BASE_OPTIONS.fullmatch(baseline):
        raise ValueError('非已核验的 Fedora 原厂参数')
    system = verify_sources(sources, words, fixes) if sources is not None else additions
    # System persistence and the BLS copy do not necessarily need the same edit.
    return ([*words, *additions, *tuned] if additions else options.split()), system


def stock_fields(raw, release):
    f = fields(raw)
    if (not KERNEL.fullmatch(release) or f['version'] != release or f['linux'] != '/vmlinuz-' + release
            or not f['title'].startswith(f'Fedora Linux ({release}) 45 ')
            or any(tag in f['title'].upper() for tag in ('HONOR', 'HFL', 'TEST]', 'RESCUE'))):
        raise ValueError('原厂标题、内核或目标版本不匹配')
    init = f'/initramfs-{release}.img'
    if f['initrd'] not in (init, init + ' $tuned_initrd'):
        raise ValueError('initramfs 不匹配或已叠加归档')
    return f


def render(raw, release, profile, *, sources=None):
    f = stock_fields(raw, release)
    fixes = profile['fixes']
    stock, additions = stock_options(f['options'], fixes, sources=sources)
    extra = []
    if 'gpio_ignore_wake' in fixes:
        gpio = 'gpiolib_acpi.ignore_wake=' + profile['firmware']['gpio_wake_pin']
        if not GPIO_ARG.fullmatch(gpio):
            raise ValueError('GPIO 唤醒引脚格式无效')
        extra.append(gpio)
    if 'skip_tdx' in fixes:
        extra.append('initcall_blacklist=tdx_enable')
    f['title'] += TITLE
    f['initrd'] = f'/{archive_name(release)} ' + f['initrd']
    f['options'] = ' '.join(extra + stock)
    return ''.join(f'{key} {val}\n' for key, val in f.items()).encode('ascii'), additions
