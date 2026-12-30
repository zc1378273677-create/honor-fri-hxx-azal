"""Unprivileged Linux observations. Only selected fields leave this module."""
from hashlib import file_digest
import os
from pathlib import Path
import platform
import re
import subprocess

from . import acpi, boot, catalog, kernels
from .boot import relevant_args


LEGACY_HOOK = Path('/etc/kernel/install.d/99-honor-fri.install')
HOOK_050 = '51e82c7486045c8f123779ad0ee8f173f7869f06b057bde11be951442397e055'
DMI = Path('/sys/class/dmi/id')
DEVICES = Path('/sys/bus/acpi/devices')
BOOT_PATTERN = (
    r'^Linux version |^ACPI: (DSDT |SSDT |FACP |Table Upgrade:|[0-9]+ ACPI AML tables'
    r'|ACPI OVERRIDE:|kernel is locked down, ignoring table override|.... ACPI table found in initrd'
    r'|.... 0x[0-9A-F]+ (Physical|Logical) table override)|^ACPI (BIOS )?Error'
    r'|^initcall tdx_enable blacklisted|^iommu: Default domain type:|^amd_gpio .*Ignoring wakeup'
)


def read(path):
    try:
        return Path(path).read_text().strip()
    except (OSError, UnicodeError):
        return None


def unique(items):
    return items[0] if len(items) == 1 else None


def cpu(info):
    # Require the same complete identification in every processor record.
    identities = set()
    for block in (info or '').strip().split('\n\n'):
        vendor = unique(re.findall(r'^vendor_id\s*:[ \t]*(.+)$', block, re.M))
        model = unique(re.findall(r'^model name\s*:[ \t]*(.+)$', block, re.M))
        if not vendor or not model:
            return {}
        identities.add((vendor, model))
    if len(identities) != 1:
        return {}
    vendor, brand = identities.pop()
    return {'cpu_vendor': vendor, 'cpu_model': re.sub(r' w/ Radeon [0-9]+M Graphics$', '', brand)}


def gpio_param(key):
    value = read('/sys/module/gpiolib_acpi/parameters/' + key)
    return '' if value == '(null)' else value


def firmware():
    ec = unique(list(DEVICES.glob('PNP0C09:*')))
    controller = unique(list(Path('/sys/bus/platform/devices').glob('AMDI0030:*')))
    irq = read('/proc/interrupts')
    pins, driver = None, None
    if controller and (controller / 'driver').is_symlink():
        driver = (controller / 'driver').resolve().name
        if irq:
            pins = [f'{controller.name}@{pin}' for pin in re.findall(
                rf'\b{re.escape(driver)}\s+(\d+)\s+ACPI:Event[ \t]*$', irq, re.M)]
    # Check both firmware nodes on a real parent-child PCI path, not just ACPI names.
    routes = []
    for dev in Path('/sys/bus/pci/devices').iterdir():
        path = read(dev / 'firmware_node/path')
        if path and path.endswith('.WLAN'):
            routes.append((read(dev.resolve().parent / 'firmware_node/path'), path))
    bridge, wlan = unique(routes) or (None, None)
    return {
        'bios_version': read(DMI / 'bios_version'), 'ec_firmware_release': read(DMI / 'ec_firmware_release'),
        'ec_device': ec.name if ec else None, 'ec_path': read(ec / 'path') if ec else None,
        'honor_ec_loaded': any(p.name == 'honor_ec' for p in Path('/sys/module').iterdir()),
        'ec_no_wakeup': {'N': False, 'Y': True}.get(read('/sys/module/acpi/parameters/ec_no_wakeup')),
        'gpio_driver': driver, 'gpio_event_pins': pins,
        'gpio_bridge_path': bridge, 'gpio_device_path': wlan,
        'ignore_wake': gpio_param('ignore_wake'), 'ignore_interrupt': gpio_param('ignore_interrupt'),
    }


def fan_interface():
    fans = [d for d in DEVICES.iterdir() if d.name.startswith('PNP0C0B:')]
    paths = [read(d / 'path') for d in fans]
    if None in paths:
        return None
    if r'\_SB_.HFN0' not in paths:
        return 'absent'
    hwmon = fans[paths.index(r'\_SB_.HFN0')] / 'physical_node/hwmon'
    if any(read(d / 'name') == 'acpi_fan' and (d / 'fan1_input').is_file() for d in hwmon.glob('hwmon*')):
        return 'fan1_input'
    return 'device_only'


def active(path):
    return unique(re.findall(r'\[([^\]]+)\]', read(path) or ''))


def system():
    release = platform.freedesktop_os_release()
    efi = Path('/sys/firmware/efi')
    try:
        data = (efi / 'efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c').read_bytes()
    except OSError:
        data = b''
    return {'os_id': release.get('ID'), 'version_id': release.get('VERSION_ID'),
            'arch': os.uname().machine, 'uefi': efi.is_dir(), 'separate_boot': Path('/boot').is_mount(),
            'secure_boot': {0: False, 1: True}.get(data[-1]) if len(data) == 5 else None,
            'lockdown': active('/sys/kernel/security/lockdown'), 'mem_sleep': active('/sys/power/mem_sleep')}


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def parked(path):
    # Neither *.install nor *.conf: kernel-install and GRUB ignore the parked file.
    return path.with_name('.' + path.name + '.hfl-050')


def hook():
    try:
        present = []
        for path, state in ((LEGACY_HOOK, '0.5.0'), (parked(LEGACY_HOOK), 'replaced')):
            try:
                path.lstat()
            except FileNotFoundError:
                continue
            if path.is_symlink() or not path.is_file() or digest(path) != HOOK_050:
                return 'other'
            present.append(state)
        return present[0] if len(present) == 1 else 'other' if present else 'absent'
    except OSError:
        return None


def acpi_log(lines):
    """Separate initrd discovery, upgrade requests, applied overrides and printed headers."""
    groups, revisions, initrd, overrides = {}, [], [], []
    invalid = 0
    for line in lines:
        if line.startswith(('ACPI: ACPI OVERRIDE:', 'ACPI: kernel is locked down, ignoring table override')):
            invalid += 1
        elif ' ACPI table found in initrd ' in line:
            found = re.fullmatch(
                r'ACPI: (DSDT|SSDT|FACP) ACPI table found in initrd \[.*\]\[0x([a-fA-F0-9]{1,8})\]', line)
            if found:
                initrd.append([found[1], int(found[2], 16)])
            else:
                invalid += 1
        elif ' table override, new table:' in line:
            hit = re.fullmatch(r'ACPI: (DSDT|SSDT|FACP) 0x[0-9A-F]{1,16} (Physical|Logical) '
                               r'table override, new table: 0x[0-9A-F]{1,16}', line)
            overrides.append(f'{hit[1]} {hit[2]}' if hit else 'other')
        elif line.startswith(('ACPI: DSDT ', 'ACPI: SSDT ', 'ACPI: FACP ')):
            row = re.fullmatch(r'ACPI: (DSDT|SSDT|FACP) 0x[0-9A-F]{1,16} ([0-9A-F]{6,8}) \(([^()]*)\)', line)
            header = ' '.join(row[3].split()) if row else ''
            fields = acpi.PRINTED_HEADER.fullmatch(header)
            if not fields:
                invalid += 1
                continue
            groups.setdefault(row[1] + ' ' + header, []).append(int(row[2], 16))
            if row[1] == 'DSDT':
                revisions.append(int(fields['oem_revision'], 16))
    return {
        'dsdt_oem_revision': unique(revisions), 'table_headers': groups, 'invalid_table_events': invalid,
        'initrd_tables': sorted(initrd), 'table_overrides': overrides,
        'upgrades': sum(s.startswith('ACPI: Table Upgrade:') for s in lines),
        'dsdt_override': any(re.fullmatch(r'ACPI: Table Upgrade: override \[DSDT- *HONOR *-EDK2 *\]', s)
                             for s in lines),
        'fan_install': 'ACPI: Table Upgrade: install [SSDT-FRIHXX-FRIFAN01]' in lines,
    }


def parse_log(lines, release):
    versions = [s for s in lines if s.startswith('Linux version ')]
    if len(versions) != 1 or not versions[0].startswith(f'Linux version {release} '):
        return None
    text = '\n'.join(lines)
    domains = [s for s in lines if s.startswith('iommu: Default domain type:')]
    loaded = unique(re.findall(r'^ACPI: (\d+) ACPI AML tables successfully acquired and loaded', text, re.M))
    return acpi_log(lines) | {
        'aml_loaded': int(loaded) if loaded else None,
        'tdx_skips': lines.count('initcall tdx_enable blacklisted'),
        'ignored_pins': [f'{dev}@{pin}' for dev, pin in re.findall(
            r'^amd_gpio (\S+): Ignoring wakeup on pin (\d+)$', text, re.M)],
        'passthrough': len(domains) == 1 and domains[0].startswith('iommu: Default domain type: Passthrough'),
        'acpi_errors': sum(s.startswith(('ACPI Error', 'ACPI BIOS Error')) for s in lines),
    }


def boot_log(release):
    try:
        output = subprocess.check_output(['/usr/bin/journalctl', '-b', '-k', '--no-pager', '-o', 'cat',
                                          '-g', BOOT_PATTERN], stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                         text=True, errors='replace', timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return parse_log(output.splitlines(), release)


def host(release, cmdline):
    """Collect current host facts without reading the firmware tables a second time."""
    dmi = {k: read(DMI / k) for k in ('sys_vendor', 'product_name', 'board_name', 'product_sku')}
    return {'machine': dmi | cpu(read('/proc/cpuinfo')), 'firmware': firmware(), 'platform': system(),
            'hook': hook(), 'hfn0': fan_interface(), 'args': relevant_args(cmdline), 'log': boot_log(release)}


def collect():
    release = os.uname().release
    current, others = kernels.collect(release)
    try:
        tables = acpi.inventory(Path('/sys/firmware/acpi/tables'))
    except OSError:
        tables = None
    cmdline = read('/proc/cmdline')
    layout = boot.observe(current, others, cmdline, read('/etc/default/grub'), read('/etc/kernel/cmdline'))
    retention = kernels.retention(current, others)
    patches = catalog.observe(retention['protected'] + retention['needs_menu_check']) if retention else None
    return host(release, cmdline) | {'acpi': tables, 'kernel': current, 'other_kernels': others,
                                    'boot': layout, 'patches': patches}
