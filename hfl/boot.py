"""Fedora boot hints. Neither loader variables nor disk files identify a menu entry."""
import os
from pathlib import Path
import re
import shlex
import subprocess

from .kernels import RELEASE


GPIO_ARG = re.compile(r'gpiolib_acpi\.ignore_wake=[A-Z0-9]{8}:[0-9]+@[0-9]+')
LOADER_GUID = '4a67b082-0a4c-41cf-b6c7-440b29bb8c4f'
MARKERS = ('LoaderEntrySelected', 'StubInfo', 'StubFeatures', 'StubImageIdentifier')


def loader(efivars):
    """Only report a known family, never arbitrary EFI strings or paths."""
    try:
        data = (efivars / f'LoaderInfo-{LOADER_GUID}').read_bytes()
        # Volatile boot-service + runtime access, followed by a UTF-16LE C string.
        if data[:4] != b'\x06\0\0\0':
            return None
        match = re.fullmatch(r'(GRUB|systemd-boot) [0-9][0-9A-Za-z._+~-]*\x00', data[4:].decode('utf-16le'))
        return match[1] if match else None
    except (OSError, UnicodeError):
        return None


def literal(defaults, key):
    """A single literal assignment in /etc/default/grub, not evaluated shell state."""
    lines = [s.strip() for s in (defaults or '').splitlines()
             if not s.lstrip().startswith('#') and re.search(rf'\b{re.escape(key)}\b', s)]
    if len(lines) != 1 or not lines[0].startswith(key + '=') or any(c in lines[0] for c in '`$\\;|&<>'):
        return None
    try:
        words = shlex.split(lines[0])
    except ValueError:
        return None
    return words[0].partition('=')[2] if len(words) == 1 else None


def kernel_words(cmdline):
    if not cmdline or '"' in cmdline:
        return None
    words = cmdline.split()
    return words[:words.index('--')] if '--' in words else words


def relevant_args(cmdline):
    words = kernel_words(cmdline)
    if words is None:
        return None
    args = []
    for word in words:
        key = word.partition('=')[0].replace('-', '_')
        if key.startswith(('iommu', 'amd_iommu', 'intel_iommu', 'initcall_blacklist', 'gpiolib_acpi', 'acpi')):
            if word in ('iommu=pt', 'initcall_blacklist=tdx_enable') or GPIO_ARG.fullmatch(word):
                args.append(word)
            else:
                args.append('其他相关参数')  # Never include arbitrary command line values.
    return sorted(args)


def source_args(line):
    """Only simple, single-line config values. Never merge sources into the live command line."""
    if line is None or any(c in line for c in "\r\n\0#`$\\\"'"):
        return None
    return relevant_args(line) if line else []


def cmdline_defaults(defaults):
    """An omitted optional assignment is empty; an unreadable or invalid one is not."""
    name = 'GRUB_CMDLINE_LINUX_DEFAULT'
    optional = literal(defaults, name)
    if defaults and not any(name in s for s in defaults.splitlines() if not s.lstrip().startswith('#')):
        optional = ''
    return {'grub_cmdline_linux': literal(defaults, 'GRUB_CMDLINE_LINUX'),
            'grub_cmdline_linux_default': optional}


def grub_defaults(defaults):
    """Configuration inputs only, not values of saved_entry, next_entry or save_default."""
    flags = {'true': True, 'false': False}
    selector = literal(defaults, 'GRUB_DEFAULT')
    return {
        'grub_enable_blscfg': flags.get(literal(defaults, 'GRUB_ENABLE_BLSCFG')),
        'grub_default_saved': selector == 'saved' if selector else None,
        'grub_savedefault': flags.get(literal(defaults, 'GRUB_SAVEDEFAULT')),
        **{key: source_args(value) for key, value in cmdline_defaults(defaults).items()},
    }


def image_matches(cmdline, release):
    """Compare a label only. Never open a path from BOOT_IMAGE."""
    values = [arg for arg in kernel_words(cmdline) or [] if arg.partition('=')[0] == 'BOOT_IMAGE']
    if len(values) != 1 or not values[0].startswith('BOOT_IMAGE='):
        return None
    return bool(re.fullmatch(r'BOOT_IMAGE=(?:\(hd[0-9]+,gpt[0-9]+\))?/vmlinuz-' + re.escape(release), values[0]))


def image_type(kernel, boot):
    """Only classify the corresponding, RPM-matched /boot copy, not the running image."""
    release = kernel['release']
    if (not RELEASE.fullmatch(release) or kernel['file_pairs'].get('vmlinuz') is not True
            or (kernel['rpm_matches'] or {}).get('vmlinuz') is not True):
        return None
    try:
        output = subprocess.check_output(
            ['/usr/bin/bootctl', '--no-pager', 'kernel-identify', str(boot / f'vmlinuz-{release}')],
            stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, timeout=5)
    except (OSError, UnicodeError, subprocess.SubprocessError):
        return None
    kind = output.removesuffix('\n')
    return kind if kind in ('pe', 'uki', 'addon', 'unknown') else None


def image_status(layout, versions):
    """Missing evidence is not a positive conflict. Only a full match can proceed."""
    types = [layout.get('bootctl_types', {}).get(k) for k in versions]
    loader = layout.get('efi_loader')
    markers = layout.get('efi_markers')
    matches = layout.get('boot_image_matches_release')
    if (loader not in ('GRUB', None) or markers or matches is False
            or any(t in ('uki', 'addon') for t in types)):
        return 'conflict'
    if loader == 'GRUB' and markers == [] and matches is True and types and all(t == 'pe' for t in types):
        return 'match'
    return 'unknown'


def observe(current, others, cmdline, defaults, etc_cmdline, *,
            efivars=Path('/sys/firmware/efi/efivars'), boot=Path('/boot')):
    # Check marker existence only. Do not read entry IDs, device UUIDs or stub paths.
    markers = None
    try:
        if efivars.is_dir() and os.access(efivars, os.X_OK):
            markers = [key for key in MARKERS if (efivars / f'{key}-{LOADER_GUID}').is_file()]
    except OSError:
        pass
    return {
        'efi_loader': loader(efivars), 'efi_markers': markers,
        'boot_image_matches_release': image_matches(cmdline, current['release']),
        **grub_defaults(defaults),
        'etc_kernel_cmdline': source_args(etc_cmdline),
        'readable': {
            'grub2/grub.cfg': os.access(boot / 'grub2/grub.cfg', os.R_OK),
            'grub2/grubenv': os.access(boot / 'grub2/grubenv', os.R_OK),
            'loader/entries': os.access(boot / 'loader/entries', os.R_OK | os.X_OK),
            'efi': os.access(boot / 'efi', os.R_OK | os.X_OK),
        },
        'bootctl_types': {k['release']: image_type(k, boot) for k in (current, *(others or ()))},
    }
