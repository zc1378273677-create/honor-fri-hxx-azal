"""Redacted results of the locked Fedora check. No token, path input, or commit method."""
from dataclasses import dataclass

from . import bls, catalog


SWITCH = {'replace': '一键替换为 HFL 0.6.0', 'restore': '恢复 0.5.0 更新插件…'}


GRUB_MENU = 'grub-menu'
BOOT_CHOICES = {'prefer-hfl': 'HFL', 'prefer-stock': '原厂'}


STABILITY = {'mark-stable': '设为稳定版', 'rollback-stable': '回退到稳定版',
             'unpin-stable': '解除保护', 'boot-stock': '恢复原厂启动'}


@dataclass(frozen=True, slots=True)
class StableChoice:
    action: str
    running: str
    target: str
    kind: str
    change_default: bool
    kept: str = ''
    retired: str = ''
    parameter_change = None

    def __post_init__(self):
        for release in (self.running, self.target):
            catalog.number(release)
        for release in (self.kept, self.retired):
            if release != '':
                catalog.number(release)
        mark = self.action == 'mark-stable'
        remove = self.action == 'unpin-stable'
        stock = self.action == 'boot-stock'
        kinds = ('',) if remove else ('原厂',) if stock else ('HFL', 'HFL 0.6.0', 'HONOR 0.5.0')
        if (self.action not in STABILITY or type(self.change_default) is not bool or self.kind not in kinds
                or (mark or stock) and self.target != self.running
                or (remove and self.change_default) or (not mark and not remove and not self.change_default)
                or (self.kept or self.retired) and not mark
                or self.target in (self.kept, self.retired) or self.retired and self.kept in ('', self.retired)):
            raise ValueError('稳定版范围无效')

    def describe(self, step):
        if step != self.action:
            raise ValueError('稳定版确认范围变化')
        if step == 'unpin-stable':
            return '解除这版的保护？', (self.target + '\n\n从 HFL 的 DNF5 规则移除此版本和回退记录。'
                                    '以后更新可能清理它。不会立即删除内核、修补或更改默认项。')
        body = [] if step == 'mark-stable' else [f'运行中：{self.running}']
        body.append(f'下次默认：{self.target} · {self.kind}')
        if step == 'mark-stable':
            body.append('\n确认手选此项后，启动、睡眠和唤醒都正常。')
            body.append('用 DNF5 保留本版内核及模块。' +
                        ('同时更改 GRUB 默认项。' if self.change_default else '已是默认。'))
            if self.kept:
                body.append('继续保护：' + self.kept)
            if self.retired:
                body.append('解除保护：' + self.retired + '（以后可能被清理）')
            if self.kind == 'HFL 0.6.0':
                body.append('更新内核前仍须恢复 0.5.0，保留保护记录。')
            body.append('\n请勿同时更新软件。手动删除或绕过 DNF5 不受保护。')
        else:
            body.append('\n只改 GRUB 默认项。' + ('原厂项不加载睡眠修补，保留系统参数。' if step == 'boot-stock'
                                              else '使用当时核对过的内核与对应修补，不会重建或移植归档。'))
        body.append('不删除内核，不重启。异常时手选原厂项。')
        return STABILITY[step] + '？', '\n'.join(body)


@dataclass(frozen=True, slots=True)
class DefaultChoice:
    action: str
    running: str
    paused: bool
    parameter_change = None

    def __post_init__(self):
        if self.action not in BOOT_CHOICES or not bls.KERNEL.fullmatch(self.running) or type(self.paused) is not bool:
            raise ValueError('默认启动范围无效')

    def describe(self, step):
        if step != self.action:
            raise ValueError('默认启动方向不符')
        new = BOOT_CHOICES[step]
        old = '原厂' if new == 'HFL' else 'HFL'
        body = (f'{self.running}\n当前默认：{old} → {new}\n\n'
                '只改 GRUB 保存项。保留原厂、HFL 和 Rescue，不删除内核，不重启。')
        if new == 'HFL':
            body += '\n请确认你已手选 [HFL 0.6.0] 并测试唤醒。若启动异常，手选同版原厂项并改回原厂默认。'
        else:
            body += '\n下次默认不加载睡眠修补，仍可在 GRUB 手选 HFL。'
        body += '\n' + ('0.5.0 插件仍暂停。' if self.paused else '') + '不自动修补新内核。'
        return f'默认启动 {new}？', body


@dataclass(frozen=True, slots=True)
class MenuChoice:
    """Only the inverse of this verified policy can be approved, not an arbitrary setting."""
    running: str
    shown: bool
    seconds: int
    multiple: bool
    once: bool
    action = GRUB_MENU
    parameter_change = None

    def __post_init__(self):
        if (not bls.KERNEL.fullmatch(self.running) or type(self.seconds) is not int or not 1 <= self.seconds <= 9999
                or not all(type(flag) is bool for flag in (self.shown, self.multiple, self.once))):
            raise ValueError('GRUB 菜单设置范围无效')

    def describe(self, step):
        if step != self.action:
            raise ValueError('未知菜单设置')
        body = ('开启时显示菜单，等待 ' + str(self.seconds) + ' 秒。关闭后，正常启动时自动隐藏，开机连按 Esc 可调出。'
                '启动异常时 Fedora 仍可能显示菜单。')
        if self.multiple:
            body += '\n自动隐藏也会跳过其他操作系统的选择菜单。'
        if self.once:
            body += '\n下次启动已有单次显示安排，将予以保留。'
        body += '\n\n不改默认启动项或等待时间。替换或恢复修补前请先开启显示。'
        return 'GRUB 启动菜单', body


@dataclass(frozen=True, slots=True)
class Scope:
    action: str
    running: str
    target: str
    affected: tuple[str, ...]
    default_kind: str
    parameter_change: str | None
    menu_once: bool = False

    def __post_init__(self):
        if (type(self.menu_once) is not bool or (self.menu_once and
                (self.action != 'install' or self.running != self.target or self.default_kind != 'stock'
                 or self.affected != (self.running,)))):
            raise ValueError('单次启动菜单范围无效')
        if self.action in SWITCH:
            before = '0.5.0' if self.action == 'replace' else 'hfl'
            if (not bls.KERNEL.fullmatch(self.running) or self.target != self.running
                    or self.affected != (self.running,) or self.default_kind not in ('stock', before)
                    or self.parameter_change is not None):
                raise ValueError('替换范围无效')
            return
        if (self.action not in ('install', 'update', 'remove', 'uninstall', 'uninstall-all')
                or self.default_kind not in ('stock', 'hfl')
                or type(self.affected) is not tuple or len(set(self.affected)) != len(self.affected)
                or not all(bls.KERNEL.fullmatch(v) for v in (self.target, self.running, *self.affected))
                or (self.action != 'uninstall-all' and self.affected not in ((), (self.target,)))
                or (self.parameter_change is not None and not self.affected)
                or (self.parameter_change == 'add-iommu-pt' and self.action != 'install')
                or (self.parameter_change == 'revert-iommu-pt' and self.action not in ('uninstall', 'uninstall-all'))
                or self.parameter_change not in (None, 'add-iommu-pt', 'revert-iommu-pt')):
            raise ValueError('复核范围无效')

    @property
    def create(self):
        return self.action in ('install', 'update', 'replace')

    @property
    def default_release(self):
        return self.target if self.create else self.running

    @property
    def files(self):
        if self.action in SWITCH:
            return 3  # hook, BLS, new archive; old archive remains untouched
        return 2 * len(self.affected) + (2 if self.parameter_change else 0) + int(self.menu_once)

    @property
    def outcome(self):
        if self.action in SWITCH:
            return '暂停 0.5.0 插件，备份并替换同版菜单项。' if self.create else '还原原菜单项和 0.5.0 插件，撤下本次 HFL 归档。'
        if not self.affected:
            return '修补项已匹配，无需重复创建。' if self.create else '没有需要撤销的 HFL 文件对。'
        verb = '新增' if self.create else '撤销'
        return f'{verb} {len(self.affected)} 组启动项和归档，共涉及 {self.files} 个文件。'

    def describe(self, step):
        """Build one confirmation prompt from this scope, never from a public review."""
        if not self.affected or step not in (self.action, self.parameter_change) or step is None:
            raise ValueError('当前复核结果没有此确认步骤')
        if step in SWITCH:
            destination = 'HFL 0.6.0' if self.create else 'HONOR 0.5.0'
            selection = ('默认仍是原厂项，请手选修补项。' if self.default_kind == 'stock' else
                         f'原修补项是默认项，操作后默认将启动 {destination}。')
            action = '确认替换' if self.create else '确认恢复'
            detail = ('保留旧归档，可在「修补」页恢复。试用期间旧插件不再跟随内核更新。' if self.create else
                      '恢复旧插件后，内核更新可再次自动生成修补并切换默认项。')
            return (f'{action}为 {destination}？',
                    f'{self.target}\n{self.outcome}\n{detail}\n\n{selection}\n'
                    '不写 GRUB 环境或系统参数，不重启。启动、音频或唤醒异常时，请在 GRUB 手选同版原厂项。')
        parameter = step != self.action
        adding = self.parameter_change == 'add-iommu-pt'
        if parameter:
            title = '另行确认：补充 iommu=pt' if adding else '另行确认：撤销 iommu=pt'
            body = [self.outcome, '将修改以下两份配置：', '/etc/kernel/cmdline', '/etc/default/grub',
                    ('各添加一次。直通可能降低 DMA 隔离。' if adding else
                     '只撤销归属标记和内容均匹配的 HFL 新增参数。保留用户原有设置。'),
                    '取消则不修改任何文件。']
        else:
            title = '确认创建 HFL 修补项' if self.create else '确认撤销 HFL 修补项'
            body = [self.outcome]
            body.extend(f'{v} 的独立启动项\n/boot/{bls.archive_name(v)}' for v in self.affected)
            if self.parameter_change:
                verb = '补充' if adding else '撤销'
                body.append(f'下一步单独确认：在两份配置中{verb} iommu=pt。')
            else:
                body.append('不修改系统持久参数。')
            if self.create:
                body.append('ACPI 覆盖可能影响音频或唤醒。')
        if self.menu_once:
            body.append('将设置 GRUB 仅下次显示菜单 60 秒，请手选 [HFL 0.6.0]。之后恢复自动隐藏。')
        kind = '原厂' if self.default_kind == 'stock' else 'HFL'
        body.extend([f'保留默认：{self.default_release}（{kind}）。', '不删除内核、原厂项或 Rescue，不重启。'])
        return title, '\n'.join(body)
