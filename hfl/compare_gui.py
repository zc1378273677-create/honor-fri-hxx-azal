"""Offline GTK release comparison. Only a source checkout can invoke its own RPM build."""
from pathlib import Path
import subprocess
from threading import Thread

from gi.repository import Pango

from . import __version__, comparison
from .gui import APP_ID, Adw, GLib, Gtk, artwork, column, icon, label, page


def differences(data):
    entry = data['bls']
    grid = Gtk.Grid(column_spacing=14, css_classes=['card', 'hfl-table'])
    rows = [('项目', 'HONOR ' + data['baseline'], 'HFL ' + data['version']),
            ('菜单后缀', *entry['title_suffix']),
            ('早期归档', *entry['early_archive']),
            ('缺 iommu=pt', '拒绝生成', '新装另行确认'),
            ('内核更新', 'kernel-install 插件自动处理', '不接管新内核，可恢复旧插件'),
            ('移除内核', '按条件清理本版修补文件', '不自动清理修补文件'),
            ('默认启动', '满足条件时切到修补项', '可确认稳定版、跨版回退或选原厂')]
    columns = Gtk.SizeGroup(mode=Gtk.SizeGroupMode.HORIZONTAL)
    for i, values in enumerate(rows):
        if i:
            grid.attach(Gtk.Separator(), 0, i * 2 - 1, 3, 1)
        for j, text in enumerate(values):
            item = Gtk.Label(label=text, xalign=0, hexpand=j > 0, wrap=True, max_width_chars=34,
                             wrap_mode=Pango.WrapMode.WORD_CHAR,
                             css_classes=['hfl-cell', 'heading' if not i or not j else 'body'])
            if j == 2 and not i:
                item.add_css_class('accent')
            if j:
                columns.add_widget(item)
            grid.attach(item, j, i * 2, 1, 1)
    return grid


def result_page(data):
    payload = data['payload']
    cpio = payload['cpio']
    banner = Gtk.Box(spacing=18, css_classes=['hfl-hero', 'hfl-comparison'])
    check = icon('object-select', 27)
    check.add_css_class('hfl-match')
    banner.append(check)
    text = column(6)
    text.append(label(f"{data['profile']}    /    {data['baseline']}  →  {data['version']}", 'eyebrow'))
    text.append(label('ACPI 归档完全相同', 'headline'))
    text.append(label(f"{data['stock_tables']} 张原厂表  ·  {cpio['size']:,} 字节  ·  0 字节差异", 'detail'))
    banner.append(text)
    content = column(6)
    content.append(label('保留的修补', 'title-3'))
    content.append(label(f"DSDT Rev 4（{payload['dsdt']['size']:,} 字节）修正 SCMD / AZAL，"
                         f"FRIFAN01（{payload['fan']['size']} 字节）提供只读风扇转速。", 'detail'))
    content.append(label('原厂项已有 iommu=pt 时，两版参数完全相同：保留直通、过滤 GPIO 18 唤醒、跳过 TDX 初始化。', 'detail'))
    note = column(5)
    note.append(label(f"启动项样本：{data['bls']['target']}。只改变标题和归档路径，未写入本机。", 'detail'))
    note.append(label('便携程序只读。写入需要安装 HFL RPM、系统授权和单独确认。', 'detail'))
    details = Gtk.Expander(label='查看两版相同的 SHA-256')
    hashes = column(8)
    for title, key in [('早期 CPIO', 'cpio'), ('DSDT', 'dsdt'), ('FRIFAN01', 'fan')]:
        hashes.append(Gtk.Label(label=title, xalign=0, css_classes=['heading']))
        hashes.append(Gtk.Label(label=payload[key]['sha256'], xalign=0, selectable=True, wrap=True,
                                wrap_mode=Pango.WrapMode.WORD_CHAR, css_classes=['monospace']))
    details.set_child(hashes)
    note.append(details)
    return page(banner, content, differences(data), note)


class CompareWindow(Adw.ApplicationWindow):
    def __init__(self, app, *, builder=False):
        super().__init__(application=app, title='HFL · 版本对比', icon_name=APP_ID,
                         default_width=820, default_height=736, width_request=360, height_request=360)
        self.builder = builder
        self.report = None
        self.busy = False
        self.content = Adw.Bin()
        self.toolbar = Adw.ToolbarView(content=self.content)
        title = '构建与对比' if builder else '版本对比'
        header = Adw.HeaderBar(title_widget=Adw.WindowTitle(title=title))
        brand = Gtk.Box(spacing=7)
        brand.append(Gtk.Image(paintable=artwork('hfl'), pixel_size=26))
        brand.append(label('HFL', 'hfl-brand'))
        header.pack_start(brand)
        self.toolbar.add_top_bar(header)
        self.bottom = Gtk.Box(spacing=10, css_classes=['hfl-footer'])
        self.message = Gtk.Label(xalign=0, wrap=True, hexpand=True, css_classes=['dim-label'])
        self.bottom.append(self.message)
        self.copy = Gtk.Button(label='复制对比', css_classes=['pill'], valign=Gtk.Align.CENTER)
        self.copy.connect('clicked', self.copy_result)
        self.bottom.append(self.copy)
        self.rebuild = Gtk.Button(label='离线重建…', css_classes=['suggested-action', 'pill'], valign=Gtk.Align.CENTER,
                                 tooltip_text='选择原厂 .dat 目录，在内存中重建 0.6.0 并核对旧版摘要')
        self.rebuild.connect('clicked', self.choose)
        self.bottom.append(self.rebuild)
        self.bottom.set_visible(False)
        self.toolbar.add_bottom_bar(self.bottom)
        self.toasts = Adw.ToastOverlay(child=self.toolbar)
        self.set_content(self.toasts)
        self.connect('close-request', lambda *_: self.busy)
        if builder:
            self.ready()
        else:
            try:
                self.show_result(comparison.load())
            except (OSError, KeyError, ValueError, TypeError):
                self.content.set_child(Adw.StatusPage(title='没有匹配版本的构建结果',
                                       description='请使用已构建的 HFL，或从项目源码构建。'))

    def ready(self, failed=False):
        status = Adw.StatusPage(title='构建未完成' if failed else f'构建 HFL {__version__}',
                                description=('未能通过源码、打包或差异核对。请检查构建依赖和项目输入。' if failed else
                                             '校验随源码提供的历史对比结果，无需读取本机固件。'
                                             '生成 Fedora 45 RPM、便携程序和 ZIP，解包复验。'))
        status.set_paintable(artwork('hfl'))
        group = column(14)
        self.build = Gtk.Button(label='重新构建' if failed else '构建发行包',
                                css_classes=['suggested-action', 'pill'], halign=Gtk.Align.CENTER)
        self.build.connect('clicked', self.start)
        group.append(self.build)
        group.append(Gtk.Label(label=f'输出到 hfl/dist/v{__version__}/  ·  不安装，不修改启动项', wrap=True, css_classes=['dim-label']))
        status.set_child(group)
        self.content.set_child(status)

    def start(self, *_):
        script = comparison.BUILD_SCRIPT
        if not self.builder or self.busy or not script or self.report:
            return
        self.busy = True
        self.build.set_sensitive(False)
        status = Adw.StatusPage(title='正在构建 HFL ' + __version__,
                                description='核对 0.5.0 → 构建 RPM → 解包并复验修补内容')
        status.set_paintable(Adw.SpinnerPaintable.new(self))
        self.content.set_child(status)

        def work():
            try:
                subprocess.run([str(script)], check=True, cwd=script.parents[2], stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                result = comparison.load()
            except (OSError, subprocess.SubprocessError, KeyError, ValueError, TypeError):
                result = None
            GLib.idle_add(self.show_result, result)
        Thread(target=work).start()

    def show_result(self, result):
        self.busy = False
        if not result:
            self.ready(failed=True)
        else:
            self.report = result
            self.content.set_child(Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER,
                                                      child=result_page(result)))
            self.message.set_label(f'已复验 · hfl/dist/v{__version__}/HFL-{__version__}.zip' if self.builder else '仅离线数据')
            self.bottom.set_visible(True)
        return GLib.SOURCE_REMOVE

    def copy_result(self, button):
        button.get_clipboard().set(comparison.brief(self.report))
        self.toasts.add_toast(Adw.Toast.new('已复制版本对比'))

    def choose(self, *_):
        def selected(dialog, result):
            try:
                folder = dialog.select_folder_finish(result).get_path()
            except GLib.Error:
                return
            if folder and self.get_application():
                self.rebuild_from(Path(folder))

        dialog = Gtk.FileDialog(title='选择 FRI-H56 原厂 ACPI 表目录', accept_label='在内存中重建')
        dialog.select_folder(self, None, selected)

    def rebuild_from(self, directory):
        if self.busy or not self.report:
            return
        self.busy = True
        self.rebuild.set_sensitive(False)
        self.message.set_label('正在核对原厂表…')

        def finish(message):
            self.busy = False
            self.rebuild.set_sensitive(True)
            self.message.set_label(message)
            return GLib.SOURCE_REMOVE

        def work():
            try:
                size = comparison.rebuild(directory, self.report)
                message = f'重建 {size:,} 字节 · 与 0.5.0 摘要一致'
            except (OSError, ValueError):
                message = '重建失败 · 需完整匹配的原厂表'
            GLib.idle_add(finish, message)
        Thread(target=work).start()
