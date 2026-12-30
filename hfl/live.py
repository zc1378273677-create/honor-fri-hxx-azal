"""Read-only policy for the running boot. Never produce a repair plan."""
from . import kernels
from .acpi import OVERLAY, compare, stock_errors
from .matcher import FEDORA, NEXT, checks_for, differences, select, system_additions


def check_firmware(fw, profile):
    expected = profile['firmware'].copy()
    pin = expected.pop('gpio_wake_pin')
    expected.update(honor_ec_loaded=False, ec_no_wakeup=False, ignore_interrupt='')
    errors = differences('firmware', fw, expected)
    if (fw.get('gpio_event_pins') or []).count(pin) != 1:
        errors.append(f'未证实唯一的 GPIO ACPI:Event {pin}')
    return errors


def runtime(evidence, profile, comparisons):
    """Classify boot signals independently of the installed kernel-install hook."""
    log = evidence['log'] or {}
    tables = evidence['acpi'] or {}
    hashes = tables.get('sha256', {})
    spec = profile['acpi']
    pin = profile['firmware']['gpio_wake_pin']
    # An extra SSDT or HFN0 alone could also be a firmware change.
    known_digest = 'override_050_fan01' in comparisons and any(
        hashes.get(name) == row['sha256'] for name, row in OVERLAY.items())
    overlay = known_digest or any(log.get(key) for key in (
        'table_overrides', 'upgrades', 'dsdt_override', 'fan_install'))
    expected = {'dsdt_oem_revision': spec['dsdt_oem_revision'], 'aml_loaded': spec['ssdt_count'] + 1,
                'initrd_tables': [], 'table_overrides': [], 'invalid_table_events': 0,
                'upgrades': 0, 'dsdt_override': False, 'fan_install': False, 'tdx_skips': 0, 'ignored_pins': []}
    layout = comparisons['historical_stock']
    args = evidence['args']
    if overlay:
        if 'override_050_fan01' not in comparisons:
            return 'override', ['此机型没有已知的覆盖对照']
        layout = comparisons['override_050_fan01']
        expected.update(dsdt_oem_revision=4, aml_loaded=27, upgrades=2, dsdt_override=True,
                        table_overrides=['DSDT Physical'],
                        initrd_tables=sorted([n[:4], row['size']] for n, row in OVERLAY.items()),
                        fan_install=True, tdx_skips=1, ignored_pins=[pin], passthrough=True, acpi_errors=0)
        args_ok = args == sorted([f'gpiolib_acpi.ignore_wake={pin}', 'initcall_blacklist=tdx_enable', 'iommu=pt'])
    else:
        args_ok = system_additions(args, profile['fixes']) is not None
        if args == ['iommu=pt']:
            expected['passthrough'] = True
    errors = differences('log', log, expected)
    errors += differences('firmware', evidence['firmware'], {'ignore_wake': pin if overlay else ''})
    errors += differences('runtime', evidence, {'hfn0': 'fan1_input' if overlay else 'absent'})
    if not args_ok:
        errors.append('本次启动相关参数缺失、重复或冲突')
    errors += layout['conflicts']
    journal = layout['journal']
    if journal is None:
        errors.append('缺少有效的 ACPI 日志表头对照')
    elif journal['missing'] or journal['extra']:
        errors.append(f"ACPI 日志表头不符：未匹配 {len(journal['missing'])}，额外 {journal['extra']}")
    if errors:
        return ('override' if overlay else 'unknown'), errors
    return ('override_050_like' if overlay else 'stock_candidate'), []


def required_layout(environment, *, update):
    """Only a kernel update can reuse the known override instead of stock tables."""
    if environment == 'stock_candidate':
        return 'historical_stock'
    if update and environment == 'override_050_like':
        return 'override_050_fan01'
    return None


def assess(evidence, profiles, references):
    profile, errors = select(evidence['machine'], profiles)
    kernel = evidence['kernel']
    targets = [kernel, *(evidence.get('other_kernels') or [])]
    static = {k['release']: kernels.check(k, profile['fixes']) if profile else None for k in targets}
    environment = 'unknown'
    comparisons = {}
    next_step = NEXT['machine']
    issues = {
        'machine': errors, 'firmware': None, 'runtime': None, 'acpi': None,
        'platform': differences('platform', evidence['platform'], FEDORA | {'mem_sleep': 's2idle'}),
        'kernel_capabilities': static[kernel['release']],
        'boot_chain': ['未核验 BLS、默认项、回退项、模块完整性、initramfs、归档链及目标参数语义'],
    }
    access = evidence.get('boot', {}).get('readable', {})
    unavailable = ['/boot/' + name for name, ok in access.items() if not ok]
    if unavailable:
        issues['boot_chain'].append('当前不可读或路径缺失：' + '、'.join(unavailable))
    if profile:
        issues['firmware'] = check_firmware(evidence['firmware'], profile)
        result = compare(evidence['acpi'], profile, references, evidence['log'])
        comparisons[profile['id']] = result
        environment, issues['runtime'] = runtime(evidence, profile, result)
        issues['acpi'] = stock_errors(evidence['acpi'], result)
        if environment != 'stock_candidate':
            issues['acpi'].append('覆盖或来源未明，不能当作原厂输入')
        next_step = '保留现状。另行确认后从无覆盖环境独立复采完整原厂表；不以日志或插件推断启动项。'
        if environment == 'stock_candidate':
            stock = result['historical_stock']
            if issues['firmware']:
                next_step = '先核对固件和设备条件，不把本次表当作机型基线。'
            elif stock['table_status'] == 'incomplete':
                next_step = (f"若本次启动尚未核过，确认无覆盖并获准只读后，用系统 sha256sum 一次读齐 {stock['expected']} 张静态表，"
                             '交给普通用户的 inspect --sha256sum historical_stock 对照，不拼接旧摘要。')
            elif stock['table_status'] == 'match':
                next_step = '本次原厂候选表与历史样本匹配。保留现状，启动项及归档链仍未核验。'
        elif environment == 'override_050_like' and result['override_050_fan01']['table_status'] == 'incomplete':
            next_step = ('保留当前覆盖。若本次启动尚未核过，另行确认后用系统 sha256sum 读取表摘要，交给普通用户的 '
                         'inspect --sha256sum override_050_fan01 对照；不算原厂复采。')
    blockers = ['仅诊断；历史样本不能证明完整原厂基线或授权写入']
    if evidence.get('other_kernels') is None:
        blockers.append('无法核实 kernel-core 安装清单')
    elif kernel.get('rpm_matches') is None:
        blockers.append('运行版本已不在 kernel-core 安装清单内')
    if evidence['hook'] != 'absent':
        blockers.append('现有插件存在或状态不明，不能按全新安装处理')
    return {
        'mode': 'live', 'environment': environment, 'profile': profile['id'] if profile else None,
        'target': kernel['release'], 'checks': checks_for(issues),
        'acpi_comparison': comparisons, 'kernel_static': checks_for(static), 'evidence': evidence,
        'kernel_retention': kernels.retention(kernel, evidence.get('other_kernels')),
        'can_write': False, 'write_blockers': blockers,
        'next_step': next_step,
    }


def _pt_count(*sources):
    if any(source is None for source in sources):
        return '未知'
    return f"{sum(source.count('iommu=pt') for source in sources)} 次"


def pt_counts(evidence):
    """Literal counts only. Never merge runtime, kernel-install and GRUB inputs."""
    layout = evidence.get('boot', {})
    grub = _pt_count(layout.get('grub_cmdline_linux'), layout.get('grub_cmdline_linux_default'))
    return _pt_count(evidence['args']), _pt_count(layout.get('etc_kernel_cmdline')), grub


def installed_hook(evidence):
    return {'absent': '未发现', '0.5.0': '0.5.0', 'replaced': '0.5.0 已暂停', 'other': '其他版本'}.get(evidence['hook'], '未知')


def brief(report):
    """A terminal view of the same assessment, not another probe or a write decision."""
    evidence = report['evidence']
    environment = report['environment']
    boot = {'stock_candidate': '原厂特征，未见 ACPI 覆盖', 'override_050_like': '符合 0.5.0 / FAN01 覆盖特征',
            'override': '检测到覆盖，特征不完整', 'unknown': '无法判定'}[environment]
    hook = installed_hook(evidence)
    static = report['kernel_static']
    passed = sum(row['status'] == 'pass' for row in static.values())
    kernels = f'{passed}/{len(static)} 通过' if evidence.get('other_kernels') is not None else '安装清单不完整'
    if report['profile'] is None:
        kernels = '机型未匹配，未检查'
    retention = report['kernel_retention']
    if retention:
        kernels += (f"；运行版与最新两版共保护 {len(retention['protected'])} 版，"
                    f"另 {len(retention['needs_menu_check'])} 版未核实启动项引用")
    lines = [f"HFL · {report['profile'] or '未匹配机型'} · {report['target']}",
             f'本次启动：{boot}；已安装插件：{hook}', f'内核静态检查：{kernels}']
    patches = evidence.get('patches')
    if patches and report['target'] in patches:
        from .catalog import labels
        found = labels(patches[report['target']])
        if found:
            lines[1] += '；本版可见归档：' + found
    current, cmdline, grub = pt_counts(evidence)
    lines.append(f'iommu=pt：本次 {current} · kernel/cmdline {cmdline} · GRUB 参数 {grub}（不代表实际启动项）')
    log = evidence['log']
    if log:
        passthrough = 'Passthrough' if log['passthrough'] else '未确认 Passthrough'
        lines.append(f"DSDT Rev {log['dsdt_oem_revision'] or '未知'} · TDX 跳过 {log['tdx_skips']} 次 · "
                     f"GPIO 过滤 {len(log['ignored_pins'])} 项 · IOMMU {passthrough} · ACPI 错误 {log['acpi_errors']} 行")
    else:
        lines.append('本次内核日志不完整，无法核对启动参数效果。')
    if environment in ('stock_candidate', 'override_050_like'):
        key = 'historical_stock' if environment == 'stock_candidate' else 'override_050_fan01'
        result = report['acpi_comparison'][report['profile']][key]
        count = result['expected']
        body = f"摘要匹配 {result['sha256_matches']}/{count}"
        if result['table_status'] == 'incomplete':
            body = f"{count - result['sha256_matches']} 张表正文不可读"
        lines.append(f"ACPI：长度 {result['size_matches']}/{count}，日志表头 {result['journal']['matched']}/{count}，{body}")
    names = {'machine': '机型', 'firmware': '固件', 'runtime': '启动特征', 'acpi': '原厂表',
             'platform': '平台', 'kernel_capabilities': '运行内核', 'boot_chain': '引导链'}
    blocked = [names[k] for k, row in report['checks'].items() if row['status'] == 'blocked']
    if blocked:
        lines.append('未通过或证据不足：' + '、'.join(blocked))
    lines.append('仅诊断：未核实实际默认项，不修改插件或启动项。')
    return '\n'.join(lines)
