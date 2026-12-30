"""Read-only operation review. No probe, user-supplied paths, or authority to execute."""
from dataclasses import dataclass

from . import bls, boot, live, matcher, sources


ACTIONS = {'install': '安装修补', 'update': '更新修补', 'remove': '撤销单版修补', 'uninstall-all': '撤销全部修补'}
SELECT = ('update', 'remove')


@dataclass(frozen=True)
class Review:
    operation: str
    target: str
    blocked: tuple[str, ...]
    pending: tuple[str, ...]
    files: str
    parameters: str
    fixes: str
    recovery: str

    @property
    def confirmation(self):
        if self.operation in ('install', 'uninstall-all'):
            return ('先复核实际涉及的版本、文件和默认项。如需改动系统参数，必须单独确认。'
                    '任一步取消，整次操作都不写入。')
        return '只确认复核后的目标文件，不修改系统参数。没有变化时无需确认。'

    def brief(self):
        lines = [f'HFL · {ACTIONS[self.operation]} · 只读预检', f'范围：{self.target}']
        lines.extend('阻断：' + item for item in self.blocked)
        lines.extend('待核：' + item for item in self.pending)
        if self.fixes:
            lines.append('修补：' + self.fixes)
        lines.extend(['文件：' + self.files, '参数：' + self.parameters, '回退：' + self.recovery,
                      '确认：' + self.confirmation,
                      '未执行操作，不更改默认项或卸载内核。'])
        return '\n'.join(lines)


def targets(report, operation):
    """The inventory identifies kernels, not installed HFL pairs or the last stable entry."""
    retention = report['kernel_retention']
    if operation not in SELECT or not retention:
        return ()
    installed = retention['protected'] + retention['needs_menu_check']
    return tuple(v for v in installed if bls.KERNEL.fullmatch(v) and
                 (operation != 'remove' or v != report['target']))


def _parameters(layout, operation, blocked, pending):
    values = [layout.get(key) for key in ('etc_kernel_cmdline', *sources.GRUB)]
    if None in values:
        pending.append('持久参数来源不完整，不能把未知当作缺失。')
        return '不能判断是否需要补参，也不能认领已有参数。'
    cmdline, linux, optional = values
    additions = matcher.system_additions(cmdline, ('iommu_pt',))
    if additions is None or cmdline != linux + optional:
        blocked.append('内核命令行与 GRUB 持久参数不一致，或存在重复、冲突。')
        return '保留原设置，不自动覆盖或消除冲突。'
    if additions:
        if operation != 'install':
            blocked.append('两处持久来源均缺少 iommu=pt，只有新装可以补参。')
            return '不在独立启动项中临时补参。'
        pending.append('须核对原厂项与本次启动是否一致，补参另需确认。')
        return ('仅在另行确认后，向 /etc/kernel/cmdline 和 /etc/default/grub 各补一次 iommu=pt。'
                '若仅原厂项已有则保留原位置。直通模式可能降低 DMA 隔离。')
    if operation == 'uninstall-all':
        pending.append('两份配置的归属标记和内容尚未核实。')
        return '仅在确认归属并另行同意后撤销 HFL 新增的 iommu=pt。保留用户原有参数，不追改原厂项。'
    if operation == 'update':
        return '持久来源各有一次 iommu=pt。新原厂项也必须已继承一次，不能在副本里补参。'
    return '两处持久来源各有一次 iommu=pt，保留原设置，不重复添加。'


def _impact(operation, release):
    if operation == 'uninstall-all':
        return ('先核实所有 HFL 文件对，再移除独立启动项和独占归档。保留旧 HONOR 项。',
                '保留原厂项和 Rescue。发生冲突时停止；只卸载 HFL 软件包也不会撤销修补。')
    if not release:
        return '未选择目标，不推断具体文件。', '未核实启动菜单，不能保证可回退。'
    image = '/boot/' + bls.archive_name(release)
    if operation == 'remove':
        return (f'仅移除对应 HFL 启动项及独占归档 {image}，保留该内核和原厂项。',
                '保留其他版本的修补。若涉及最后一份自管参数，须按全部撤销重新核验。')
    return (f'创建独立 HFL 启动项与 {image}。已匹配的文件不重建，同名冲突不覆盖。',
            '保留同版原厂项和 Rescue，不切换默认或安排重启。ACPI 覆盖可能影响音频或唤醒，不保证自动回退。')


def assess(report, operation, release=None):
    """Use only live diagnostic fields. Even an empty conflict list is NOT approval."""
    if report.get('mode') != 'live' or report.get('can_write') is not False or operation not in ACTIONS:
        raise ValueError('仅支持只读实机报告和已知操作')
    if release is not None and release not in targets(report, operation):
        raise ValueError('目标不在本次操作允许的已装内核列表内')
    current = report['target']
    evidence = report['evidence']
    layout = evidence.get('boot', {})
    blocked, pending = [], []
    hook = evidence['hook']
    if hook == '0.5.0':
        blocked.append('已安装 HONOR 0.5.0。保留现有插件，不自动迁移或叠加修补。')
    elif hook != 'absent':
        blocked.append('已有其他插件或插件状态不明，HFL 不接管。')
    supported = report['profile'] == 'FRI-H56'
    if not supported:
        blocked.append('没有唯一匹配的受支持机型，不能套用其他机型的修补。')
    elif report['checks']['firmware']['status'] != 'pass':
        blocked.append('BIOS、EC 或 GPIO 条件不匹配或缺少证据。')
    platform = evidence['platform']
    if platform.get('secure_boot') is True or platform.get('lockdown') in ('integrity', 'confidentiality'):
        blocked.append('Secure Boot 或内核锁定已启用，不安装 ACPI 覆盖。请保留安全设置。')
    elif matcher.differences('platform', platform, matcher.HOST_PLATFORM):
        blocked.append('系统、引导分区或安全状态不满足要求或无法确认。不要降低安全设置。')

    if not bls.KERNEL.fullmatch(current):
        blocked.append('运行内核不是受支持的 Fedora 45 标准版本。')
    if not report['kernel_retention']:
        pending.append('已装内核清单或版本依据不完整。')
    if operation == 'install':
        release = current if bls.KERNEL.fullmatch(current) else None
        target = release or '运行内核版本不受支持'
    elif operation == 'uninstall-all':
        target = '本机所有 HFL 修补项（数量未核实）'
    else:
        target = release or '尚未选择内核'
        if not release:
            pending.append('请选择目标内核。' if targets(report, operation) else '没有可选的目标内核。')

    versions = tuple(dict.fromkeys((current, release))) if release else (current,)
    if supported:
        for version in versions:
            if report['kernel_static'].get(version, {}).get('status') != 'pass':
                which = '运行' if version == current else '目标'
                blocked.append(which + '内核未通过静态检查，或缺少必要文件证据。')
        key = live.required_layout(report['environment'], update=operation == 'update')
        if not key:
            blocked.append('本次覆盖特征未核实。' if operation == 'update' else '该操作要求从未覆盖的原厂环境启动。')
        elif report['acpi_comparison'][report['profile']][key]['table_status'] != 'match':
            pending.append('当前进程未能核实完整 ACPI 表正文。不可读不等于不匹配。')
    images = boot.image_status(layout, versions)
    if images == 'conflict':
        blocked.append('检测到不兼容的启动方式或镜像，不按传统 Fedora GRUB 处理。')
    elif images != 'match':
        pending.append('未确认运行和目标镜像均符合传统 GRUB 启动要求。')
    if (layout.get('grub_enable_blscfg') is False or layout.get('grub_default_saved') is False
            or layout.get('grub_savedefault') is True):
        blocked.append('可见 GRUB 选择策略不符合要求，保留现有设置。')
    if operation in ('remove', 'uninstall-all'):
        pending.append('须确认当前原厂项也是默认项，并逐对核实 HFL 文件归属、外部引用和 Rescue。')
    else:
        pending.append('须核实目标原厂项、默认选择、Rescue、镜像和归档链。不能仅凭内核版本判断是否需要修补。')
    if operation == 'install':
        pending.append('若为标准 Fedora 自动隐藏菜单，创建时会明确提示仅下次显示。')
    fixes = ''
    if supported:
        files, recovery = _impact(operation, release)
        parameters = _parameters(layout, operation, blocked, pending)
        if release and operation in ('install', 'update'):
            fixes = ('修正 SCMD 与 AZAL，提供只读风扇转速接口；仅在独立项中过滤 GPIO 18 唤醒、跳过 TDX 初始化。'
                     '保留 EC 唤醒。')
    else:
        files, parameters, recovery = '不生成文件方案。', '不修改启动参数。', '保持原状。'
    return Review(operation, target, tuple(blocked), tuple(pending), files, parameters, fixes, recovery)
