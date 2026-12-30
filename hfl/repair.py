"""One administrator-authorized transaction over a private, bounded Unix socket.

The caller names an operation and two kernel versions, never paths, file data,
menu IDs, options, commands or a plan. Only the installed helper calls Fedora.
"""
from dataclasses import asdict
import json
import os
from pathlib import Path
import re
import secrets
import socket
import stat
import struct
import subprocess

from . import catalog, review, verification
from .changes import BOOT_CHOICES, GRUB_MENU, STABILITY, SWITCH, DefaultChoice, MenuChoice, Scope, StableChoice


HELPER = Path('/usr/libexec/hfl-repair')
POLICY = Path('/usr/share/polkit-1/actions/io.github.zc1378273677-create.hfl.repair.policy')
PROTOCOL = 'hfl-repair/0.6.0-10'
MAX_PACKET = 8192
PROMPT_TIMEOUT = 120
# Only these status names may cross the helper boundary for selection failures.
# Neither the GRUB environment, paths, raw tool output nor exception text is sent.
SELECTION_ERRORS = {
    'pin_policy': '未确认 HFL 的 DNF5 保留规则。请核对配置冲突、保护运行内核的设置和保留数量（至少 3）。',
    'pinned': '稳定版保护仍在。请保留修补和可见的 GRUB 菜单；确需撤销请先解除保护。',
    'pin_missing': '没有这版的确认记录。请刷新，不能凭版本顺序选择回退项。',
    'pin_changed': '记录与这版的修补、原厂项、内核或镜像不符。保留现场，不自动切换。',
    'pin_modules': '未核实同版 Fedora 内核及模块包，无法保护完整组合。请保留现有内核。',
    'grub_config': 'G01 · 未确认启用 BLS、使用 saved 默认项且关闭自动保存。请核对 GRUB 配置。',
    'grub_selectors': 'G02 · grub.cfg 缺少标准 BLS 或 saved 选择，或另有默认规则。未改启动项。',
    'grub_branch': 'G03 · grub.cfg 中的回退计数脚本不符合已核验的 Fedora 版本。未改启动项。',
    'grub_counter': 'G04 · GRUB 仍有启动回退计数。请保留原有回退安排，暂不替换。',
    'grub_autosave': 'G05 · GRUB 可能自动保存菜单选择，无法保证默认项不变。未执行修补。',
    'grub_pending': 'G06 · GRUB 有尚未处理的临时启动选择。请保留这次安排，未执行修补。',
    'grub_menu': 'G07 · 未确认可见的回退入口。请核对单次显示安排、菜单目录和快速启动设置。需要时在概览开启「开机显示 GRUB 菜单」。',
    'menu_layout': 'G16 · 未识别到标准 Fedora GRUB 自动隐藏规则、正数等待时间或本地环境块。未更改设置。',
    'menu_recovery': 'G17 · 已启用快速启动或回退计数。为保留手动选择入口，未开启自动隐藏。',
    'menu_hook': 'G18 · 现有内核更新插件需要可见的启动菜单。保留显示，未更改设置。',
    'grub_extra': 'G08 · GRUB 环境包含额外内核参数或早期归档。为避免叠加，未执行修补。',
    'grub_env': 'G09 · GRUB 环境块为空、字段重复或格式异常。未改引导配置。',
    'grub_read': 'G10 · grub2-editenv 未能读取只读环境副本。无法判定默认项。',
    'grub_tool': 'G11 · grubby 查询失败。无法判定默认项，未改启动项。',
    'grub_saved': 'G12 · 保存的默认项为空或没有对应的 BLS 菜单项。请先核对启动清单。',
    'grub_default': 'G13 · grubby 返回的默认项与 GRUB 保存项不一致。未改启动项。',
    'grub_list': 'G14 · grubby 菜单清单与 BLS 文件不一致，或菜单标识重复、格式异常。',
    'hardware': 'H01 · 机型、固件、EC 或 GPIO 不匹配，未执行修补。',
    'platform': 'H02 · 插件、系统平台或安全状态不支持。请保留安全设置。',
    'kernel': 'H03 · 运行或目标内核的 RPM 文件、镜像或所需能力不匹配。',
    'loader': 'H04 · 无法核实本次由 GRUB 加载受支持的传统 Fedora 内核镜像。',
    'changed': '核对期间插件、配置、内核或引导文件发生变化。请先核对现场。',
}
MESSAGES = {
    **SELECTION_ERRORS,
    'not_tested': '请先手选同版 HFL 启动，确认修补加载且本次至少成功挂起一次、没有失败，再设为默认。',
    'unavailable': '请使用 RPM 安装的 HFL。便携版和源码不申请写入权限。',
    'denied': '未获得系统授权，未执行修补。',
    'cancelled': '已取消，未修改任何文件。',
    'busy': '启动目录正在使用中，请稍后重试。',
    'legacy': '未确认唯一、完整的同版 0.5.0 文件和插件，或已存在其他 HFL 项。未替换。',
    'default': 'G15 · 默认项指向其他菜单项，不是当前内核的原厂项或替换目标。已保留原选择。',
    'selection': '旧插件、机型、内核或默认项未通过复核。请保留现状，不要降低安全设置。',
    'menu': '启动项、归档归属或原厂回退项未通过复核。请核对启动文件。',
    'parameters': '持久参数或归属标记不符合要求。请保留原有配置。',
    'image': '原厂 initramfs 核验失败，不叠加归档。',
    'blocked': '未通过本机复核，未提交。请检查运行环境和原厂 ACPI 表。',
    'failed': '未能确认事务完整结束。请保留现场，先核对启动文件和参数，不要重启或重复执行。',
    'unchanged': '无需改动，未写入文件。',
    'applied': '操作完成。没有切换默认项，也没有安排重启。',
}


def available():
    # A portable zipapp, even one with the same version, must not launch a writer.
    if Path(__file__).parent.parent != verification.PROGRAM or not verification.available():
        return False
    try:
        for path in (HELPER, POLICY):
            st = path.lstat()
            if (not stat.S_ISREG(st.st_mode) or st.st_uid != 0 or st.st_mode & 0o022
                    or path.resolve(strict=True) != path or st.st_nlink != 1):
                return False
        return os.access(HELPER, os.X_OK)
    except OSError:
        return False


def _send(channel, **data):
    packet = json.dumps(data, separators=(',', ':')).encode('ascii')
    if len(packet) > MAX_PACKET or channel.send(packet) != len(packet):
        raise ValueError('无法完整发送事务消息')


def _receive(channel):
    raw = channel.recv(MAX_PACKET + 1)
    if not raw:
        raise EOFError
    if len(raw) > MAX_PACKET:
        raise ValueError('事务消息超长')
    data = json.loads(raw.decode('ascii'), object_pairs_hook=verification._unique)
    if type(data) is not dict:
        raise ValueError('事务消息格式不符')
    return data


def _validate(action, running, target):
    catalog.number(running)
    catalog.number(target)
    selectable = (*review.SELECT, 'rollback-stable', 'unpin-stable')
    if (action not in (*review.ACTIONS, *SWITCH, *BOOT_CHOICES, *STABILITY, GRUB_MENU)
            or (action not in selectable and target != running)
            or (action == 'remove' and target == running)):
        raise ValueError('目标不符合操作要求')


def serve(channel):
    """Privileged end. No requests are accepted after this one, including retries."""
    from . import fedora, initramfs, menu, replacement, selection, sources
    approved = False
    cancelled = False

    def confirm(step, scope):
        nonlocal approved, cancelled
        if isinstance(scope, Scope) and len(scope.affected) > 64:
            raise ValueError('核对范围过大')
        nonce = secrets.token_hex(16)
        _send(channel, step=step, scope=asdict(scope), nonce=nonce)
        channel.settimeout(PROMPT_TIMEOUT + 10)
        reply = _receive(channel)
        if reply != {'nonce': nonce, 'accept': True} or reply['accept'] is not True:
            cancelled = True
            return False
        approved = step != scope.action or scope.parameter_change is None
        return True

    try:
        channel.settimeout(15)
        data = _receive(channel)
        if (data.keys() != {'protocol', 'action', 'running', 'target'} or data['protocol'] != PROTOCOL
                or data['running'] != os.uname().release):
            raise ValueError('请求不属于本次运行环境')
        action, target = data['action'], data['target']
        _validate(action, data['running'], target)
        if action in STABILITY:
            from . import stable
            changed = stable.apply(data['running'], target, action, confirm)
        elif action in BOOT_CHOICES:
            from . import startup
            changed = startup.choose(target, action, confirm)
        elif action == GRUB_MENU:
            from . import grub_menu
            changed = grub_menu.toggle(target, confirm)
        else:
            changed = fedora.apply_entry(target, action=action, confirm=confirm)
        status = 'applied' if changed else 'unchanged'
    except BlockingIOError:
        status = 'busy'
    except replacement.Refused as exc:
        status = exc.code
    except selection.SelectionError as exc:
        status = exc.code if exc.code in (*SELECTION_ERRORS, 'not_tested', 'default', 'legacy') else 'selection'
    except menu.MenuError:
        status = 'menu'
    except sources.SourceError:
        status = 'parameters'
    except initramfs.ImageError:
        status = 'image'
    except (OSError, EOFError, ValueError, KeyError, TypeError, RecursionError):
        status = 'blocked'
    if cancelled:
        status = 'cancelled'
    elif approved and status != 'applied':
        status = 'failed'  # never claim that a failed commit/rollback left everything unchanged
    _send(channel, status=status)


def _caller_matches(channel, uid):
    if (channel.family != socket.AF_UNIX or channel.type != socket.SOCK_SEQPACKET
            or channel.getpeername() or channel.getsockname()):
        return False
    cred = channel.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize('iII'))
    return struct.unpack('iII', cred)[1] == uid


def main(uid):
    """Accept only a local socketpair inherited via pkexec from the requesting UID."""
    if os.getuid() or os.geteuid() or uid <= 0:
        return 2
    try:
        with socket.socket(fileno=os.dup(0)) as channel:
            with open(os.devnull, 'rb') as empty:
                os.dup2(empty.fileno(), 0)
            if not _caller_matches(channel, uid):
                return 2
            serve(channel)
    except (ValueError, OSError):
        return 1
    return 0


def _prompt(msg, action, running, target, previous):
    if msg.keys() != {'step', 'scope', 'nonce'} or not re.fullmatch('[0-9a-f]{32}', msg['nonce']):
        raise ValueError('未知的确认消息')
    fields = msg['scope']
    if action in STABILITY:
        keys = {'action', 'running', 'target', 'kind', 'change_default', 'kept', 'retired'}
        if (previous is not None or msg['step'] != action or type(fields) is not dict or fields.keys() != keys
                or (fields['action'], fields['running'], fields['target']) != (action, running, target)):
            raise ValueError('稳定版操作或目标变化')
        return StableChoice(**fields)
    if action in BOOT_CHOICES:
        if (previous is not None or msg['step'] != action or running != target or type(fields) is not dict
                or fields.keys() != {'action', 'running', 'paused'} or fields['action'] != action
                or fields['running'] != running):
            raise ValueError('默认启动确认范围变化')
        return DefaultChoice(**fields)
    if action == GRUB_MENU:
        if (previous is not None or msg['step'] != action or running != target or type(fields) is not dict
                or fields.keys() != {'running', 'shown', 'seconds', 'multiple', 'once'} or fields['running'] != running):
            raise ValueError('GRUB 菜单请求不匹配')
        return MenuChoice(**fields)
    if type(fields) is not dict or type(fields.get('affected')) is not list or type(fields.get('menu_once')) is not bool:
        raise ValueError('未知的确认范围')
    affected = tuple(fields['affected'])
    if not 1 <= len(affected) <= 64:
        raise ValueError('目标数量异常')
    for release in affected:
        catalog.number(release)
    scope = Scope(**(fields | {'affected': affected}))
    expected = action if previous is None else previous.parameter_change
    if ((scope.action, scope.running, scope.target) != (action, running, target)
            or (action not in SWITCH and not scope.create and scope.default_kind != 'stock')
            or (previous is not None and scope != previous)
            or not expected or msg['step'] != expected):
        raise ValueError('操作或范围变化')
    return scope


def converse(channel, action, running, target, confirm):
    """Unprivileged end. Reject stale scopes and extra prompts without replying yes."""
    _validate(action, running, target)
    channel.settimeout(300)
    _send(channel, protocol=PROTOCOL, action=action, running=running, target=target)
    scope = None
    final = declined = False
    while True:
        msg = _receive(channel)
        if msg.keys() == {'status'}:
            status = msg['status']
            if (status not in MESSAGES or (status == 'applied' and not final)
                    or (status == 'unchanged' and scope) or (final and status != 'applied')):
                return 'failed'
            return status
        if final or declined:
            raise ValueError('不接受额外确认')
        scope = _prompt(msg, action, running, target, scope)
        accept = confirm(msg['step'], scope) is True
        declined = not accept
        final = accept and (msg['step'] != action or scope.parameter_change is None)
        _send(channel, nonce=msg['nonce'], accept=accept)


def request(action, running, target, confirm):
    if not available():
        return 'unavailable'
    try:
        _validate(action, running, target)
        local, remote = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        with local, remote, subprocess.Popen(
            [str(verification.PKEXEC), '--disable-internal-agent', str(HELPER)],
            cwd='/', stdin=remote, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        ) as proc:
            remote.close()
            try:
                status = converse(local, action, running, target, confirm)
            except (OSError, EOFError, TypeError, ValueError, RecursionError):
                status = 'failed'
            finally:
                # Close on a protocol error. Never kill a helper in publication or rollback.
                local.close()
            code = proc.wait()
            if code in (126, 127):
                return 'cancelled' if code == 126 else 'denied'
            return status if code == 0 else 'failed'
    except (OSError, ValueError, TypeError, subprocess.SubprocessError):
        return 'failed'
