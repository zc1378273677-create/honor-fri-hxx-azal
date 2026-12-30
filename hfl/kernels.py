"""Fedora kernel-core disk evidence. Never infer runtime behaviour from a release."""
from hashlib import file_digest, sha256
from io import BytesIO
from pathlib import Path
import re
import subprocess

from .matcher import BASE_CONFIG, FIXES, check_capabilities, differences


BOOT_FILES = ('config', 'System.map', 'vmlinuz')
RPM_FILES = (*BOOT_FILES, 'modules.builtin', 'modules.builtin.modinfo')
QUERY = r'[%{=VERSION}-%{=RELEASE}.%{=ARCH}\t%{=FILEDIGESTALGO}\t%{FILENAMES}\t%{FILEDIGESTS}\n]'
RELEASE = re.compile(r'[A-Za-z0-9][A-Za-z0-9._+-]*')
FEDORA_RELEASE = re.compile(r'([0-9]+)\.([0-9]+)\.([0-9]+)-([0-9]+)\.fc45\.x86_64')


def manifests(output):
    """Take only per-release SHA-256 values. Never open paths supplied by RPM."""
    packages = {}
    for line in output.splitlines():
        release, algorithm, path, digest = line.split('\t')
        if not RELEASE.fullmatch(release):
            raise ValueError('无效的 kernel-core 标识')
        files = packages.setdefault(release, {})
        name = path.rsplit('/', 1)[-1]
        if name not in RPM_FILES or path not in (f'/lib/modules/{release}/{name}',
                                                 f'/usr/lib/modules/{release}/{name}'):
            continue
        valid = name not in files and algorithm == '8' and re.fullmatch('[0-9a-f]{64}', digest)
        files[name] = digest if valid else None
    return packages


def installed():
    try:
        output = subprocess.check_output(['/usr/bin/rpm', '-q', '--qf', QUERY, 'kernel-core'],
                                         text=True, stdin=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL, timeout=12)
        return manifests(output) or None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


# Conservative markers for the current Fedora build family. A renamed or optimized
# symbol means evidence is missing, not that a feature is necessarily unsupported.
SYMBOLS = {
    'acpi_table_upgrade': 'T', 'acpi_table_initrd_override': 't',
    'acpi_fan_hwmon_read': 't', '__param_ec_no_wakeup': 'r', '__param_ignore_wake': 'r',
    '__setup_initcall_blacklist': 'd', '__setup_iommu_setup': 'd', 'iommu_set_default_passthrough': 'T',
}


def map_evidence(data):
    types = {key.encode(): [] for key in (*SYMBOLS, 'tdx_enable')}
    registrations = []
    for line in BytesIO(data):
        fields = line.split()
        if len(fields) != 3:
            continue
        _, kind, name = fields
        if name in types:
            types[name].append(kind.decode('ascii', 'replace'))
        elif name.startswith(b'__initcall') and b'tdx_enable' in name:
            # Kbuild's counter and source line can move. Level 4 is subsys_initcall.
            registrations.append(kind == b'd' and bool(re.fullmatch(
                rb'__initcall__kmod_tdx__\d+_\d+_tdx_enable4', name)))
    markers = {key: types[key.encode()] == [kind] for key, kind in SYMBOLS.items()}
    markers['tdx_subsys_initcall'] = registrations == [True]
    return types[b'tdx_enable'], markers


def builtin_evidence(builtin, modinfo):
    info = modinfo.split(b'\0')

    def has_type(prefix, kind):
        return [s for s in info if s.startswith(prefix)] == [prefix + kind]

    return {
        'fan_builtin': builtin.splitlines().count(b'kernel/drivers/acpi/fan.ko') == 1,
        'fan_PNP0C0B': info.count(b'fan.alias=acpi*:PNP0C0B:*') == 1,
        'pinctrl_AMDI0030': info.count(b'pinctrl_amd.alias=acpi*:AMDI0030:*') == 1,
        'ignore_wake_charp': has_type(b'gpiolib_acpi.parmtype=ignore_wake:', b'charp'),
        'ec_no_wakeup_bool': has_type(b'acpi.parmtype=ec_no_wakeup:', b'bool'),
    }


def read_file(path, *, keep=False):
    """Hash the bytes actually parsed; stream the images and /boot copies."""
    try:
        if path.parent.is_symlink() or path.is_symlink() or not path.is_file() or not path.stat().st_size:
            return None, b''
        with path.open('rb') as stream:
            if not keep:
                return file_digest(stream, 'sha256').hexdigest(), b''
            data = stream.read()
            return sha256(data).hexdigest(), data
    except OSError:
        return None, b''


def inspect(release, manifest, *, modules=Path('/usr/lib/modules'), boot=Path('/boot')):
    if not RELEASE.fullmatch(release):
        raise ValueError('无效内核标识')
    folder = modules / release
    pairs, matches, content = {}, {}, {}
    for name in RPM_FILES:
        digest, content[name] = read_file(folder / name, keep=name != 'vmlinuz')
        expected = manifest.get(name) if manifest else None
        matches[name] = digest == expected if digest and expected else None
        if name in BOOT_FILES:
            copy, _ = read_file(boot / f'{name}-{release}')
            pairs[name] = copy == digest if digest and copy else None

    config = content['config'].decode('ascii', 'replace')
    relevant = BASE_CONFIG.union({'CMDLINE_BOOL'}, *(fix.requires for fix in FIXES.values()))
    flags = [f for f in re.findall(r'^CONFIG_(\w+)=y$', config, re.M) if f in relevant]
    symbols, markers = map_evidence(content['System.map'])
    markers['cmdline_disabled'] = config.splitlines().count('# CONFIG_CMDLINE_BOOL is not set') == 1
    markers.update(builtin_evidence(content['modules.builtin'], content['modules.builtin.modinfo']))
    return {'release': release, 'file_pairs': pairs, 'rpm_matches': matches if manifest is not None else None,
            'config_y': flags if config else None, 'tdx_enable_symbols': symbols, 'markers': markers}


def collect(running):
    packages = installed()
    if packages is None:
        return inspect(running, None), None
    current = inspect(running, packages.get(running))
    return current, [inspect(k, m) for k, m in packages.items() if k != running]


def retention(current, others):
    """cleanup.kernel_versions/kernel_plan: protection only, not a removal plan."""
    if others is None:
        return None
    versions = {}
    for kernel in (current, *others):
        release = kernel['release']
        match = FEDORA_RELEASE.fullmatch(release)
        if not match or not kernel.get('rpm_matches') or release in versions:
            return None
        versions[release] = tuple(map(int, match.groups()))
    ordered = sorted(versions, key=versions.get, reverse=True)
    keep = set(ordered[:2]) | {current['release']}
    # The default and references require the protected menu. Older RPMs are
    # never marked removable from this public inventory.
    return {'protected': [k for k in ordered if k in keep], 'needs_menu_check': [k for k in ordered if k not in keep],
            'default_verified': False, 'protect_rescue': True}


def required_markers(fixes):
    required = ['cmdline_disabled', '__param_ec_no_wakeup', 'ec_no_wakeup_bool']
    if 'scmd_azal' in fixes or 'hfn0_readonly' in fixes:
        required += ['acpi_table_upgrade', 'acpi_table_initrd_override']
    if 'hfn0_readonly' in fixes:
        required += ['acpi_fan_hwmon_read', 'fan_builtin', 'fan_PNP0C0B']
    if 'gpio_ignore_wake' in fixes:
        required += ['__param_ignore_wake', 'ignore_wake_charp', 'pinctrl_AMDI0030']
    if 'skip_tdx' in fixes:
        required += ['__setup_initcall_blacklist', 'tdx_subsys_initcall']
    if 'iommu_pt' in fixes:
        required += ['__setup_iommu_setup', 'iommu_set_default_passthrough']
    return required


def check(kernel, fixes):
    errors = check_capabilities(kernel, fixes)
    errors += differences('kernel.file_pairs', kernel.get('file_pairs'), dict.fromkeys(BOOT_FILES, True))
    errors += differences('kernel.rpm_matches', kernel.get('rpm_matches'), dict.fromkeys(RPM_FILES, True))
    errors += differences('kernel.markers', kernel.get('markers'), dict.fromkeys(required_markers(fixes), True))
    return errors
