"""Installed kernel patch inventory. Public checks only stat fixed archive names."""
from pathlib import Path
import stat

from . import kernels


# The original plug-in's targets() floor is NOT an HFL compatibility rule.
PLUGIN_FLOOR = (7, 3, 10, 300)
PREFIX = {'HFL': 'hfl-', '0.5.0': 'honor-050-', 'FAN01': 'honor-fan01-', '0.4.4': 'honor-044-',
          '0.4.3': 'honor-043-', '0.4.3-pre.1': 'honor-043pre1-',
          '0.4.2': 'honor-042-', '0.4.2-pre.1': 'honor-042pre1-'}
STATES = {'visible': '可见归档', 'matched': '启动项与归档匹配', 'no-entry': '缺少启动项',
          'no-archive': '缺少归档', 'no-stock': '缺少同版原厂项', 'unreadable': '无法核对文件',
          'shared': '另有启动项引用', 'mismatch': '内容不符', 'ambiguous': '文件名或文件类型异常'}


def number(release):
    match = kernels.FEDORA_RELEASE.fullmatch(release) if type(release) is str and len(release) <= 96 else None
    if not match:
        raise ValueError('内核版本格式不支持')
    return tuple(map(int, match.groups()))


def ordered(versions):
    return sorted(versions, key=number, reverse=True)


def observe(versions, boot=Path('/boot')):
    """No glob, BLS read, archive open, firmware read or boot utility."""
    rows = {}
    for version in ordered(versions):
        states = rows[version] = {}
        for name, prefix in PREFIX.items():
            try:
                st = (boot / f'{prefix}{version}.cpio').lstat()
            except FileNotFoundError:
                continue
            except OSError:
                states[name] = 'unreadable'
                continue
            safe = stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_size > 0
            states[name] = 'visible' if safe else 'ambiguous'
    return rows


def inventory(running, hook, rows, *, checked=False, saved=None):
    return {'mode': 'kernels', 'can_write': False, 'running': running, 'hook': hook,
            'checked': checked, 'versions': rows, 'saved': saved}


def from_live(report):
    evidence = report['evidence']
    rows = evidence.get('patches')
    if not rows or report['target'] not in rows or report['kernel_retention'] is None:
        return None
    return inventory(report['target'], evidence['hook'], rows)


def collect():
    # Lean path for checking after an RPM update, without collecting ACPI/log data.
    import os
    from . import probe
    versions = kernels.installed()
    running = os.uname().release
    if not versions or running not in versions:
        raise ValueError('无法核对已安装内核与运行版本')
    return inventory(running, probe.hook(), observe(versions))


def labels(states):
    return '、'.join(tag for tag in PREFIX if states.get(tag) in ('visible', 'matched'))


def findings(data, release):
    """Per-kernel guidance, never an instruction to overwrite an old experiment."""
    states = data['versions'][release]
    for tag, status in states.items():
        if status not in ('visible', 'matched'):
            return f'{tag}：{STATES[status]}，保留现场。'
    if data['hook'] == 'replaced' and 'HFL' in states and '0.5.0' in states:
        return ('HFL 项及 0.5.0 备份均匹配。' if data['checked'] else '保留 0.5.0 回退归档，旧插件已暂停。')
    if 'HFL' in states and (data['hook'] == '0.5.0' or '0.5.0' in states):
        return 'HFL 与 HONOR 0.5.0 并存。不要让两者重复管理此版本。'
    if '0.5.0' in states or 'HFL' in states:
        tag = '0.5.0' if '0.5.0' in states else 'HFL'
        if states[tag] == 'matched':
            return f'{tag} 启动项与归档匹配，无需重建。'
        return f'已见 {tag} 归档，保留现有修补，不重复安装。'
    if data['hook'] == '0.5.0':
        if number(release) < PLUGIN_FLOOR:
            return '早于 0.5.0 插件管理范围，保留旧版。'
        newer = number(release) > number(data['running'])
        which = '新内核' if newer else '此版本'
        missing = '未找到 0.5.0 文件对' if data['checked'] else '未见 0.5.0 归档'
        return f'{which}{missing}。检查更新时的 HONOR STOP，不要重装旧内核。'
    if states:
        return '保留旧版修补，不按 HFL 项处理。'
    return '未发现已知修补文件，不能仅凭文件名判断是否需要安装。'


def summary(data):
    versions = ordered(data['versions'])
    latest = versions[0]
    lead = '发现更新的内核' if latest != data['running'] else '最新已装内核'
    return f'{lead} · {latest}', findings(data, latest)


def _verified_trial(data, states):
    return data['hook'] == 'replaced' and data['checked'] and all(
        states.get(k) == 'matched' for k in ('HFL', '0.5.0'))


def description(data, release):
    states = data['versions'][release]
    found = labels(states)
    messages = []
    if _verified_trial(data, states):
        messages.append('已核对：HFL 启动项、0.5.0 回退备份')
        found = labels({k: v for k, v in states.items() if k not in ('HFL', '0.5.0')})
    if found:
        messages.append(('已匹配：' if data['checked'] else '可见归档：') + found)
    messages.extend(f'{name}：{STATES[states[name]]}' for name in PREFIX
                    if name in states and states[name] not in ('matched', 'visible'))
    return '；'.join(messages) or '未发现已知修补'


def patch_details(data, release):
    states = data['versions'][release]
    if _verified_trial(data, states):
        rows = [('HFL 启动项与归档匹配', '0.5.0 是回退备份，更新插件已暂停。')]
        other = labels({tag: v for tag, v in states.items() if tag not in ('HFL', '0.5.0')})
        if other:
            rows.append(('另有旧版修补项', other))
        rows.extend((tag, STATES[state] + '，请保留现场。') for tag, state in states.items() if state != 'matched')
        return rows
    return [(description(data, release), findings(data, release))]


def kernel_status(report, data, release):
    """Current-boot evidence, file evidence and compatibility are independent."""
    running = release == report['target']
    mode = '正在运行' if running else '未运行'
    badge, tone = '未运行', ''
    if running:
        badge, tone = '状态待核实', 'warning'
        if report['profile'] and report['checks']['runtime']['status'] == 'pass':
            if report['environment'] == 'override_050_like':
                badge, tone = '修补已加载', 'success'
            elif report['environment'] == 'stock_candidate':
                badge, tone = '原厂启动', ''
    if not data:
        return mode + ' · 启动文件未核对', badge, tone
    states = data['versions'][release]
    if any(v not in ('visible', 'matched') for v in states.values()):
        return mode + ' · 修补文件待核对', badge if running else '文件异常', tone if running else 'warning'
    tag = next((tag for tag in PREFIX if tag in states), None)
    if not tag:
        detail = '未发现已知修补项' if data['checked'] else '未见已知修补归档'
    else:
        verified = states[tag] == 'matched'
        kind = '启动项已核对' if verified else '归档（未核对）'
        detail = f'{tag} {kind}'
        if tag not in ('HFL', '0.5.0'):
            detail = '旧修补 ' + detail
    if not running and number(release) > number(report['target']):
        detail = '新内核 · ' + detail
    return (mode + ' · ' if running else '') + detail, badge, tone


def saved_text(data):
    saved = data['saved']
    if not saved:
        return 'GRUB 保存项未确认'
    name = '原厂' if saved['kind'] == 'stock' else saved['kind']
    if saved['kind'] != 'stock' and data['versions'][saved['release']].get(saved['kind']) != 'matched':
        name += '（文件待核对）'
    return f"GRUB 保存项：{saved['release']} · {name}（不代表实际启动项）"


def brief(data):
    title, detail = summary(data)
    hook = {'absent': '未发现', 'other': '其他版本', '0.5.0': '0.5.0', 'replaced': '0.5.0 已暂停'}.get(data['hook'], '未知')
    lines = [f'HFL · 插件：{hook} · {title}', detail]
    for release in ordered(data['versions']):
        running = '（运行中）' if release == data['running'] else ''
        text = description(data, release)
        lines.append(f'{release}{running} · {text}')
    if data['checked']:
        lines.append(saved_text(data))
    else:
        lines.append('只检查归档文件名和类型，不代表启动项完整或本次已加载。')
    return '\n'.join(lines)
