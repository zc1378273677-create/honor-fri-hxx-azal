"""Exercise the real window on a private Unix socket. Never attach to a user's desktop."""
from contextlib import redirect_stderr, redirect_stdout
from importlib.util import find_spec
import io
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

from hfl import __main__ as cli
from .test_initramfs import TOOLS


BROADWAY = '/usr/bin/gtk4-broadwayd'
ROOT = Path(__file__).resolve().parents[2]


class GuiTest(unittest.TestCase):
    def test_gui_has_no_write_or_external_data_arguments(self):
        with patch.object(cli, 'desktop') as desktop, redirect_stderr(io.StringIO()):
            for flag in ('--apply', '--dump', '--sources', '--install', '--live'):
                with self.assertRaises(SystemExit):
                    cli.main(['gui', flag])
            desktop.assert_not_called()
            with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as help_exit:
                cli.main(['gui', '--help'])
            self.assertEqual(help_exit.exception.code, 0)
            desktop.assert_not_called()

    def test_root_fails_before_opening_a_display_or_probing(self):
        with patch.object(cli.os, 'geteuid', return_value=0), patch.object(cli.probe, 'collect') as collect, \
                redirect_stderr(io.StringIO()) as error:
            self.assertEqual(cli.main(['gui']), 2)
            self.assertIn('普通用户', error.getvalue())
            collect.assert_not_called()

    @unittest.skipUnless(Path('/usr/bin/dbus-daemon').is_file(), 'private mock system bus needed')
    def test_dashboard_updates_only_sleep_on_private_wake_signal(self):
        self.private_display('exercise_dashboard')

    def test_window_and_summary_in_a_private_display(self):
        self.private_display('exercise')

    @unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
    def test_locked_confirmation_with_real_dialog_and_temp_files(self):
        self.private_display('exercise_confirmation')

    def test_existing_plugin_shows_installed_versions_and_verify_requires_consent(self):
        self.private_display('exercise_catalog')

    @unittest.skipUnless((ROOT / 'acpi-dump/dsdt.dat').is_file() and (ROOT / 'maintenance/persist050.py').is_file(),
                         'requires project historical inputs')
    def test_offline_compare_and_rebuild_without_live_or_authorization(self):
        self.private_display('exercise_compare')

    @unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
    def test_repair_buttons_to_separate_unprivileged_worker(self):
        self.private_display('exercise_repair')

    @unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
    def test_one_click_replace_and_restore_on_the_same_private_menu(self):
        self.private_display('exercise_switch')

    @unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
    def test_grub_menu_show_and_hide_during_trial(self):
        self.private_display('exercise_menu')

    @unittest.skipUnless(all(Path(p).is_file() for p in TOOLS) and (ROOT / 'acpi-dump/dsdt.dat').is_file(),
                         'requires Fedora archive tools and historical input')
    def test_clean_workstation_one_click_then_one_shot_menu(self):
        self.private_display('exercise_fresh')

    @unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
    def test_per_kernel_patch_state_and_reversible_daily_choice(self):
        self.private_display('exercise_daily')

    @unittest.skipUnless(all(Path(p).is_file() for p in TOOLS), 'requires Fedora archive tools')
    def test_confirmed_pair_then_new_kernel_recovery(self):
        self.private_display('exercise_stable')

    def private_display(self, entry):
        if not (os.geteuid() and find_spec('gi') and Path(BROADWAY).is_file()):
            self.skipTest('requires GTK 4 Broadway')
        with TemporaryDirectory(prefix='hfl-ui-') as tmp:
            env = dict(PATH='/usr/bin:/bin', LANG='C.UTF-8', HOME=tmp, XDG_RUNTIME_DIR=tmp,
                       GDK_BACKEND='broadway', BROADWAY_DISPLAY=':44', GSK_RENDERER='cairo',
                       GSETTINGS_BACKEND='memory', GTK_A11Y='none', GTK_THEME='Adwaita:light',
                       DBUS_SESSION_BUS_ADDRESS='unix:path=' + tmp + '/no-session',
                       DBUS_SYSTEM_BUS_ADDRESS='unix:path=' + tmp + '/no-system')
            with subprocess.Popen([BROADWAY, '-u', tmp + '/private.sock', ':44'], env=env,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as display:
                try:
                    for _ in range(150):
                        if (Path(tmp) / 'private.sock').is_socket():
                            break
                        time.sleep(.02)
                    self.assertIsNone(display.poll())
                    cmd = ('import sys; sys.path.insert(0,"."); from hfl import dashboard; '
                           'dashboard.observe = dashboard.Sleep; '
                           f'from hfl.tests import test_gui; test_gui.{entry}()')
                    result = subprocess.run([sys.executable, '-I', '-B', '-c', cmd], cwd=ROOT, env=env,
                                            capture_output=True, timeout=12, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertNotIn('CRITICAL', result.stderr)
                    self.assertNotIn('private-data', result.stderr)
                finally:
                    display.terminate()


def exercise():
    """Run only from the isolated child above, with the probe replaced before app activation."""
    from threading import current_thread, main_thread
    from gi.repository import Gio, GLib
    from hfl.tests.test_live import LiveTest

    assert os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    sample = LiveTest()
    sample.setUp()
    kernel = sample.complete_kernel()
    kernel['release'] = '7.3.10-300.fc45.x86_64'
    sample.data.update(hook='0.5.0', other_kernels=[dict(kernel, release='7.3.9-300.fc45.x86_64')])
    sample.data['machine']['private'] = 'private-data'
    summary = cli.live.brief(sample.assess())
    events, errors = [], []

    def collect():
        assert current_thread() is not main_thread()
        events.append('read')
        if events.count('read') == 2:
            raise OSError('private-data')
        if events.count('read') == 3:
            sample.data['machine']['cpu_model'] = 'unsupported'
        return sample.data

    def copied(clipboard, result):
        try:
            assert clipboard.read_text_finish(result) == summary
            events.append('copied')
        except Exception as exc:
            errors.append(exc)

    def tick():
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or not win.reload_action.get_enabled():
                return True
            state = win.content.get_visible_child_name()
            if events == ['read']:
                assert state == 'report' and win.summary == summary and 'private-data' not in summary
                assert '已安装插件：0.5.0' in summary and '原厂特征' in summary
                assert win.banner_picture.get_child().get_paintable()
                for name in ('overview', 'kernels', 'scope'):
                    win.views.set_visible_child_name(name)
                    win.allocate(840, 680, -1, None)
                    assert win.views.get_visible_child_name() == name
                pane = win.review
                assert pane.result.operation == 'install' and '0.5.0' in pane.result.blocked[0]
                pane.operation.set_selected(1)
                assert not pane.details.get_sensitive()  # do not silently choose a kernel
                other = sample.data['other_kernels'][0]['release']
                win.goto_review(None, 'update', other)
                assert pane.result.target == other
                win.goto_review(None, 'remove', other)
                assert pane.versions == (other,) and pane.result.operation == 'remove'
                pane.operation.set_selected(3)
                assert '数量未核实' in pane.result.target
                win.goto_review(None, 'update', other)
                assert events == ['read'] and 'private-data' not in pane.result.brief()
                win.copy.emit('clicked')
                win.get_clipboard().read_text_async(None, copied)
                pane.details.emit('clicked')
                assert win.get_visible_dialog() and win.get_visible_dialog().get_title() == '改动与回退'
                win.refresh()
                assert pane.result is None and not pane.details.get_sensitive()
                win.refresh()  # a second click while busy must not start a third read
                assert not win.copy.get_sensitive() and not win.reload_action.get_enabled()
                return True
            if errors:
                raise errors[0]
            if events.count('read') == 2:
                assert state == 'error' and win.summary is None and not win.copy.get_sensitive()
                if 'copied' not in events:
                    return True
                win.reload_action.activate(None)
                return True
            assert state == 'report' and '未匹配机型' in win.summary
            assert win.views.get_visible_child_name() == 'scope'
            assert win.copy.get_sensitive()
            assert win.review.result.target == '尚未选择内核' and not win.review.details.get_sensitive()
            assert not win.get_visible_dialog()
            win.close()
        except Exception as exc:
            errors.append(exc)
            app.quit()
        return False

    GLib.timeout_add(80, tick)
    with patch.object(cli.probe, 'collect', side_effect=collect):
        assert cli.main(['gui'], version='test') == 0
    if errors:
        raise errors[0]
    assert events.count('read') == 3 and events.count('copied') == 1


def exercise_confirmation():
    """Only this child bridges a window to the fake Fedora host, never the real CLI."""
    from threading import Thread
    from gi.repository import Gio, GLib
    from hfl import fedora, menu, sources
    from hfl.tests.test_fedora import FedoraTest, K, MID, BLOB
    from hfl.tests.test_live import LiveTest

    assert os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    sample = LiveTest()
    sample.setUp()
    fixture = FedoraTest()
    fixture.setUp()
    before = fixture.fresh()
    replies = ['approve', 'cancel', 'approve', 'approve', 'close', 'timeout']
    handled, errors = [], []
    worker = None

    def transaction(win):
        from hfl import gui
        try:
            assert not win.confirm_change('install', win.review.result)
            with fixture.assertRaises(sources.SourceError):
                fedora.apply_entry(K, action='install', confirm=win.confirm_change)
            assert fixture.snapshot() == before
            assert fedora.apply_entry(K, action='install', confirm=win.confirm_change)
            assert fixture.image.read_bytes() == BLOB
            saved = fixture.snapshot()
            with fixture.assertRaises(menu.MenuError):
                fedora.apply_entry(K, action='uninstall', confirm=win.confirm_change)
            with patch.object(gui, 'CONFIRM_TIMEOUT', .45), fixture.assertRaises(menu.MenuError):
                fedora.apply_entry(K, action='uninstall', confirm=win.confirm_change)
            assert fixture.snapshot() == saved
        except Exception as exc:
            errors.append(exc)

    def tick():
        nonlocal worker
        from hfl.gui import Adw, Gtk
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or not win.review.result:
                return True
            Gtk.Settings.get_default().set_property('gtk-enable-animations', False)
            win.allocate(840, 680, -1, None)
            win.get_frame_clock().emit('update')
            if worker is None:
                worker = Thread(target=transaction, args=(win,), daemon=True)
                worker.start()
            alert = win.get_visible_dialog()
            if alert and alert not in handled:
                assert isinstance(alert, Adw.AlertDialog)
                assert alert.get_default_response() == alert.get_close_response() == 'cancel'
                assert MID not in alert.get_body() and 'UUID' not in alert.get_body()
                assert ('/etc/kernel/cmdline' in alert.get_body()) == (len(handled) in (1, 3))
                response = replies[len(handled)]
                handled.append(alert)
                if response == 'close':
                    alert.close()
                elif response != 'timeout':
                    # Activate the actual GTK button, not a callback stand-in.
                    def buttons(widget):
                        if isinstance(widget, Gtk.Button):
                            yield widget
                        for child in widget:
                            yield from buttons(child)
                    label = alert.get_response_label(response)
                    button = next(b for b in buttons(alert) if b.get_label() == label)
                    button.emit('clicked')
            if worker.is_alive() or win.get_visible_dialog():
                return True
            win.close()
        except Exception as exc:
            errors.append(exc)
            app.quit()
        return False

    try:
        GLib.timeout_add(35, tick)
        with patch.object(cli.probe, 'collect', return_value=sample.data):
            assert cli.main(['gui'], version='test') == 0
        if errors:
            raise errors[0]
        assert len(handled) == len(replies)
    finally:
        fixture.doCleanups()


def exercise_catalog():
    """Public inventory → cancel → explicit read-only verification → refresh."""
    from threading import current_thread, main_thread
    from gi.repository import Gio, GLib
    from hfl import catalog, verification
    from hfl.tests.test_live import LiveTest
    from hfl.tests.test_entries import K, NEXT

    assert os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    sample = LiveTest()
    sample.setUp()
    kernel = sample.complete_kernel()
    kernel['release'] = K
    sample.data.update(hook='0.5.0', other_kernels=[dict(kernel, release=NEXT)],
                       patches={K: {'0.5.0': 'visible'}, NEXT: {}})
    stage = 0
    errors = []
    verified = []

    def verify(previous):
        assert current_thread() is not main_thread()
        assert not previous['checked']
        verified.append(True)
        return catalog.inventory(K, '0.5.0', {K: {'0.5.0': 'matched'}, NEXT: {'0.5.0': 'no-archive'}}, checked=True)

    def tick():
        nonlocal stage
        from hfl.gui import Gtk
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or not win.reload_action.get_enabled():
                return True
            Gtk.Settings.get_default().set_property('gtk-enable-animations', False)
            win.allocate(840, 680, -1, None)
            win.get_frame_clock().emit('update')
            dialog = win.get_visible_dialog()
            if stage == 0:
                assert win.managed and win.managed.release == K and not win.review.result
                assert '可见归档：0.5.0' in win.summary
                assert win.views.get_page(win.scrollers[2]).get_title() == '修补'
                win.views.set_visible_child_name('kernels')
                win.kernel_rows[NEXT].set_expanded(True)
                assert win.managed.release == K
                win.verify_action.activate(None)
            elif stage == 1:
                assert dialog.get_default_response() == dialog.get_close_response() == 'cancel'
                dialog.close()
            elif stage == 2:
                if dialog:
                    return True
                assert not verified
                win.verify_action.activate(None)
            elif stage == 3:
                dialog.emit('response', 'verify')
                dialog.force_close()
            elif stage == 4:
                assert verified == [True] and win.managed.release == K and win.inventory['checked']
                assert win.kernel_rows[NEXT].get_expanded() and '待核对' in win.kernel_rows[NEXT].get_subtitle()
                assert '缺少归档' in catalog.findings(win.inventory, NEXT)
                assert collect.call_count == 1
                win.refresh()
                assert win.inventory is None and not win.verify_action.get_enabled()
            else:
                assert not win.inventory['checked'] and collect.call_count == 2
                assert win.managed.release == K
                win.close()
                return False
            stage += 1
            return True
        except Exception as exc:
            errors.append(exc)
            app.quit()
            return False

    GLib.timeout_add(50, tick)
    with (patch.object(cli.probe, 'collect', return_value=sample.data) as collect,
          patch.object(verification, 'available', return_value=True),
          patch.object(verification, 'request', side_effect=verify)):
        assert cli.main(['gui'], version='test') == 0
    if errors:
        raise errors[0]
    assert stage == 5


def exercise_compare():
    from gi.repository import Gio, GLib
    from hfl.tests.test_comparison import measure, DUMP

    assert os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    measured = measure()
    errors = []
    events = []

    def tick():
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or win.busy:
                return True
            assert win.report == measured and not win.builder
            if not events:
                win.copy.emit('clicked')
                win.rebuild_from(DUMP)
                assert not win.rebuild.get_sensitive()
                events.append('rebuild')
                return True
            assert win.rebuild.get_sensitive()
            if len(events) == 1:
                assert '与 0.5.0 摘要一致' in win.message.get_label()
                win.rebuild_from(Path.home())  # private, empty of .dat tables
                events.append('reject')
                return True
            assert '重建失败' in win.message.get_label()
            win.close()
        except Exception as exc:
            errors.append(exc)
            app.quit()
        return False

    GLib.timeout_add(50, tick)
    with (patch.object(cli.comparison, 'load', return_value=measured), patch.object(cli, 'inspect_live') as live,
          patch('hfl.verification.request') as authorize):
        assert cli.main(['gui', '--compare']) == 0
        if errors:
            raise errors[0]
        assert events == ['rebuild', 'reject']
        live.assert_not_called()
        authorize.assert_not_called()


def exercise_repair():
    """Drive the development UI, substituting only the host and the pkexec launcher."""
    from gi.repository import Gio, GLib
    from hfl import repair
    from hfl.tests.test_review import ReviewTest

    assert os.geteuid() and os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    case = ReviewTest()
    case.setUp()
    case.host.data['args'] = []
    case.layout.update(etc_kernel_cmdline=[], grub_cmdline_linux=[])
    spawn = subprocess.Popen
    children = []
    errors = []
    seen = []
    stage = 0

    def launch(args, **kwargs):
        assert args == ['/usr/bin/pkexec', '--disable-internal-agent', '/usr/libexec/hfl-repair']
        assert kwargs['cwd'] == '/' and not children
        code = 'import sys; sys.path.insert(0,"."); from hfl.tests.test_repair import unprivileged_child; unprivileged_child()'
        child = spawn([sys.executable, '-I', '-B', '-c', code], stdin=kwargs['stdin'], cwd=ROOT)
        children.append(child)
        return child

    def tick():
        nonlocal stage
        from hfl.gui import Gtk
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or not win.review.result:
                return True
            Gtk.Settings.get_default().set_property('gtk-enable-animations', False)
            win.allocate(840, 680, -1, None)
            win.get_frame_clock().emit('update')
            alert = win.get_visible_dialog()
            if stage == 0:
                assert win.review.authorize.get_sensitive() and not children
                win.views.set_visible_child_name('scope')
                stage += 1
            elif stage in (1, 3) and not alert:
                assert not children
                win.review.authorize.emit('clicked')
                stage += 1
            elif stage >= 7 and not alert and collect.call_count == 2:
                assert len(children) == 1 and children[0].returncode == 0
                assert win.reload_action.get_enabled() and not win.repairing
                win.close()
                return False
            elif alert and alert not in seen:
                seen.append(alert)
                if stage == 2:
                    assert '授权复核' in alert.get_heading() and not children
                    alert.close()
                else:
                    title, response = {4: ('授权复核', 'verify'), 5: ('确认创建', 'approve'),
                                       6: ('另行确认', 'approve'), 7: ('修补文件已更新', 'ok')}[stage]
                    assert title in alert.get_heading(), alert.get_heading()
                    if stage in (5, 6):
                        assert win.repairing and not win.reload_action.get_enabled()
                        assert alert.get_default_response() == alert.get_close_response() == 'cancel'
                    def buttons(widget):
                        if isinstance(widget, Gtk.Button):
                            yield widget
                        for child in widget:
                            yield from buttons(child)
                    text = alert.get_response_label(response)
                    next(b for b in buttons(alert) if b.get_label() == text).emit('clicked')
                stage += 1
            return True
        except Exception as exc:
            errors.append(exc)
            app.quit()
            return False

    GLib.timeout_add(55, tick)
    with (patch.object(cli.probe, 'collect', return_value=case.host.data) as collect,
          patch.object(repair, 'available', return_value=True), patch.object(repair.subprocess, 'Popen', launch)):
        assert cli.main(['gui'], version='0.6.0-2.repair.fc45') == 0
    if errors:
        raise errors[0]
    assert stage == 8


def exercise_switch():
    """Both buttons, actual confirmation responses and an identical temporary menu."""
    from gi.repository import Gio, GLib
    from hfl import catalog, probe, repair
    from hfl.tests.test_replacement import Trial, K, NEXT
    from hfl.tests.test_repair import session
    from hfl.tests.test_review import ReviewTest

    assert os.geteuid() and os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    case = ReviewTest()
    case.setUp()
    trial = Trial()
    stage = 0
    seen, errors, requests = [], [], []

    def collect():
        rows = catalog.observe([K, NEXT], trial.host.boot)
        return case.host.data | {'hook': probe.hook(), 'patches': rows}

    def request(action, running, target, confirm):
        assert target == running == K
        requests.append(action)
        with session() as channel:
            return repair.converse(channel, action, running, target, confirm)

    def click(widget, text):
        from hfl.gui import Gtk
        if isinstance(widget, Gtk.Button) and widget.get_label() == text:
            widget.emit('clicked')
            return True
        return any(click(child, text) for child in widget)

    def tick():
        nonlocal stage
        from hfl.gui import Gtk
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or not win.report:
                return True
            Gtk.Settings.get_default().set_property('gtk-enable-animations', False)
            win.allocate(840, 680, -1, None)
            win.get_frame_clock().emit('update')
            alert = win.get_visible_dialog()
            if stage == 0:
                assert win.quick.get_label() == win.managed.quick.get_label() == '一键替换为 HFL 0.6.0'
                assert win.views.get_visible_child_name() == 'overview'
                assert not requests
                win.quick.emit('clicked')
                win.quick.emit('clicked')  # no concurrent writer
                stage += 1
            elif stage in (1, 2, 4, 5) and alert and alert not in seen:
                seen.append(alert)
                title, response = {1: ('确认替换为 HFL', 'approve'), 2: ('已替换为 HFL', 'ok'),
                                   4: ('确认恢复为 HONOR', 'approve'), 5: ('已恢复 HONOR', 'ok')}[stage]
                assert title in alert.get_heading(), alert.get_heading()
                if response == 'approve':
                    assert alert.get_default_response() == alert.get_close_response() == 'cancel'
                    assert '默认将启动' in alert.get_body() and '原厂项' in alert.get_body()
                assert click(alert, alert.get_response_label(response))
                stage += 1
            elif stage == 3 and not alert and win.managed.trial:
                trial.verify_replaced()
                assert win.quick is None and win.managed.quick.get_label() == '恢复 0.5.0 更新插件…'
                win.views.set_visible_child_name('scope')
                win.managed.quick.emit('clicked')
                stage += 1
            elif stage == 6 and not alert and not win.managed.trial:
                trial.verify_restored()
                win.close()
                return False
            return True
        except Exception as exc:
            errors.append(exc)
            app.quit()
            return False

    GLib.timeout_add(60, tick)
    try:
        with (patch.object(cli.probe, 'collect', side_effect=collect),
              patch.object(repair, 'available', return_value=True), patch.object(repair, 'request', request)):
            assert cli.main(['gui'], version='0.6.0-10.fc45') == 0
        if errors:
            raise errors[0]
        assert stage == 6 and requests == ['replace', 'restore']
    finally:
        trial.host.doCleanups()


def exercise_menu():
    """Open the settings row, hide, show, cancel. No automatic privileged read."""
    from gi.repository import Gio, GLib
    from hfl import catalog, probe, repair
    from hfl.changes import GRUB_MENU
    from hfl.tests.test_grub_menu import MenuHost, BASE, block, K, NEXT
    from hfl.tests.test_review import ReviewTest

    assert os.geteuid() and os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    case = ReviewTest()
    case.setUp()
    host = MenuHost()
    stage, seen, errors, requests = 0, [], [], []

    def collect():
        return case.host.data | {'hook': probe.hook(), 'patches': catalog.observe([K, NEXT], host.h.boot)}

    def request(action, running, target, confirm):
        assert action == GRUB_MENU and target == running == K
        requests.append(action)
        return host.execute(confirm)

    def find(widget, kind, label=None):
        if isinstance(widget, kind) and (label is None or widget.get_label() == label):
            return widget
        for child in widget:
            if item := find(child, kind, label):
                return item
        return None

    def tick():
        nonlocal stage
        from hfl.gui import Adw, Gtk
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or not win.report:
                return True
            Gtk.Settings.get_default().set_property('gtk-enable-animations', False)
            win.allocate(840, 680, -1, None)
            win.get_frame_clock().emit('update')
            alert = win.get_visible_dialog()
            if stage in (0, 3, 6) and not alert and not win.repairing:
                assert win.managed.trial and win.quick is None and win.managed.quick.get_label() == '恢复 0.5.0 更新插件…'
                assert win.menu_row.get_title() == '开机显示 GRUB 菜单'
                assert len(requests) == stage // 3
                if stage == 3:
                    assert '自动隐藏' in win.menu_row.get_subtitle()
                    assert host.h.env.read_bytes() == block(BASE + 'menu_auto_hide=1\n')
                if stage == 6:
                    assert '5 秒' in win.menu_row.get_subtitle()
                    assert host.h.snapshot() == host.before
                win.menu_button.emit('clicked')
                win.menu_button.emit('clicked')
                stage += 1
            elif alert and alert not in seen:
                seen.append(alert)
                if stage in (1, 4, 7):
                    assert alert.get_heading() == 'GRUB 启动菜单', alert.get_heading()
                    assert 'Esc' in alert.get_body() and '不改默认启动项' in alert.get_body()
                    assert alert.get_default_response() == alert.get_close_response() == 'cancel'
                    setting = find(alert, Adw.SwitchRow)
                    assert setting.get_active() == (stage != 4)
                    assert not alert.get_response_enabled('approve')
                    setting.set_active(not setting.get_active())
                    assert alert.get_response_enabled('approve')
                    response = 'cancel' if stage == 7 else 'approve'
                else:
                    assert stage in (2, 5), stage
                    assert alert.get_heading() == ('已设为自动隐藏' if stage == 2 else '已开启菜单显示')
                    response = 'ok'
                find(alert, Gtk.Button, alert.get_response_label(response)).emit('clicked')
                stage += 1
            elif stage == 8 and not alert and not win.repairing:
                assert host.h.snapshot() == host.before and len(host.edits) == 2
                win.close()
                return False
            return True
        except Exception as exc:
            errors.append(exc)
            if win and win.get_visible_dialog():
                win.get_visible_dialog().force_close()
            app.quit()
            return False

    GLib.timeout_add(75, tick)
    try:
        with (patch.object(cli.probe, 'collect', side_effect=collect),
              patch.object(repair, 'available', return_value=True), patch.object(repair, 'request', request)):
            assert cli.main(['gui'], version='0.6.0-10.fc45') == 0
        if errors:
            raise errors[0]
        assert stage == 8 and requests == [GRUB_MENU]*3
    finally:
        host.h.doCleanups()


def exercise_dashboard():
    """A private mock login1 sends real D-Bus signals, never a suspend request."""
    from threading import main_thread, current_thread
    from gi.repository import GLib
    from hfl import dashboard, repair, verification
    from hfl.tests.test_dashboard import trial, K

    assert os.geteuid() and os.environ.get('GDK_BACKEND') == 'broadway' and not os.environ.get('DISPLAY')
    tmp = Path(os.environ['XDG_RUNTIME_DIR'])
    with subprocess.Popen(['/usr/bin/dbus-daemon', '--session', '--nofork', '--nopidfile', '--print-address',
                           '--address=unix:path=' + str(tmp / 'dashboard-test.sock')],
                          stdout=subprocess.PIPE, text=True) as daemon:
        try:
            address = daemon.stdout.readline().strip()
            assert address.startswith('unix:path=' + str(tmp) + '/')
            os.environ['DBUS_SYSTEM_BUS_ADDRESS'] = address
            from hfl.gui import Adw, Gio, Gtk
            flags = Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION
            login = Gio.DBusConnection.new_for_address_sync(address, flags, None, None)
            result = login.call_sync('org.freedesktop.DBus', '/org/freedesktop/DBus', 'org.freedesktop.DBus',
                                     'RequestName', GLib.Variant('(su)', ('org.freedesktop.login1', 0)),
                                     None, Gio.DBusCallFlags.NONE, 1500, None)
            assert result.unpack() == (1,)
            host = trial()
            errors, frames, reads = [], [], []
            stage = 0

            def signal(sleeping):
                login.emit_signal(None, '/org/freedesktop/login1', 'org.freedesktop.login1.Manager',
                                  'PrepareForSleep', GLib.Variant('(b)', (sleeping,)))

            def read():
                assert current_thread() is not main_thread()
                reads.append(1)
                return dashboard.Sleep(0, 0) if len(reads) == 1 else dashboard.Sleep(1, 0, 25645, 432)

            def tick():
                nonlocal stage
                app = Gio.Application.get_default()
                win = app.get_active_window()
                try:
                    if not win or not win.report or win.wake_bus is None:
                        return True
                    Gtk.Settings.get_default().set_property('gtk-enable-animations', False)
                    win.allocate(790, 580, -1, None)
                    win.get_frame_clock().emit('update')
                    if stage == 0:
                        assert win.managed.trial and win.quick is None
                        assert win.headline.get_text() == '睡眠修补已加载'
                        assert '暂缓' in win.suggestion.get_text()
                        assert not win.diagnostics.get_expanded()
                        assert isinstance(win.metrics.get_child(), Adw.PreferencesGroup)
                        assert win.menu_button.get_sensitive() and win.views.get_visible_child_name() == 'overview'
                        assert [win.views.get_page(p).get_title() for p in win.scrollers] == ['概览', '内核', '修补']
                        for size in [(790, 580), (390, 570)]:
                            win.allocate(*size, -1, None)
                            adj = win.scrollers[0].get_vadjustment()
                            assert adj.get_upper() <= adj.get_page_size()
                        win.diagnostics.set_expanded(True)
                        win.views.set_visible_child_name('kernels')
                        win.kernel_rows[K].set_expanded(True)
                        win.verify_action.activate(None)
                        frames.append((win, win.report, win.get_visible_dialog()))
                        assert frames[0][2]
                        signal(True)
                        stage = 1
                    elif stage == 1:
                        assert not win.wake_timer and len(reads) == 1
                        signal(False)
                        signal(False)  # coalesce duplicate notifications
                        stage = 2
                    elif stage == 2 and isinstance(win.metrics.get_child(), Gtk.Grid):
                        assert win.sleep.resume == '432 毫秒' and win.sleep.duration == '7 小时 7 分'
                        assert win.diagnostics.get_expanded() and win.kernel_rows[K].get_expanded()
                        assert win.views.get_visible_child_name() == 'kernels'
                        assert win.report is frames[0][1] and win.get_visible_dialog() is frames[0][2]
                        win.show_sleep(dict(win.report), dashboard.Sleep(3, 1))
                        assert win.sleep.success == 1  # reject delivery to another report
                        win.get_visible_dialog().close()
                        stage = 3
                    elif stage == 3 and not win.get_visible_dialog():
                        win.close()
                        return False
                    return True
                except Exception as exc:
                    errors.append(exc)
                    app.quit()
                    return False

            GLib.timeout_add(100, tick)
            with (patch.object(cli.probe, 'collect', return_value=host.data) as full,
                  patch.object(dashboard, 'observe', side_effect=read),
                  patch.object(repair, 'available', return_value=True),
                  patch.object(verification, 'available', return_value=True),
                  patch.object(verification, 'request') as verify,
                  patch.object(repair, 'request') as write):
                assert cli.main(['gui'], version='0.6.0-10.fc45') == 0
            if errors:
                raise errors[0]
            assert stage == 3 and full.call_count == 1 and len(reads) == 2
            assert frames[0][0].wake_bus is None and not frames[0][0].wake_timer
            verify.assert_not_called()
            write.assert_not_called()
            login.close_sync(None)
        finally:
            daemon.terminate()


def exercise_fresh():
    """Exercise the Overview entry, not ReviewPane or a previously installed trial."""
    from gi.repository import Gio, GLib
    from hfl import repair
    from hfl.tests.test_fresh import Workstation, K

    assert os.geteuid() and os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    host = Workstation()
    host.check_firmware_in_memory()
    stage, seen, errors, requests = 0, [], [], []

    def request(action, running, target, confirm):
        assert action == 'install' and running == target == K
        requests.append(action)
        return host.execute(confirm)

    def click(widget, label):
        from hfl.gui import Gtk
        if isinstance(widget, Gtk.Button) and widget.get_label() == label:
            widget.emit('clicked')
            return True
        return any(click(child, label) for child in widget)

    def tick():
        nonlocal stage
        from hfl.gui import Gtk
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or not win.report:
                return True
            Gtk.Settings.get_default().set_property('gtk-enable-animations', False)
            win.allocate(790, 580, -1, None)
            win.get_frame_clock().emit('update')
            alert = win.get_visible_dialog()
            if stage == 0:
                assert win.views.get_visible_child_name() == 'overview' and not win.managed
                assert win.review.authorize.get_sensitive() and win.quick.get_label() == '一键修补'
                assert not requests and host.before == host.h.snapshot()
                win.quick.emit('clicked')
                win.quick.emit('clicked')
                stage = 1
            elif alert and alert not in seen:
                seen.append(alert)
                expect = {1: '确认创建 HFL', 2: '另行确认', 3: '已创建修补项'}[stage]
                assert expect in alert.get_heading(), alert.get_heading()
                assert '60 秒' in alert.get_body() and '[HFL 0.6.0]' in alert.get_body()
                if stage in (1, 2):
                    assert host.before == host.h.snapshot() and not host.edits
                    assert alert.get_default_response() == alert.get_close_response() == 'cancel'
                    assert win.repairing and not win.reload_action.get_enabled()
                    if stage == 2:
                        assert 'DMA' in alert.get_body()
                    response = 'approve'
                else:
                    host.installed()
                    assert '原厂' in alert.get_body() and 'Esc' in alert.get_body()
                    response = 'ok'
                assert click(alert, alert.get_response_label(response))
                stage += 1
            elif stage == 4 and not alert and collect.call_count == 2:
                assert win.quick is None and not win.managed and not win.repairing
                assert win.inventory['versions'][K] == {'HFL': 'visible'}
                assert '未加载' in win.headline.get_text()
                win.close()
                return False
            return True
        except Exception as exc:
            errors.append(exc)
            if win and win.get_visible_dialog():
                win.get_visible_dialog().force_close()
            app.quit()
            return False

    GLib.timeout_add(90, tick)
    try:
        with (patch.object(cli.probe, 'collect', side_effect=host.collect) as collect,
              patch.object(repair, 'available', return_value=True), patch.object(repair, 'request', request)):
            assert cli.main(['gui'], version='0.6.0-10.fc45') == 0
        if errors:
            raise errors[0]
        assert stage == 4 and requests == ['install'] and len(host.built) == 1
    finally:
        host.h.doCleanups()


def exercise_daily():
    from gi.repository import Gio, GLib
    from hfl import catalog, dashboard, repair, verification
    from hfl.tests import test_dashboard, test_startup
    from hfl.tests.test_entries import K
    from hfl.tests.test_catalog import K8, K9
    from hfl.tests.test_grub_menu import BASE, MenuHost, block

    assert os.geteuid() and os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    disk = MenuHost()
    test_startup.resumed(disk)
    public = test_dashboard.trial()
    rows = {K: dict.fromkeys(('HFL', '0.5.0', 'FAN01', '0.4.4', '0.4.3'), 'visible'),
            K9: {'0.4.2': 'visible'}, K8: {'0.4.2-pre.1': 'visible'}}
    public.data.update(patches=rows, other_kernels=[dict(public.data['kernel'], release=k) for k in (K9, K8)])
    verified = catalog.inventory(K, 'replaced', {v: dict.fromkeys(tags, 'matched') for v, tags in rows.items()},
                                 checked=True, saved={'release': K, 'kind': 'HFL'})
    stage, requests, errors = 0, [], []

    def request(action, running, target, confirm):
        assert running == target == K
        requests.append(action)
        return test_startup.choose(action, confirm)

    def tick():
        nonlocal stage
        from hfl.gui import Gtk
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or not win.report:
                return True
            Gtk.Settings.get_default().set_property('gtk-enable-animations', False)
            win.allocate(790, 580, -1, None)
            win.get_frame_clock().emit('update')
            alert = win.get_visible_dialog()
            if stage == 0:
                win.views.set_visible_child_name('kernels')
                assert 'HFL' in win.kernel_rows[K].get_subtitle()
                assert '0.4.2' in win.kernel_rows[K9].get_subtitle()
                assert '0.4.2-pre.1' in win.kernel_rows[K8].get_subtitle()
                assert not win.confirmed_default
            elif stage == 1:
                assert not requests
                win.verify_action.activate(None)
            elif stage == 2 and alert:
                alert.emit('response', 'verify')
                alert.force_close()
            elif stage == 3 and win.inventory['checked']:
                assert '已核对' in win.kernel_rows[K].get_subtitle()
                assert '0.5.0 回退备份' in catalog.description(win.inventory, K)
                win.kernel_rows[K].set_expanded(True)
            elif stage == 4:
                win.kernel_rows[K].set_expanded(False)
                win.views.set_visible_child_name('scope')
            elif stage == 5:
                assert win.managed.default_button and win.default_button
                win.managed.default_button.emit('clicked')
            elif stage in (6, 9, 13, 17) and alert:
                assert '默认启动哪一项' in alert.get_heading()
                assert alert.get_default_response() == alert.get_close_response() == 'cancel'
                alert.emit('response', 'prefer-hfl' if stage in (6, 17) else 'prefer-stock')
                alert.force_close()
            elif stage in (7, 11, 15, 19) and alert:
                assert not win.repairing
                if stage == 7:
                    assert '已是默认' in alert.get_heading() and win.confirmed_default == 'HFL'
                elif stage == 11:
                    assert '已取消' in alert.get_heading() and disk.h.snapshot() == disk.before
                elif stage == 15:
                    assert win.confirmed_default == '原厂' and '原厂' in alert.get_heading()
                    assert disk.h.env.read_bytes() == block(test_startup.STOCK)
                else:
                    assert win.confirmed_default == 'HFL' and win.inventory['saved']['kind'] == 'HFL'
                    assert disk.h.env.read_bytes() == block(BASE)
                alert.close()
            elif stage in (8, 12, 16) and not alert:
                win.views.set_visible_child_name('kernels')
                win.default_button.emit('clicked')
            elif stage in (10, 14, 18) and alert:
                assert win.repairing and not win.reload_action.get_enabled()
                assert alert.get_default_response() == alert.get_close_response() == 'cancel'
                assert '只改 GRUB 保存项' in alert.get_body()
                if stage == 10:
                    assert not disk.edits
                    alert.close()
                else:
                    assert ('原厂 → HFL' if stage == 18 else 'HFL → 原厂') in alert.get_body()
                    alert.emit('response', 'approve')
                    alert.force_close()
            elif stage == 20 and not alert:
                assert disk.h.snapshot() == disk.before
                assert requests == ['prefer-hfl', 'prefer-stock', 'prefer-stock', 'prefer-hfl']
                win.close()
                return False
            else:
                return True
            stage += 1
            return True
        except Exception as exc:
            errors.append(exc)
            if win and win.get_visible_dialog():
                win.get_visible_dialog().force_close()
            app.quit()
            return False

    GLib.timeout_add(90, tick)
    try:
        with (patch.object(cli.probe, 'collect', return_value=public.data),
              patch.object(dashboard, 'observe', return_value=dashboard.Sleep(1, 0, 25644, 432)),
              patch.object(verification, 'available', return_value=True), patch.object(verification, 'request', return_value=verified),
              patch.object(repair, 'available', return_value=True), patch.object(repair, 'request', request)):
            assert cli.main(['gui'], version='0.6.0-10.fc45') == 0
        if errors:
            raise errors[0]
        assert stage == 20
    finally:
        disk.h.doCleanups()


def exercise_stable():
    """Confirm the trial, then emulate an update and a failed sleep on its replacement."""
    from gi.repository import Gio, GLib
    from hfl import dashboard, fedora, probe, repair, retention
    from hfl.tests import test_dashboard, test_stable
    from hfl.tests.test_entries import K, NEXT
    from hfl.tests.test_grub_menu import BASE, MenuHost, block
    from hfl.tests.test_stable import MARK, BACK, STOCK, DROP

    assert os.geteuid() and os.environ['GDK_BACKEND'] == 'broadway' and not os.environ.get('DISPLAY')
    disk = test_stable.synthetic(MenuHost())
    public = test_dashboard.trial()
    stage, errors, calls = 0, [], []

    def collect():
        release = fedora.os.uname().release
        current = dict(public.data['kernel'], release=release)
        rows = {K: {'HFL': 'visible', '0.5.0': 'visible'}} if release == K else {
            K: {'0.5.0': 'visible'}, NEXT: {'0.5.0': 'visible'}}
        return public.data | dict(hook=probe.hook(), kernel=current, patches=rows,
                                   other_kernels=[] if release == K else [public.data['kernel']])

    def request(action, running, target, confirm):
        calls.append((action, target))
        return test_stable.request(action, running, target, confirm)

    def tick():
        nonlocal stage
        from hfl.gui import Gtk
        app = Gio.Application.get_default()
        win = app.get_active_window()
        try:
            if not win or not win.report:
                return True
            Gtk.Settings.get_default().set_property('gtk-enable-animations', False)
            win.allocate(850, 660, -1, None)
            win.get_frame_clock().emit('update')
            alert = win.get_visible_dialog()
            if stage == 0:
                win.views.set_visible_child_name('scope')
            elif stage == 1:
                assert win.pins == () and (BACK, K) not in win.stable_buttons
                assert win.stable_buttons[MARK, K].get_sensitive()
                win.stable_buttons[MARK, K].emit('clicked')
            elif stage in (2, 8, 12, 15) and alert:
                assert alert.get_default_response() == alert.get_close_response() == 'cancel' and win.repairing
                assert (NEXT if stage == 12 else K) in alert.get_body()
                if stage == 2:
                    assert 'DNF5' in alert.get_body() and '稳定版' in alert.get_heading()
                if stage == 8:
                    assert NEXT in alert.get_body() and '回退' in alert.get_heading()
                if stage == 15:
                    alert.close()
                else:
                    alert.emit('response', 'approve')
                    alert.force_close()
            elif stage in (3, 9, 13, 16) and alert:
                assert not win.repairing
                assert {3: '已设为稳定版', 9: '下次默认启动稳定版', 13: '下次默认启动原厂',
                        16: '已取消'}[stage] in alert.get_heading()
                alert.close()
            elif stage == 4 and win.pins == (K,) and not alert:
                assert (DROP, K) in win.stable_buttons and '稳定版' in win.kernel_rows[K].get_subtitle()
                win.views.set_visible_child_name('scope')
            elif stage == 5 and not alert:
                assert test_stable.request('restore') == 'applied'
                test_stable.update_legacy(disk)
                disk.counts.update(success='0', fail='1')
                win.refresh()
            elif stage == 6 and win.report['target'] == NEXT:
                assert win.quick is None and '回退' in win.suggestion.get_text()
                win.views.set_visible_child_name('scope')
            elif stage == 7 and not alert:
                assert win.pins == (K,) and not win.stable_buttons[MARK, NEXT].get_sensitive()
                assert win.stable_buttons[BACK, K].has_css_class('suggested-action')
                win.stable_buttons[BACK, K].emit('clicked')
            elif stage == 10 and not alert:
                assert disk.h.env.read_bytes() == block(BASE)
                win.views.set_visible_child_name('kernels')
            elif stage == 11 and not alert:
                win.views.set_visible_child_name('scope')
                win.stable_buttons[STOCK, NEXT].emit('clicked')
            elif stage == 14 and not alert:
                assert disk.h.env.read_bytes() == block(BASE.replace('honor-050-', '').replace(K, NEXT))
                win.stable_buttons[DROP, K].emit('clicked')
            elif stage == 17 and not alert:
                assert calls == [(MARK, K), (BACK, K), (STOCK, NEXT), (DROP, K)]
                assert disk.policy.is_file()
                win.close()
                return False
            else:
                return True
            stage += 1
            return True
        except Exception as exc:
            errors.append(exc)
            if win and win.get_visible_dialog():
                win.get_visible_dialog().force_close()
            app.quit()
            return False

    GLib.timeout_add(110, tick)
    try:
        def observe():
            return dashboard.Sleep(0, 1) if disk.counts['fail'] == '1' else dashboard.Sleep(1, 0, 25644, 432)
        with (patch.object(cli.probe, 'collect', side_effect=collect), patch.object(dashboard, 'observe', observe),
              patch.object(retention, 'observe', lambda: tuple(item.release for item in retention.read()[1])),
              patch.object(repair, 'available', return_value=True), patch.object(repair, 'request', request)):
            assert cli.main(['gui'], version='0.6.0-10.fc45') == 0
        if errors:
            raise errors[0]
        assert stage == 17
    finally:
        disk.h.doCleanups()
