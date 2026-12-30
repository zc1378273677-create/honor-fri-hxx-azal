"""Shared profile checks and the separate HFL-01 simulation policy."""
import re
from typing import NamedTuple


MACHINE = {'sys_vendor', 'product_name', 'board_name', 'product_sku', 'cpu_vendor', 'cpu_model'}
FIRMWARE = {
    'bios_version', 'ec_firmware_release', 'ec_device', 'ec_path', 'gpio_driver',
    'gpio_wake_pin', 'gpio_bridge_path', 'gpio_device_path',
}
EC_GPIO = {
    'honor_ec_loaded': False, 'ec_no_wakeup': False, 'gpio_acpi_event': True,
    'ignore_wake': '', 'ignore_interrupt': '',
}
STOCK = {'source': 'stock', 'headers_valid': True, 'fan_override_present': False}

# OS policy is independent of model profiles. Never suggest lowering security.
FEDORA_SYSTEM = {
    'os_id': 'fedora', 'version_id': '45', 'arch': 'x86_64', 'uefi': True,
    'separate_boot': True,
    'secure_boot': False, 'lockdown': 'none',
}
HOST_PLATFORM = FEDORA_SYSTEM | {'mem_sleep': 's2idle'}
FEDORA = FEDORA_SYSTEM | {'grub_bls': True, 'uki': False}
TARGET = {
    'image_matches': True, 'modules_match': True, 'initramfs_matches': True,
    'archive_chain_clean': True, 'parameter_semantics_verified': True,
}
BASE_CONFIG = {'X86_64', 'ACPI', 'ACPI_EC', 'SUSPEND', 'BLK_DEV_INITRD'}


class Fix(NamedTuple):
    requires: set[str]
    description: str


# Only built-in fixes can be selected. Profiles cannot supply templates or commands.
FIXES = {
    'scmd_azal': Fix({'ACPI_TABLE_UPGRADE'},
                     '修正 SCMD、AZAL；核对实时表摘要及 ACPI 错误为零'),
    'hfn0_readonly': Fix({'ACPI_TABLE_UPGRADE', 'ACPI_FAN', 'HWMON'},
                         '只读 HFN0；核对风扇转速接口，不调速'),
    'gpio_ignore_wake': Fix({'GPIO_ACPI', 'GPIOLIB', 'PINCTRL_AMD'},
                            'gpiolib_acpi.ignore_wake={pin}；核对单引脚过滤日志，保留 EC 唤醒'),
    'skip_tdx': Fix({'KALLSYMS', 'INTEL_TDX_HOST'},
                    'initcall_blacklist=tdx_enable；核对内核明确跳过的日志'),
    'iommu_pt': Fix({'AMD_IOMMU'},
                    '{pt} iommu=pt；核对生效仅一次及 Passthrough（可能降低 DMA 隔离）'),
}


def fields(data, allowed, name, *, required=False):
    if not isinstance(data, dict):
        raise ValueError(f'{name} 必须是表')
    extra = data.keys() - allowed
    if extra:
        raise ValueError(f'{name} 未知字段：{", ".join(sorted(extra))}')
    missing = allowed - data.keys()
    if required and missing:
        raise ValueError(f'{name} 缺少字段：{", ".join(sorted(missing))}')


def text(value):
    return isinstance(value, str) and bool(value.strip())


def string_list(value):
    return isinstance(value, list) and all(text(item) for item in value)


def validate_profile(profile):
    fields(profile, {'schema', 'id', 'machine', 'firmware', 'acpi', 'fixes', 'wake_limit_seconds'},
           'profile', required=True)
    if type(profile['schema']) is not int or profile['schema'] != 1 or not text(profile['id']):
        raise ValueError('配置版本或机型 ID 无效')
    for name, keys in [('machine', MACHINE), ('firmware', FIRMWARE)]:
        fields(profile[name], keys, f'profile.{name}', required=True)
        if not all(text(v) for v in profile[name].values()):
            raise ValueError(f'profile.{name} 只接受非空字符串')
    fields(profile['acpi'], {'dsdt_oem_revision', 'ssdt_count'}, 'profile.acpi', required=True)
    for key, n in {**profile['acpi'], 'wake_limit_seconds': profile['wake_limit_seconds']}.items():
        if type(n) is not int or n < 1:
            raise ValueError(f'{key} 必须为正整数')
    fixes = profile['fixes']
    if not string_list(fixes) or not fixes or len(set(fixes)) != len(fixes):
        raise ValueError('fixes 必须是非空、无重复的功能列表')
    unknown = set(fixes) - FIXES.keys()
    if unknown:
        raise ValueError('未知功能：' + ', '.join(sorted(unknown)))


def validate_sample(sample):
    fields(sample, {'schema', 'simulation', 'machine', 'firmware', 'acpi', 'platform', 'kernel'},
           'sample')
    if type(sample.get('schema')) is not int or sample['schema'] != 1 or sample.get('simulation') is not True:
        raise ValueError('仅接受 schema=1、simulation=true 的模拟样本')
    sections = {
        'machine': MACHINE,
        'firmware': FIRMWARE | EC_GPIO.keys(),
        'acpi': STOCK.keys() | {'dsdt_oem_revision', 'tables'},
        'platform': FEDORA.keys(),
        'kernel': TARGET.keys() | {'release', 'config_y', 'tdx_enable_symbols', 'relevant_args'},
    }
    for name, keys in sections.items():
        section = sample.get(name, {})
        fields(section, keys, name)
        # The evidence report is JSON. Reject TOML dates, floats and nested objects.
        for key, value in section.items():
            if key == 'tables':
                if not isinstance(value, dict) or not all(text(v) for v in value.values()):
                    raise ValueError('acpi.tables 必须是表名到指纹字符串的映射')
            elif type(value) not in (str, bool, int) and not string_list(value):
                raise ValueError(f'{name}.{key} 类型无效，版本号和标识请加引号')


def differences(name, observed, expected):
    if not observed:
        return [f'缺少 {name} 证据']
    errors = []
    for key, value in expected.items():
        if key not in observed or observed[key] is None:
            errors.append(f'缺少 {name}.{key}')
        elif type(observed[key]) is not type(value) or observed[key] != value:
            errors.append(f'{name}.{key} 不符（预期 {value!r}）')
    return errors


def validate_profiles(profiles):
    ids = set()
    for profile in profiles:
        validate_profile(profile)
        if profile['id'] in ids:
            raise ValueError(f'重复配置 ID：{profile["id"]}')
        ids.add(profile['id'])


def select(machine, profiles):
    validate_profiles(profiles)
    matches, conflicts = [], []
    for profile in profiles:
        errors = differences('machine', machine, profile['machine'])
        if errors:
            conflicts.append(f'{profile["id"]}：' + '；'.join(errors))
        else:
            matches.append(profile)
    if not matches:
        return None, ['无匹配机型', *conflicts]
    if len(matches) != 1:
        return None, ['多配置匹配：' + ', '.join(p['id'] for p in matches)]
    return matches[0], []


def check_acpi(acpi, profile, baseline):
    spec = profile['acpi']
    expected = STOCK | {'dsdt_oem_revision': spec['dsdt_oem_revision']}
    errors = differences('acpi', acpi, expected)
    if not isinstance(baseline, dict) or len(baseline) != spec['ssdt_count'] + 1:
        return errors + ['缺少完整的 TEST 专用原厂指纹清单']
    names = ['DSDT'] + [f'SSDT{i}' for i in range(1, spec['ssdt_count'] + 1)]
    if baseline.keys() != set(names) or not all(
        isinstance(v, str) and re.fullmatch(r'TEST:[0-9a-f]{64}', v) for v in baseline.values()
    ):
        return errors + ['TEST 专用原厂指纹清单名称或格式无效']
    tables = acpi.get('tables')
    if not isinstance(tables, dict):
        return errors + ['缺少或无效的 acpi.tables']
    for name in names:
        if name not in tables:
            errors.append(f'缺少原厂表 {name}')
        elif tables[name] != baseline[name]:
            errors.append(f'{name} 指纹漂移')
    for name in sorted(tables.keys() - baseline.keys()):
        errors.append(f'额外表 {name}，不能视为原厂')
    return errors


def check_capabilities(kernel, fixes):
    errors = []
    if not text(kernel.get('release')):
        errors.append('缺少目标 kernel.release')
    flags = kernel.get('config_y')
    if not string_list(flags) or len(set(flags)) != len(flags):
        errors.append('kernel.config_y 缺失、无效或重复')
    else:
        required = BASE_CONFIG.union(*(FIXES[fix].requires for fix in fixes))
        errors.extend(f'缺少 CONFIG_{key}=y' for key in sorted(required.difference(flags)))
        if 'CMDLINE_BOOL' in flags:
            errors.append('内核含内置启动参数，需单独核验')
    if 'skip_tdx' in fixes and kernel.get('tdx_enable_symbols') != ['t']:
        errors.append('kernel.tdx_enable_symbols 须证明唯一的本地 t 类型 tdx_enable 符号')
    return errors


def system_additions(args, fixes):
    """Project the stock kernel arguments. None means stop, not 'nothing to add'."""
    if args == []:
        return ('iommu=pt',) if 'iommu_pt' in fixes else ()
    if args == ['iommu=pt'] and 'iommu_pt' in fixes:
        return ()
    return None


def check_kernel(kernel, fixes):
    errors = differences('kernel', kernel, TARGET) + check_capabilities(kernel, fixes)
    if system_additions(kernel.get('relevant_args'), fixes) is None:
        errors.append('缺少 kernel.relevant_args 或存在重复、冲突、未核验的参数')
    return errors


def preview(profile, kernel):
    pin = profile['firmware']['gpio_wake_pin']
    pt = '拟系统级持久化一次' if system_additions(kernel['relevant_args'], profile['fixes']) else '沿用用户已有的'
    return {fix: FIXES[fix].description.format(pin=pin, pt=pt) for fix in profile['fixes']}


NEXT = {
    'machine': '核对完整 DMI、CPU 和配置唯一性，不套用相似机型。',
    'firmware': '核对 BIOS、EC 与 GPIO 证据，不修改固件或唤醒设置。',
    'acpi': '核对未覆盖的完整原厂表模拟清单，不复用已修补的表。',
    'platform': '核对发行版和引导环境，不降低安全设置。',
    'kernel': '补齐目标内核能力与参数证据，不按版本号放行。',
}


def checks_for(issues):
    checks = {}
    for name, reasons in issues.items():
        if reasons is None:
            checks[name] = {'status': 'not_checked', 'reasons': ['须先唯一匹配机型']}
        else:
            checks[name] = {'status': 'blocked' if reasons else 'pass', 'reasons': reasons}
    return checks


def evaluate(sample, profiles, test_baselines):
    """Return a read-only report. Invalid input schemas raise ValueError."""
    validate_sample(sample)
    profile, errors = select(sample.get('machine', {}), profiles)
    kernel = sample.get('kernel', {})
    issues = {
        'machine': errors,
        'firmware': None,
        'acpi': None,
        'platform': differences('platform', sample.get('platform', {}), FEDORA),
        'kernel': None,
    }
    if profile:
        issues['firmware'] = differences(
            'firmware', sample.get('firmware', {}), profile['firmware'] | EC_GPIO)
        issues['acpi'] = check_acpi(sample.get('acpi', {}), profile, test_baselines.get(profile['id']))
        issues['kernel'] = check_kernel(kernel, profile['fixes'])

    checks = checks_for(issues)
    blocked = next((name for name, reasons in issues.items() if reasons), None)
    return {
        'mode': 'simulation', 'profile': profile['id'] if profile else None,
        'target': kernel.get('release'), 'checks': checks,
        'fixes': {} if blocked else preview(profile, kernel),
        'can_write': False,
        'write_blockers': ['HFL-01 仅离线模拟', '模拟输入不能代替实机原厂与引导链核验'],
        'next_step': NEXT[blocked] if blocked else (
            f'只可复核模拟方案。实际唤醒 ≤ {profile["wake_limit_seconds"]} 秒须另行授权实测。'),
    }
