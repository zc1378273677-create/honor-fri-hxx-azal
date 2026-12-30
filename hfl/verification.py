"""Unprivileged client. Invoke exactly one installed, argument-free, read-only helper."""
import json
import os
from pathlib import Path
import stat
import subprocess

from . import catalog


HELPER = Path('/usr/libexec/hfl-verify')
PROGRAM = Path('/usr/bin/hfl')
PKEXEC = Path('/usr/bin/pkexec')


class Unavailable(Exception):
    pass


def available():
    try:
        for path in (HELPER, PROGRAM, PKEXEC):
            info = path.lstat()
            if (info.st_uid != 0 or info.st_mode & 0o022 or not stat.S_ISREG(info.st_mode)
                    or path.resolve(strict=True) != path or not os.access(path, os.X_OK)):
                return False
        return os.geteuid() != 0
    except OSError:
        return False


def _unique(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError('重复字段')
    return value


def decode(raw, previous):
    """Do not render arbitrary responses, identifiers, error strings or stale kernel lists."""
    if len(raw) > 65536:
        raise ValueError('回复过长')
    data = json.loads(raw, object_pairs_hook=_unique)
    if (not isinstance(data, dict) or data.keys() != previous.keys() or data['mode'] != 'kernels'
            or data['can_write'] is not False or data['checked'] is not True
            or data['running'] != previous['running'] or data['hook'] != previous['hook']
            or not isinstance(data['versions'], dict) or data['versions'].keys() != previous['versions'].keys()):
        raise ValueError('内核清单或插件发生变化')
    valid = set(catalog.STATES) - {'visible'}
    for row in data['versions'].values():
        if not isinstance(row, dict) or row.keys() - catalog.PREFIX.keys() or set(row.values()) - valid:
            raise ValueError('未知的核对状态')
    saved = data['saved']
    if saved is not None and (not isinstance(saved, dict) or saved.keys() != {'release', 'kind'}
                              or saved['release'] not in data['versions']
                              or saved['kind'] not in {*catalog.PREFIX, 'stock'}):
        raise ValueError('未知的保存项')
    return data


def request(previous):
    if not available():
        raise Unavailable('未找到受信任的 RPM 核对组件。便携版仍可查看每版内核的归档。')
    try:
        run = subprocess.run([str(PKEXEC), '--disable-internal-agent', str(HELPER)], cwd='/', timeout=120,
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if run.returncode:
            raise Unavailable({126: '已取消核对。', 127: '未取得读取权限。', 3: '启动目录正被占用，请稍后再试。'}
                              .get(run.returncode, '无法完整读取启动文件，保留原状态。'))
        return decode(run.stdout, previous)
    except (ValueError, TypeError, OSError, RecursionError, subprocess.SubprocessError):
        raise Unavailable('核对未完成或内核清单已变化。请刷新后再试。') from None
