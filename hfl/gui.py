"""Native, unprivileged dashboard for a live report and this boot’s sleep statistics."""
from datetime import datetime
import sys
from threading import Event, Thread, current_thread, main_thread
from time import monotonic

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gdk, Gio, GLib, Gtk

from . import bls, catalog, dashboard, live, repair, retention, review, verification
from .changes import BOOT_CHOICES, GRUB_MENU, STABILITY, SWITCH, DefaultChoice, MenuChoice, Scope, StableChoice
from .config import ROOT


APP_ID = 'io.github.zc1378273677_create.HFL'
UI = ROOT / 'ui'
CONFIRM_TIMEOUT = repair.PROMPT_TIMEOUT
TABS = (('overview', '概览', 'computer'), ('kernels', '内核', 'drive-harddisk'),
        ('scope', '修补', 'preferences-system'))
STATUS = {'pass': '通过', 'blocked': '待核对', 'not_checked': '未检查'}


def icon(name, size=18):
    return Gtk.Image(icon_name=name + '-symbolic', pixel_size=size, valign=Gtk.Align.CENTER)


def artwork(name):
    # Both the zipapp and source tree contain only these bundled illustrations.
    data = GLib.Bytes.new((UI / (name + '.svg')).read_bytes())
    try:
        return Gdk.Texture.new_from_bytes(data)
    except GLib.Error:
        # Keep diagnostics usable when the system SVG loader is unavailable.
        return None


def column(spacing=0):
    return Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=spacing)


def label(text, style):
    return Gtk.Label(label=text, xalign=0, wrap=style in ('headline', 'detail', 'title-1'), css_classes=[style])


def page(*items):
    body = column(18)
    body.set_margin_top(14)
    body.set_margin_bottom(24)
    body.set_margin_start(18)
    body.set_margin_end(18)
    for item in items:
        body.append(item)
    return Adw.Clamp(child=body, maximum_size=740, tightening_threshold=670)


def row(group, symbol, title, subtitle, tag='', tone='', *, details=()):
    kind = Adw.ExpanderRow if details else Adw.ActionRow
    item = kind(title=title, subtitle=subtitle, use_markup=False)
    item.add_css_class('hfl-row')
    image = icon(symbol)
    image.add_css_class('hfl-symbol')
    item.add_prefix(image)
    if tag:
        badge = label(tag, 'hfl-badge')
        badge.set_valign(Gtk.Align.CENTER)
        if tone:
            badge.add_css_class(tone)
        item.add_suffix(badge)
    for name, value in details:
        item.add_row(Adw.ActionRow(title=name, subtitle=value, use_markup=False))
    group.add(item)
    return item


def hero(window, report):
    trial = report['evidence']['hook'] == 'replaced'
    model = 'HONOR  /  ' + report['profile'] if report['profile'] else 'HONOR  /  Linux'
    banner = Gtk.Box(spacing=8, height_request=140, css_classes=['hfl-hero'])
    words = column(6)
    words.set_valign(Gtk.Align.CENTER)
    words.set_hexpand(True)
    words.set_margin_top(16)
    words.set_margin_bottom(16)
    words.append(label(model + ('   ·   新内核自动修补暂停' if trial else ''), 'eyebrow'))
    window.headline = label('', 'headline')
    window.suggestion = label('', 'detail')
    words.append(window.headline)
    words.append(window.suggestion)
    banner.append(words)
    banner.append(window.banner_picture)
    return banner


def sleep_card(sleep):
    if sleep.success == 0 and sleep.failed == 0:
        empty = Adw.PreferencesGroup()
        row(empty, 'weather-clear-night', '本次开机还没有睡眠记录', '唤醒后会在这里显示睡眠时长和设备恢复耗时。')
        return empty
    if sleep.success is None and sleep.failed is None:
        return None
    if sleep.seconds is None:
        group = Adw.PreferencesGroup()
        note = ('有失败记录，不能确认最近一次是否成功。' if sleep.failed else
                '缺少完整的睡眠记录，暂时无法计算时长。')
        row(group, 'weather-clear-night', '本次开机 · 挂起成功 / 失败', note, sleep.counts,
            'warning' if sleep.failed else '')
        return group
    metrics = Gtk.Grid(column_homogeneous=True, css_classes=['card', 'hfl-metrics'])
    for i, (symbol, title, value, hint) in enumerate((
        ('weather-clear-night', '最近睡眠', sleep.duration, '从内核进入挂起到退出的时间间隔，含过渡阶段'),
        ('object-select', '成功 / 失败', sleep.counts, '本次开机以来的挂起次数'),
        ('preferences-system-time', '设备恢复', sleep.resume, '仅设备恢复阶段，不是开盖至亮屏的总耗时'),
    )):
        cell = column(7)
        cell.set_tooltip_text(hint if value != '—' else '没有完整的本次睡眠记录')
        caption = Gtk.Box(spacing=6, halign=Gtk.Align.CENTER)
        glyph = icon(symbol, 16)
        glyph.add_css_class('accent')
        caption.append(glyph)
        caption.append(label(title, 'dim-label'))
        cell.append(caption)
        number = label(value, 'hfl-number')
        number.set_halign(Gtk.Align.CENTER)
        number.set_wrap(True)
        number.set_justify(Gtk.Justification.CENTER)
        cell.append(number)
        metrics.attach(cell, i, 0, 1, 1)
    return metrics


def diagnostics(group, report):
    evidence = report['evidence']
    log = evidence['log']
    version = report['target'].partition('-')[0]
    summary = f'内核 {version}' + (f"  ·  ACPI 错误 {log['acpi_errors']} 行" if log else '  ·  日志不完整')
    checks = {'machine': '机型', 'firmware': '固件', 'platform': '平台与引导', 'runtime': '启动特征',
              'kernel_capabilities': '运行内核'}
    pending = [name for key, name in checks.items() if report['checks'][key]['status'] != 'pass']
    health = '待核对：' + '、'.join(pending) if pending else '机型、固件、平台、启动特征和内核均通过'
    current, cmdline, grub = live.pt_counts(evidence)
    mode = 'Passthrough' if log and log['passthrough'] else '直通未确认'
    details = [('兼容性', health), ('内核更新插件', live.installed_hook(evidence)),
               ('IOMMU', f'{mode}  ·  iommu=pt 本次 {current}，持久参数 {cmdline}，GRUB {grub}')]
    if log:
        details.append(('启动日志', f"DSDT Rev {log['dsdt_oem_revision'] or '未知'}  ·  "
                        f"TDX 跳过 {log['tdx_skips']} 次  ·  GPIO 过滤 {len(log['ignored_pins'])} 项"))
    key = live.required_layout(report['environment'], update=True)
    if key and report['profile']:
        result = report['acpi_comparison'][report['profile']][key]
        if result['table_status'] != 'not_checked':
            total = result['expected']
            body = ('正文未完整读取' if result['table_status'] == 'incomplete' else
                    f"正文摘要 {result['sha256_matches']}/{total}")
            details.append(('ACPI 表匹配', f"长度 {result['size_matches']}/{total}  ·  "
                            f"日志表头 {result['journal']['matched']}/{total}  ·  {body}"))
    note = '未核验实际默认项和回退项。'
    if report['environment'] == 'override_050_like':
        note += 'HFL 和 0.5.0 的修补内容相同，不能仅凭运行特征区分版本。'
    details.append(('核对范围', note))
    return row(group, 'preferences-system-details', '诊断详情', summary, details=details)


def quick_action(window, report):
    """Keep the forward action prominent; put rollback only on the Repair page."""
    hook = report['evidence']['hook']
    action = {'0.5.0': 'replace', 'replaced': 'restore', 'absent': 'install'}.get(hook)
    if not action or report['profile'] != 'FRI-H56':
        return None
    if action == 'install' and 'HFL' in (report['evidence'].get('patches') or {}).get(report['target'], {}):
        return None
    button = Gtk.Button(label=SWITCH.get(action, '一键修补'), css_classes=['pill'], halign=Gtk.Align.CENTER)
    if action != 'restore':
        button.add_css_class('suggested-action')
    button.connect('clicked', window.start_quick, report, action)
    return button


def overview(window, report):
    window.metrics = Adw.Bin()
    group = Adw.PreferencesGroup()
    detail = '切换显示方式，不改默认项' if window.review.installed else '需使用已安装的 RPM 版进行设置'
    window.menu_row = row(group, 'view-list', '开机显示 GRUB 菜单', detail)
    button = window.menu_button = Gtk.Button(label='设置…', valign=Gtk.Align.CENTER, css_classes=['pill'])
    button.connect('clicked', window.start_quick, report, GRUB_MENU)
    window.menu_row.add_suffix(button)
    window.menu_row.set_activatable_widget(button)
    window.diagnostics = diagnostics(group, report)
    parts = [hero(window, report)]
    window.quick = None
    hook = report['evidence']['hook']
    if window.review.installed and ((hook == '0.5.0' and window.pins == ()) or
                                    (hook == 'absent' and report['environment'] == 'stock_candidate')):
        window.quick = quick_action(window, report)
        if window.quick:
            parts.append(window.quick)
    parts.extend([window.metrics, group])
    return page(*parts)


def matches(data):
    if not data:
        return '未知'
    return f'{sum(v is True for v in data.values())}/{len(data)} 匹配'


def inventory_tools(window):
    box = column(10)
    buttons = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, column_spacing=6, row_spacing=4,
                          halign=Gtk.Align.CENTER, min_children_per_line=1, max_children_per_line=2)
    copy = Gtk.Button(label='复制内核清单', css_classes=['pill'])
    copy.connect('clicked', window.copy_inventory)
    buttons.append(copy)
    if verification.available():
        buttons.append(Gtk.Button(label='核对启动文件…', action_name='win.verify', css_classes=['pill']))
    box.append(buttons)
    return box


def default_row(group, window, report, data):
    running = report['target']
    hook = report['evidence']['hook']
    current = data['versions'].get(running, {}) if data else {}
    if window.confirmed_default:
        text = f'已复核：{window.confirmed_default} · {running}'
    elif data and data['checked']:
        text = catalog.saved_text(data)
    else:
        text = '未核对。可授权读取 GRUB 保存项。'
    link = row(group, 'view-list', '默认启动项', text)
    if (window.review.installed and report['profile'] == 'FRI-H56' and hook in ('replaced', 'absent')
            and current.get('HFL') in ('matched', 'visible')):
        button = Gtk.Button(label='设置…', valign=Gtk.Align.CENTER, css_classes=['pill'])
        button.connect('clicked', window.choose_default, report)
        link.add_suffix(button)
        link.set_activatable_widget(button)
        return button


def kernel_page(window, report, data):
    evidence = report['evidence']
    retention = report['kernel_retention']
    static = report['kernel_static']
    summary = '同一内核可用原厂或修补项启动。只有正在运行的版本能判断本次是否加载。'
    if not report['profile']:
        summary = '机型未匹配，未执行能力检查。'
    elif not retention:
        summary = '安装清单不完整，保留范围未知。'
    group = Adw.PreferencesGroup(title='内核与睡眠修补', description=summary)
    items = {k['release']: k for k in (evidence['kernel'], *(evidence.get('other_kernels') or []))}
    expanded = {key for key, item in window.kernel_rows.items() if item.get_expanded()}
    window.kernel_rows = {}
    for version in (catalog.ordered(items) if data else items):
        item = items[version]
        running = version == report['target']
        policy = ('正在运行，请保留。' if running else '清单不完整，请保留。' if not retention else
                  '最近两个版本之一，建议保留作回退。' if version in retention['protected'] else
                  '尚未排除启动项引用，不建议删除。')
        text, badge, tone = catalog.kernel_status(report, data, version)
        details = []
        if window.pins and version in window.pins:
            text = ('稳定版' if version == window.pins[0] else '上一稳定版') + ' · ' + text
            policy = '有 DNF5 保留记录。不要手动删除，在「修补」中回退或解除保护。'
        if running and tone == 'success':
            details.append(('本次启动', '睡眠修补已加载。HFL、0.5.0 和 FAN01 内容相同，不能据此区分启动项。'))
        if data:
            details.extend(catalog.patch_details(data, version))
        check = STATUS[static[version]['status']]
        files = f"内核摘要 {matches(item.get('rpm_matches'))}  ·  启动文件副本 {matches(item.get('file_pairs'))}"
        details.extend([('保留建议', policy), ('内核静态检查 · ' + check, files)])
        item_row = row(group, 'computer' if running else 'drive-harddisk', version, text, badge, tone, details=details)
        window.kernel_rows[version] = item_row
        item_row.set_expanded(version in expanded)
        if not window.managed:
            for action in review.SELECT:
                if version not in review.targets(report, action):
                    continue
                caption = '检查更新条件' if action == 'update' else '检查撤销条件'
                link = Adw.ActionRow(title=caption, activatable=True)
                link.add_suffix(icon('go-next', 16))
                link.connect('activated', window.goto_review, action, version)
                item_row.add_row(link)
    widgets = [group]
    window.default_button = None
    if data:
        boot = Adw.PreferencesGroup()
        window.default_button = default_row(boot, window, report, data)
        if window.stable_buttons:
            link = row(boot, 'security-high', '稳定版与回退', '在「修补」中确认稳定版、回退或恢复原厂启动。')
            link.add_suffix(icon('go-next', 16))
            link.set_activatable(True)
            link.connect('activated', lambda *_: window.views.set_visible_child_name('scope'))
        widgets.extend([boot, inventory_tools(window)])
    return page(*widgets)


def stability_group(window, report, data):
    """Hints name releases, not menu IDs. The writer reconstructs everything."""
    pins = window.pins
    running = report['target']
    hook = report['evidence']['hook']
    buttons = window.stable_buttons
    group = Adw.PreferencesGroup(title='稳定版与回退')
    if pins is None:
        row(group, 'security-high', '保护记录待核实', '不能确认现有 DNF5 规则，先保留所有启动项。')
        return group
    current = data['versions'].get(running, {}) if data else {}
    patched = current.get('0.5.0' if hook == '0.5.0' else 'HFL') in ('visible', 'matched')
    if not pins and not patched:
        return None
    installed = window.review.installed
    group.set_description('最多保护两套确认过的内核和修补。回退只改默认项，无法开机时可在 GRUB 手选。'
                          if installed else '仅显示保留记录，设置和回退请打开已安装的 HFL。')

    def add(item, caption, action, release, style='pill'):
        if installed:
            button = Gtk.Button(label=caption, valign=Gtk.Align.CENTER, css_classes=style.split())
            button.connect('clicked', window.start_quick, report, action, release)
            item.add_suffix(button)
            buttons[action, release] = button

    if len(pins) == 2 and running not in pins:
        row(group, 'dialog-warning', '下一次内核升级可能受阻',
            '两套旧版加运行版已占用三个名额。确认新版本可用后再轮换；不要删除回退项。')
    if running not in pins and patched:
        window.candidate_row = row(group, 'computer', '当前内核 · ' + running, '等待本次睡眠检查')
        add(window.candidate_row, '设为稳定版…', 'mark-stable', running, 'pill')
    for index, release in enumerate(pins):
        present = data and release in data['versions']
        info = '正在运行' if release == running else '未运行'
        info = info + ' · 已记录，切换前复核文件' if present else '未在清单中确认，请保留现场'
        title = ('上一个稳定版' if index else '已确认稳定版') + ' · ' + release
        item = row(group, 'security-high', title, info)
        add(item, '解除保护…', 'unpin-stable', release, 'flat')
        if present:
            add(item, '默认启动此版…' if release == running else '回退到此版…', 'rollback-stable', release)
    item = row(group, 'drive-harddisk', '原厂启动', '默认启动当前内核的原厂项，不删修补或稳定版记录。')
    add(item, '恢复原厂启动…', 'boot-stock', running)
    return group


class ManagedPane:
    """The daily default and the provider of future repairs are separate choices."""
    def __init__(self, window, report, data, stable):
        self.release = report['target']
        self.trial = report['evidence']['hook'] == 'replaced'
        self.quick = quick_action(window, report)
        if self.trial:
            group = Adw.PreferencesGroup(title='只改默认项 · 不添加保护')
            self.default_button = default_row(group, window, report, data)
            title = '新内核自动修补已暂停'
            note = ('更新内核前，恢复同版 HONOR 0.5.0 启动项和插件，撤下试用项。修补内容相同，保留稳定版记录。'
                    '这不是回退内核。插件可为兼容的新内核创建修补项并设为默认。')
        else:
            group = Adw.PreferencesGroup(title='HONOR 0.5.0 · 已安装更新插件')
            row(group, 'drive-harddisk', '运行内核', self.release)
            row(group, 'software-update-available', '跟随内核更新', '只处理通过检查的新版本。')
            if data and data['checked']:
                row(group, 'security-high', '启动选择', catalog.saved_text(data))
            title = '试用新版'
            note = '替换会暂停 0.5.0 自动更新。若默认项是旧版，替换后将默认启动 HFL。'
        section = Adw.PreferencesGroup(title=title, description=note)
        if not window.review.installed:
            section.set_description(note + ' 操作需使用已安装的 RPM 版。')
        section.add(self.quick)
        parts = [stable] if stable else []
        parts.append(group)
        if self.trial or window.pins == ():
            parts.append(section)
        self.widget = page(*parts)


class ReviewPane:
    """Read-only choices; only the installed GUI can request an independent transaction."""
    def __init__(self):
        self.report = self.result = self.release = None
        self.installed = repair.available()
        self.operation = Adw.ComboRow(title='操作', model=Gtk.StringList.new(list(review.ACTIONS.values())))
        self.operation.add_prefix(icon('preferences-system'))
        self.target = Adw.ComboRow(title='目标内核', use_subtitle=True)
        self.target.add_prefix(icon('drive-harddisk'))
        self.fixed = Adw.ActionRow(use_markup=False)
        self.fixed.add_prefix(icon('computer'))
        choices = Adw.PreferencesGroup()
        for choice in (self.operation, self.target, self.fixed):
            choices.add(choice)
        self.findings = Adw.Bin()
        self.details = Gtk.Button(halign=Gtk.Align.CENTER, css_classes=['pill'])
        self.details.set_child(Adw.ButtonContent(icon_name='document-properties-symbolic', label='查看改动与回退'))
        self.authorize = Gtk.Button(halign=Gtk.Align.CENTER, css_classes=['pill', 'suggested-action'], sensitive=False)
        self.authorize.set_child(Adw.ButtonContent(icon_name='changes-prevent-symbolic', label='授权复核…'))
        controls = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, column_spacing=8, row_spacing=4,
                               halign=Gtk.Align.CENTER, min_children_per_line=1, max_children_per_line=2)
        controls.append(self.details)
        controls.append(self.authorize)
        note = ('授权后先核实实际文件。只有确认具体范围后才写入，系统参数需单独确认。' if self.installed else
                '便携程序和源码仅供预检。写入需要已安装的 HFL RPM 和系统授权。')
        choices.set_title('管理修补')
        self.stable = Adw.Bin(visible=False)
        self.widget = page(self.stable, choices, self.findings, controls, label(note, 'detail'))
        self.operation.connect('notify::selected', self.populate)
        self.target.connect('notify::selected', self.update)
        self.details.connect('clicked', self.show_details)

    def reset(self, report=None):
        self.report = report
        self.result = self.release = None
        self.authorize.set_sensitive(False)
        self.details.set_sensitive(False)
        self.findings.set_child(None)
        if report:
            self.populate()

    def populate(self, *_):
        if not self.report:
            return
        self.action = tuple(review.ACTIONS)[self.operation.get_selected()]
        select = self.action in review.SELECT
        self.fixed.set_visible(not select)
        self.target.set_visible(select)
        self.versions = review.targets(self.report, self.action)
        if select:
            labels = [v + ('  ·  正在运行' if v == self.report['target'] else '') for v in self.versions]
            prompt = '选择非运行版本' if self.action == 'remove' else '选择已安装的内核'
            placeholder = prompt if labels else '没有可选版本'
            self.target.set_sensitive(bool(labels))
            self.target.set_model(Gtk.StringList.new([placeholder, *labels]))
            self.target.set_selected(0)
        self.update()

    def select(self, action, release):
        if self.report and release in review.targets(self.report, action):
            self.operation.set_selected(tuple(review.ACTIONS).index(action))
            self.target.set_selected(self.versions.index(release) + 1)

    def update(self, *_):
        if not self.report:
            return
        index = self.target.get_selected()
        selected = self.versions[index - 1] if 0 < index <= len(self.versions) else None
        self.result = result = review.assess(self.report, self.action, selected)
        self.fixed.set_title('运行内核' if self.action == 'install' else '撤销范围')
        self.fixed.set_subtitle(result.target)
        group = Adw.PreferencesGroup()
        if result.blocked:
            row(group, 'changes-prevent', '当前不能执行', result.blocked[0], f'{len(result.blocked)} 项阻断',
                'warning', details=[(reason, '') for reason in result.blocked[1:]])
        row(group, 'dialog-information', '还需核实', result.pending[0], f'{len(result.pending)} 项待核',
            details=[(reason, '') for reason in result.pending[1:]])
        self.findings.set_child(group)
        self.release = selected if self.action in review.SELECT else self.report['target']
        self.details.set_sensitive(self.release is not None)
        self.authorize.set_sensitive(bool(self.installed and not result.blocked and self.release
                                           and self.report['kernel_retention']))

    def show_details(self, button):
        result = self.result
        if not result or not button.get_sensitive():
            return
        dialog = Adw.Dialog(title='改动与回退', content_width=590, content_height=550)
        toolbar = Adw.ToolbarView()
        toolbar.add_top_bar(Adw.HeaderBar())
        info = Adw.PreferencesGroup(title=review.ACTIONS[result.operation], description=result.target)
        if result.fixes:
            row(info, 'application-x-addon', '修补内容', result.fixes)
        row(info, 'document-properties', '启动文件', result.files)
        row(info, 'weather-clear-night', '唤醒参数', result.parameters)
        row(info, 'security-high', '回退与保留', result.recovery)
        row(info, 'changes-prevent', '确认规则', result.confirmation)
        note = '当前有阻断项，以下为操作说明。' if result.blocked else '引导链尚未核验，以下为操作说明。'
        warning = label(note + '本次没有修改任何文件。', 'detail')
        toolbar.set_content(Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, child=page(warning, info)))
        copy = Gtk.Button(label='复制预检结果', css_classes=['pill'], halign=Gtk.Align.CENTER)
        copy.set_margin_top(8)
        copy.set_margin_bottom(16)

        def copy_review(_):
            if self.result is result:
                dialog.get_clipboard().set(result.brief())
                copy.set_label('已复制预检结果')

        copy.connect('clicked', copy_review)
        toolbar.add_bottom_bar(copy)
        dialog.set_child(toolbar)
        dialog.present(button.get_root())


class Window(Adw.ApplicationWindow):
    def __init__(self, app, version, inspect_live):
        super().__init__(application=app, title='HFL · HONOR, Fix Linux!', icon_name=APP_ID,
                         default_width=790, default_height=580, width_request=380, height_request=360)
        self.inspect_live = inspect_live
        self.review = ReviewPane()
        self.review.authorize.connect('clicked', self.begin_repair)
        self.repairing = False
        self.menu_choice = None
        self.menu_once = False
        self.confirmed_default = None
        self.verification_toast = None
        self.kernel_rows = {}
        self.sleep = dashboard.Sleep()
        self.wake_timer = 0
        self.wake_bus = None
        self.connect('unrealize', self.stop_watching)
        self.connect('close-request', self.close_pending)
        self.managed = self.report = self.inventory = None
        self.verify_action = Gio.SimpleAction.new('verify', None)
        self.verify_action.set_enabled(False)
        self.verify_action.connect('activate', self.verify_inventory)
        self.add_action(self.verify_action)
        self.summary = None
        self.views = Adw.ViewStack()
        self.scrollers = []
        for key, title, symbol in TABS:
            scroller = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
            self.scrollers.append(scroller)
            self.views.add_titled_with_icon(scroller, key, title, symbol + '-symbolic')
        self.scrollers[2].set_child(self.review.widget)
        self.switcher = Adw.InlineViewSwitcher(stack=self.views, homogeneous=True,
                                               display_mode=Adw.InlineViewSwitcherDisplayMode.BOTH)
        header = Adw.HeaderBar(title_widget=self.switcher)
        brand = Gtk.Box(spacing=6)
        brand.append(Gtk.Image(paintable=artwork('hfl'), pixel_size=28))
        brand.append(label('HFL', 'hfl-brand'))
        header.pack_start(brand)
        self.reload_action = Gio.SimpleAction.new('reload', None)
        self.reload_action.connect('activate', self.refresh)
        self.add_action(self.reload_action)
        app.set_accels_for_action('win.reload', ['<Control>r', 'F5'])
        header.pack_end(Gtk.Button(icon_name='view-refresh-symbolic', tooltip_text='重新检测 (Ctrl+R)',
                                   action_name='win.reload'))
        compare = Gtk.Button(icon_name='view-dual-symbolic', tooltip_text='版本对比 · 0.5.0 → 0.6.0')
        compare.connect('clicked', self.compare_versions)
        header.pack_end(compare)
        self.banner_picture = Adw.Clamp(child=Gtk.Picture(paintable=artwork('laptop')),
                                        maximum_size=214, tightening_threshold=214)
        mode = Adw.InlineViewSwitcherDisplayMode
        for width, style in [(630, mode.LABELS), (450, mode.ICONS)]:
            limit = Adw.Breakpoint.new(Adw.BreakpointCondition.parse(f'max-width: {width}sp'))
            limit.add_setter(brand, 'visible', False)
            limit.add_setter(self.banner_picture, 'visible', False)
            limit.add_setter(self.switcher, 'display-mode', style)
            self.add_breakpoint(limit)

        self.toasts = Adw.ToastOverlay()
        self.content = Gtk.Stack()
        self.content.add_named(self.views, 'report')
        progress = Adw.StatusPage(title='正在检测', description='正在读取本次启动信息并核对本地内核文件。')
        progress.set_paintable(Adw.SpinnerPaintable.new(self))
        self.content.add_named(progress, 'loading')
        retry = Gtk.Button(label='重试', action_name='win.reload', halign=Gtk.Align.CENTER, css_classes=['pill'])
        self.content.add_named(Adw.StatusPage(title='无法完成检测', icon_name='dialog-warning-symbolic',
                                             description='请检查读取权限和机型配置。不需要提权。', child=retry), 'error')
        footer = Gtk.Box(spacing=8, css_classes=['hfl-footer'])
        footer.append(label(f'HFL  {version}' if self.review.installed else '只读诊断', 'dim-label'))
        self.timestamp = label('', 'dim-label')
        self.timestamp.set_hexpand(True)
        footer.append(self.timestamp)
        self.copy = Gtk.Button(tooltip_text='仅复制脱敏的中文诊断摘要', css_classes=['flat'])
        self.copy.set_child(Adw.ButtonContent(icon_name='edit-copy-symbolic', label='复制摘要'))
        self.copy.connect('clicked', self.copy_summary)
        footer.append(self.copy)
        toolbar = Adw.ToolbarView(content=self.content)
        toolbar.add_top_bar(header)
        toolbar.add_bottom_bar(footer)
        self.toasts.set_child(toolbar)
        self.set_content(self.toasts)
        Gio.bus_get(Gio.BusType.SYSTEM, None, self.watch_sleep)

    def watch_sleep(self, source, result):
        # Subscribe only for the lifetime of this window. No inhibitors, polling
        # or login1 control calls. Opening and manual refresh also work offline.
        try:
            bus = Gio.bus_get_finish(result)
        except GLib.Error:
            return
        if self.get_application() and self.get_realized():
            self.wake_bus = bus
            self.wake_id = bus.signal_subscribe(
                'org.freedesktop.login1', 'org.freedesktop.login1.Manager', 'PrepareForSleep',
                '/org/freedesktop/login1', None, Gio.DBusSignalFlags.NONE, self.on_sleep)

    def stop_watching(self, *_):
        if self.wake_bus is not None:
            self.wake_bus.signal_unsubscribe(self.wake_id)
            self.wake_bus = None
        if self.wake_timer:
            GLib.source_remove(self.wake_timer)
            self.wake_timer = 0

    def on_sleep(self, bus, sender, path, interface, signal, args):
        if args.get_type_string() == '(b)' and not args.unpack()[0] and not self.wake_timer:
            # Let journald ingest the exit marker. Don't replace the current
            # report, lose selections, dismiss a dialog or start a repair.
            self.wake_timer = GLib.timeout_add(1200, self.after_wake)

    def after_wake(self):
        self.wake_timer = 0
        report = self.report
        if report is not None:
            def read_sleep():
                GLib.idle_add(self.show_sleep, report, dashboard.observe())
            Thread(target=read_sleep, daemon=True).start()
        return GLib.SOURCE_REMOVE

    def show_sleep(self, report, sleep):
        if report is self.report and self.get_application():
            self.sleep = sleep
            card = sleep_card(sleep)
            self.metrics.set_child(card)
            self.metrics.set_visible(card is not None)
            self.update_stability()
            self.update_advice()
        return GLib.SOURCE_REMOVE

    def update_stability(self):
        if not self.candidate_row:
            return
        running = self.report['target']
        problem = ''
        if self.sleep.failed:
            problem = '本次挂起有失败记录。建议先回退。' if self.pins else '本次挂起有失败记录，暂不设为稳定版。'
        elif (self.report['environment'] != 'override_050_like'
              or self.report['checks']['runtime']['status'] != 'pass'):
            problem = '请先手选同版修补项启动，核实睡眠修补已加载。'
        elif not self.sleep.success or self.sleep.failed is None:
            problem = '请先确认本次启动后至少成功睡眠并唤醒一次。'
        self.candidate_row.set_subtitle(problem or '确认启动、唤醒正常后，设为默认并保护内核及模块。')
        for (action, release), button in self.stable_buttons.items():
            if action == 'mark-stable':
                button.set_sensitive(not problem)
            highlight = (action == 'mark-stable' and not problem or
                         action == 'rollback-stable' and problem and release != running and release == self.pins[0])
            if highlight:
                button.add_css_class('suggested-action')
            else:
                button.remove_css_class('suggested-action')

    def update_advice(self):
        title, detail = dashboard.guidance(self.report, self.sleep, self.inventory, pins=self.pins)
        self.headline.set_text(title)
        self.suggestion.set_text(detail)

    def compare_versions(self, *_):
        from .compare_gui import CompareWindow
        app = self.get_application()
        win = next((w for w in app.get_windows() if isinstance(w, CompareWindow)), None)
        if win is None:
            win = CompareWindow(app)
            win.set_transient_for(self)
        win.present()

    def close_pending(self, *_):
        if not self.repairing:
            return False
        if alert := self.get_visible_dialog():
            alert.close()
        else:
            self.toasts.add_toast(Adw.Toast.new('请等待复核结束，或在授权窗口取消'))
        return True

    def start_quick(self, button, report, action, target=None):
        if (self.repairing or self.get_visible_dialog() or not self.reload_action.get_enabled()
                or self.report is not report or not self.get_visible() or not self.get_application()):
            return
        if not self.review.installed or not repair.available():
            alert = Adw.AlertDialog(heading='请打开已安装的 HFL', body=(
                '请安装 Fedora 45 的 HFL RPM，从应用菜单打开「HFL 睡眠修复」。'
                '源码和便携程序不能写入。已安装时请检查授权组件。'))
            alert.add_response('ok', '知道了')
            alert.present(self)
            return
        running = report['target']
        if action == 'install':
            self.review.operation.set_selected(0)
            if not self.review.authorize.get_sensitive():
                self.views.set_visible_child_name('scope')
                return
        self.start_worker(action, running, target if target is not None else running)

    def choose_default(self, button, report):
        if (self.report is not report or self.repairing or self.get_visible_dialog()
                or not self.reload_action.get_enabled()):
            return
        alert = Adw.AlertDialog(heading='日常默认启动哪一项？', body=(
            f"{report['target']}\n\n先在概览开启 GRUB 菜单显示。改用 HFL 前，请手选它启动并成功测试睡眠。"
            '系统授权后核对当前默认项，已有相同设置就不写入。\n\n'
            '只设置本版。新内核可能改变默认项，不会自动继承修补。'))
        alert.add_response('cancel', '取消')
        alert.add_response('prefer-stock', '原厂…')
        alert.add_response('prefer-hfl', 'HFL…')
        alert.set_default_response('cancel')
        alert.set_close_response('cancel')

        def answer(_, action):
            if action in BOOT_CHOICES:
                GLib.idle_add(self.start_quick, button, report, action)

        alert.connect('response', answer)
        alert.present(self)

    def begin_repair(self, button):
        pane = self.review
        result = pane.result
        if (self.repairing or self.managed or self.get_visible_dialog() or not button.get_sensitive()
                or not self.reload_action.get_enabled() or not result or result.blocked or not pane.release
                or self.report is not pane.report or not repair.available()):
            return
        action, running, target = result.operation, self.report['target'], pane.release
        alert = Adw.AlertDialog(heading='授权复核：' + review.ACTIONS[action], body=(
            f'{result.target}\n\n将用管理员权限核实原厂表、内核、默认项与回退文件。'
            '如有改动，必须再确认实际文件；涉及 iommu=pt 时另行确认。\n\n'
            '修补可能影响启动、音频与唤醒。请确认你能在 GRUB 手选原厂项。不会切换默认项或重启。'))
        alert.add_response('cancel', '取消')
        alert.add_response('verify', '请求系统授权')
        alert.set_default_response('cancel')
        alert.set_close_response('cancel')

        def answer(_, response):
            if (response != 'verify' or self.repairing or pane.result is not result or self.managed
                    or not self.get_application() or not self.get_visible() or not button.get_sensitive()):
                return
            self.start_worker(action, running, target)

        alert.connect('response', answer)
        alert.present(self)

    def start_worker(self, action, running, target):
        self.repairing = True
        self.reload_action.set_enabled(False)
        self.verify_action.set_enabled(False)
        self.switcher.set_sensitive(False)
        self.views.set_sensitive(False)
        self.copy.set_sensitive(False)
        self.menu_choice = None
        self.menu_once = False
        text = '正在授权读取 GRUB 菜单设置…' if action == GRUB_MENU else '正在等待授权并核对启动文件…'
        self.repair_progress = Adw.Toast.new(text)
        self.repair_progress.set_timeout(0)
        self.toasts.add_toast(self.repair_progress)
        Thread(target=self.repair_worker, args=(action, running, target)).start()

    def repair_worker(self, action, running, target):
        try:
            status = repair.request(action, running, target, self.confirm_change)
        except Exception:
            status = 'failed'
        GLib.idle_add(self.finish_repair, action, target, status)

    def finish_repair(self, action, target, status):
        self.repairing = False
        self.repair_progress.dismiss()
        if not self.get_application():
            return GLib.SOURCE_REMOVE
        self.reload_action.set_enabled(True)
        self.views.set_sensitive(True)
        self.switcher.set_sensitive(True)
        self.copy.set_sensitive(True)
        self.verify_action.set_enabled(bool(self.inventory and verification.available()))
        heading = {'applied': '修补文件已更新', 'unchanged': '无需改动', 'cancelled': '操作已取消',
                   'failed': '需核实现场'}.get(status, '未执行修补')
        message = repair.MESSAGES[status]
        checked_default = action in BOOT_CHOICES and status in ('applied', 'unchanged')
        if action in BOOT_CHOICES and not checked_default and status not in ('cancelled', 'denied'):
            self.confirmed_default = None
            self.render_inventory(catalog.from_live(self.report))
        if action in STABILITY and status in ('applied', 'unchanged'):
            if status == 'unchanged':
                heading = '已核实稳定版与默认项' if action == 'mark-stable' else '已经是默认启动项'
                message = target + '\n设置相同，没有重复写入。'
            else:
                heading, text = {
                    'mark-stable': ('已设为稳定版', '已设为默认，并写入内核和模块的 DNF5 保留规则。'),
                    'unpin-stable': ('已解除保护', '已移除该版保留规则和回退记录。未删除内核，未改默认项。'),
                    'rollback-stable': ('下次默认启动稳定版', '已核实修补与记录一致，本次运行不变。'),
                    'boot-stock': ('下次默认启动原厂项', '保留原有修补和稳定版记录，本次运行不变。'),
                }[action]
                message = target + '\n' + text + '不会自动重启。'
                if action == 'mark-stable' and self.report['evidence']['hook'] == 'replaced':
                    message += '\n\n更新内核前，仍须在「修补」恢复 0.5.0 更新插件。'
        elif checked_default:
            name = self.confirmed_default = BOOT_CHOICES[action]
            heading = f'{name} 已是默认启动项' if status == 'unchanged' else f'已将 {name} 设为默认'
            message = (f'{target}\n' + ('原设置已匹配，没有写入。' if status == 'unchanged' else '下次启动生效，本次运行不变。')
                       + '只针对本版，不会自动修补新内核。\n\n可在 GRUB 手选同版原厂项。')
            data = self.inventory
            if data and data['checked']:
                data = data | {'saved': {'release': target, 'kind': 'HFL' if name == 'HFL' else 'stock'}}
            self.render_inventory(data)
        elif action == GRUB_MENU:
            choice = self.menu_choice
            if status in ('applied', 'cancelled') and choice is not None:
                shown = not choice.shown if status == 'applied' else choice.shown
                self.menu_row.set_subtitle(f'显示菜单 · 等待 {choice.seconds} 秒' if shown else
                                           '自动隐藏 · 开机连按 Esc 调出，恢复修补前请开启显示。')
                if status == 'cancelled':
                    return GLib.SOURCE_REMOVE
                heading = '已开启菜单显示' if shown else '已设为自动隐藏'
                message = (f'下次开机显示 GRUB 菜单，等待 {choice.seconds} 秒。' if shown else
                           '正常启动后自动隐藏。开机连按 Esc 可调出菜单。要恢复旧修补，请先在这里开启显示。')
                if choice.once:
                    message += '\n已保留原有的单次菜单显示安排。'
                message += '\n未改默认启动项、内核参数或修补文件，不会自动重启。'
            elif status not in ('cancelled', 'failed'):
                heading = '未更改 GRUB 菜单'
            elif status == 'failed':
                self.menu_row.set_subtitle('设置状态待核实，请先检查引导配置。')
        elif status == 'applied':
            if action == 'replace':
                heading = '已替换为 HFL 0.6.0'
                message = (f'{target} 的启动项已更新，原 GRUB 选择 ID 不变。旧插件已暂停。\n\n'
                           '当前运行状态不会立即改变。手动重启后，在 GRUB 选择 [HFL 0.6.0] 试用。'
                           '如有异常，选择同版原厂项，到「修补」页点「一键恢复 HONOR 0.5.0」。')
            elif action == 'restore':
                heading = '已恢复 HONOR 0.5.0'
                message = '0.5.0 启动项和更新插件已恢复。保留 GRUB 选择 ID，未改原厂项或系统参数，不自动重启。'
            elif action == 'install' and self.menu_once:
                heading = '已创建修补项，等待试启动'
                message = (f'请手动重启。下次 GRUB 菜单会显示 60 秒，选择 {target} 的{bls.TITLE} 项。\n\n'
                           '不选择仍启动原厂项。之后恢复自动隐藏，开机连按 Esc 可再次选择。未切换默认项。')
            elif action in ('install', 'update'):
                message += (f'\n\n如需试用，请手动在 GRUB 选择 {target} 的{bls.TITLE} 项。'
                            '出现异常时手选同版原厂项。生成文件不代表已经生效。')
            else:
                heading = '已撤销修补'
                message += '\n\n保留了内核、原厂项和 Rescue。'
        alert = Adw.AlertDialog(heading=heading, body=message)
        refresh = not checked_default and action != GRUB_MENU and status in ('applied', 'failed', 'unchanged')
        alert.add_response('ok', '刷新清单' if refresh else '知道了')
        alert.set_close_response('ok')
        if refresh:
            alert.connect('response', lambda *_: GLib.idle_add(self.refresh))
        elif status == 'grub_menu':
            alert.add_response('settings', '菜单设置…')
            alert.connect('response', lambda _, answer: GLib.idle_add(self.open_menu_after_dialog)
                          if answer == 'settings' else None)
        alert.present(self)
        return GLib.SOURCE_REMOVE

    def open_menu_after_dialog(self):
        if self.report and self.get_visible() and not self.get_visible_dialog():
            self.menu_button.emit('clicked')
        return GLib.SOURCE_REMOVE

    def confirm_change(self, step, scope):
        """Worker callback for a separately verified scope, never the public review.

        This only answers a question; it cannot obtain privileges or submit a plan.
        GTK stays on the main thread and a lost requester cannot reuse the answer.
        """
        if current_thread() is main_thread() or type(scope) not in (Scope, MenuChoice, DefaultChoice, StableChoice):
            return False
        title, body = scope.describe(step)
        deadline = monotonic() + CONFIRM_TIMEOUT
        finished = Event()
        cancel = Gio.Cancellable()
        accepted = False

        def complete(alert, result):
            nonlocal accepted
            try:
                answer = alert.choose_finish(result)
                accepted = (answer == 'approve' and alert.get_response_enabled('approve')
                            and self.get_visible() and self.get_application() is not None)
            except GLib.Error:
                accepted = False
            finally:
                finished.set()

        def present():
            if (monotonic() >= deadline or not self.get_visible() or not self.get_application()
                    or self.get_visible_dialog()):
                finished.set()
                return GLib.SOURCE_REMOVE
            if self.repairing:
                self.repair_progress.dismiss()
            alert = Adw.AlertDialog(heading=title, body=body, heading_use_markup=False,
                                    body_use_markup=False, prefer_wide_layout=True)
            alert.add_response('cancel', '取消')
            if step == 'install':
                self.menu_once = scope.menu_once
            if step == GRUB_MENU:
                self.menu_choice = scope
                setting = Adw.SwitchRow(title='开机显示 GRUB 菜单', active=scope.shown)
                group = Adw.PreferencesGroup()
                group.add(setting)
                alert.set_extra_child(group)
                caption = '设为自动隐藏' if scope.shown else '开启显示'
            elif step in STABILITY:
                caption = STABILITY[step]
            elif step in BOOT_CHOICES:
                caption = '设为默认：' + BOOT_CHOICES[step]
            elif step != scope.action:
                caption = '添加参数并创建' if scope.create else '撤销参数与修补'
            elif scope.parameter_change:
                caption = '继续核对参数'
            else:
                caption = {'replace': '确认替换', 'restore': '确认恢复'}.get(step, '确认创建' if scope.create else '确认撤销')
            alert.add_response('approve', caption)
            if step == GRUB_MENU:
                def sync(row, *_):
                    alert.set_response_enabled('approve', row.get_active() != scope.shown)
                    row.set_subtitle('显示菜单' if row.get_active() else '自动隐藏')
                setting.connect('notify::active', sync)
                sync(setting)
                alert.set_response_appearance('approve', Adw.ResponseAppearance.SUGGESTED)
            elif step == 'mark-stable' and not scope.retired:
                alert.set_response_appearance('approve', Adw.ResponseAppearance.SUGGESTED)
            elif step in STABILITY or step in BOOT_CHOICES or not scope.create or step in SWITCH:
                alert.set_response_appearance('approve', Adw.ResponseAppearance.DESTRUCTIVE)
            alert.set_default_response('cancel')
            alert.set_close_response('cancel')
            alert.choose(self, cancel, complete)
            return GLib.SOURCE_REMOVE

        GLib.idle_add(present)
        if not finished.wait(CONFIRM_TIMEOUT):
            GLib.idle_add(cancel.cancel)
            return False
        return accepted and monotonic() < deadline

    def render_inventory(self, data):
        self.inventory = data
        hook = self.report['evidence']['hook']
        self.stable_buttons = {}
        self.candidate_row = None
        supported = self.report['profile'] == 'FRI-H56'
        stable = stability_group(self, self.report, data) if supported and hook in ('absent', 'replaced', '0.5.0') else None
        if supported and (hook == 'replaced' or (data and hook == '0.5.0')):
            self.managed = ManagedPane(self, self.report, data, stable)
        else:
            self.review.stable.set_child(stable)
            self.review.stable.set_visible(stable is not None)
            self.review.reset(self.report)
        self.scrollers[1].set_child(kernel_page(self, self.report, data))
        self.scrollers[2].set_child(self.managed.widget if self.managed else self.review.widget)
        self.verify_action.set_enabled(bool(data and verification.available()))
        self.update_stability()

    def copy_inventory(self, *_):
        if self.inventory:
            self.get_clipboard().set(catalog.brief(self.inventory))
            self.toasts.add_toast(Adw.Toast.new('已复制内核清单'))

    def verify_inventory(self, *_):
        if not self.inventory or self.get_visible_dialog() or not self.verify_action.get_enabled():
            return
        report = self.report
        alert = Adw.AlertDialog(heading='只读核对启动文件？', body=(
            '使用系统授权读取各版内核的启动项、对应归档和 GRUB 保存项。只返回版本与核对结果。'
            '不读取 ACPI 表，不改文件或默认项。'))
        alert.add_response('cancel', '取消')
        alert.add_response('verify', '授权核对')
        alert.set_default_response('cancel')
        alert.set_close_response('cancel')

        def answer(_, response):
            if response != 'verify' or report is not self.report or not self.get_application():
                return
            self.verify_action.set_enabled(False)
            self.reload_action.set_enabled(False)
            self.verification_toast = Adw.Toast.new('正在核对启动文件…')
            self.verification_toast.set_timeout(0)
            self.toasts.add_toast(self.verification_toast)
            Thread(target=self.verify_worker, args=(report,), daemon=True).start()

        alert.connect('response', answer)
        alert.present(self)

    def verify_worker(self, report):
        data = catalog.from_live(report)
        try:
            data = verification.request(data)
            message = None
        except verification.Unavailable as exc:
            message = str(exc)
        GLib.idle_add(self.show_inventory, report, data, message)

    def show_inventory(self, report, data, message):
        if report is self.report and self.get_application():
            self.verification_toast.dismiss()
            self.verification_toast = None
            self.confirmed_default = None
            self.render_inventory(data)
            self.update_advice()
            self.reload_action.set_enabled(True)
            if message:
                self.toasts.add_toast(Adw.Toast.new(message))
        return GLib.SOURCE_REMOVE

    def goto_review(self, row, action, release):
        if self.managed:
            return
        self.review.select(action, release)
        self.scrollers[2].get_vadjustment().set_value(0)
        self.views.set_visible_child_name('scope')

    def copy_summary(self, button):
        if self.summary:
            self.get_clipboard().set(self.summary)
            self.toasts.add_toast(Adw.Toast.new('已复制脱敏摘要'))

    def refresh(self, action=None, parameter=None):
        if not self.reload_action.get_enabled():
            return
        self.reload_action.set_enabled(False)
        if dialog := self.get_visible_dialog():
            dialog.force_close()
        self.review.reset()
        self.confirmed_default = None
        self.verify_action.set_enabled(False)
        self.managed = self.report = self.inventory = None
        self.copy.set_sensitive(False)
        self.switcher.set_sensitive(False)
        self.summary = None
        self.timestamp.set_label('')
        self.content.set_visible_child_name('loading')
        Thread(target=self.collect, daemon=True).start()

    def collect(self):
        # All GTK operations, including delivery after a window close, stay on the main thread.
        try:
            report = self.inspect_live()
        except Exception:
            # Do not expose paths, command arguments or raw probe failures on the desktop.
            report = None
        sleep = dashboard.observe() if report else dashboard.Sleep()
        pins = retention.observe() if report and self.review.installed else ()
        GLib.idle_add(self.finish, report, sleep, pins)

    def finish(self, report, sleep, pins):
        self.pins = pins
        if not self.get_application():
            return GLib.SOURCE_REMOVE
        self.reload_action.set_enabled(True)
        if report is None:
            self.content.set_visible_child_name('error')
            return GLib.SOURCE_REMOVE
        self.summary = live.brief(report)
        if self.banner_picture.get_parent():
            self.banner_picture.get_parent().remove(self.banner_picture)
        self.report = report
        self.scrollers[0].set_child(overview(self, report))
        self.render_inventory(catalog.from_live(report))
        self.show_sleep(report, sleep)
        for scroller in self.scrollers:
            scroller.get_vadjustment().set_value(0)
        self.timestamp.set_label(datetime.now().strftime('·  检测于 %H:%M'))
        self.copy.set_sensitive(True)
        self.switcher.set_sensitive(True)
        self.content.set_visible_child_name('report')
        return GLib.SOURCE_REMOVE


def run(version, inspect_live, mode=None, *, view=None):
    display = Gdk.Display.get_default()
    if not display or not hasattr(Adw, 'InlineViewSwitcher'):
        print('HFL：需要可用的图形会话和 libadwaita 1.7+。可改用 hfl inspect --live --brief。', file=sys.stderr)
        return 2
    app = Adw.Application(application_id=APP_ID + ('.' + view if view else ''))
    if mode:
        scheme = Adw.ColorScheme.FORCE_DARK if mode == 'dark' else Adw.ColorScheme.FORCE_LIGHT
        Adw.StyleManager.get_default().set_color_scheme(scheme)

    def activate(application):
        if application.get_active_window():
            application.get_active_window().present()
            return
        if view:
            from .compare_gui import CompareWindow
            CompareWindow(application, builder=view == 'build').present()
            return
        win = Window(application, version, inspect_live)
        win.present()
        win.refresh()

    css = Gtk.CssProvider()
    css.load_from_string((UI / 'style.css').read_text(encoding='utf-8'))
    Gtk.StyleContext.add_provider_for_display(display, css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    app.connect('activate', activate)
    return app.run(['hfl'])
