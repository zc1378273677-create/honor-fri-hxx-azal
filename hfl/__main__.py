"""Read-only HFL diagnostics. Access the running system only with inspect --live or gui."""
import argparse
import json
import os
from pathlib import Path
import sys

from . import __version__, acpi, comparison, live, menu, patch, probe
from .config import ROOT, profiles as load_profiles, read_toml
from .initramfs import ImageError
from .matcher import checks_for, evaluate, validate_profiles
from .previous import PreviousError, verify as verify_previous
from .selection import SelectionError, verify as verify_selection
from .sources import SourceError


TEST_STOCK = ROOT / 'tests' / 'fixtures' / 'stock.toml'


def inspect_sums(target, profiles, references):
    """Check an external list without opening its paths or probing this boot."""
    hashes = acpi.read_sha256sum(sys.stdin)
    comparisons = {p['id']: acpi.compare_sums(hashes, p, references) for p in profiles}
    issues = {name: result[target]['conflicts'] if target in result else ['此机型没有指定对照']
              for name, result in comparisons.items()}
    return {
        'mode': 'sha256sum', 'profile': None, 'expected_layout': target, 'received': len(hashes),
        'checks': checks_for(issues), 'sha256_comparison': comparisons, 'can_write': False,
        'write_blockers': ['仅比对外部摘要，不证明采集来源、本次启动或表正文已核验'],
        'next_step': '确认 sha256sum 成功退出，单独核对本次启动。不要拼接不同来源的摘要。',
    }, 0 if sum(not errors for errors in issues.values()) == 1 else 1


def preview_input(path, name, read):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'{name} 须为普通文件，不能是符号链接')
    try:
        return read(path)
    except (OSError, ValueError) as exc:
        raise ValueError(f'无法读取或解析{name}') from exc


def preview_dump(args, profiles, references):
    """Show a redacted summary only. Neither the firmware nor the BLS leaves memory."""
    snapshot = None
    raw = preview_input(args.bls, 'BLS 样本', Path.read_bytes) if args.bls else None
    sources = preview_input(args.sources, '参数样本', read_toml) if args.sources else None
    selection = preview_input(args.selection, '启动选择样本', read_toml) if args.selection else None
    report = {
        'mode': 'preview', 'profile': None, 'can_write': False,
        'write_blockers': ['仅离线对照，未核实机器、目标能力、实机参数来源或引导链'],
    }
    try:
        if args.menu:
            if sources is None:
                raise menu.MenuError('核对菜单须同时提供 --sources，不能假定 GRUB 和 TuneD 变量为空')
            snapshot = menu.load(args.menu, args.target)
            raw = snapshot.stock
        choice = verify_selection(selection, snapshot) if selection is not None else None
        previous = None
        if args.previous_menu:
            previous = verify_previous(args.previous_menu, snapshot, sources, selection)
        result = patch.prepare(args.dump, raw, args.target, profiles, references,
                               sources=sources, initramfs=args.initramfs)
        if snapshot is not None:
            report['menu'] = snapshot.compare(result)
    except SelectionError as exc:
        return report | {'checks': checks_for({'selection': [str(exc)], 'patch': ['启动选择核验未通过']}),
                         'next_step': '保留已有选择，核对同一时点的模拟菜单、GRUB 环境和 grubby 清单。'}, 1
    except PreviousError as exc:
        return report | {'previous': {'state': exc.state},
                         'checks': checks_for({'previous': [str(exc)], 'patch': ['旧回退菜单核验未通过']}),
                         'next_step': '保留现场，核对更新前的稳定项记录、同版原厂项与 Rescue，不用当前默认替代。'}, 1
    except menu.MenuError as exc:
        return report | {'menu': {'state': exc.state, 'owned': False, 'action': 'blocked'},
                         'checks': checks_for({'menu': [str(exc)], 'patch': ['菜单归属核验未通过']}),
                         'next_step': '保留原厂、Rescue 和已有文件，核对模拟菜单及其他引用，不覆盖或补写。'}, 1
    except ImageError as exc:
        return report | {'checks': checks_for({'initramfs': [str(exc)], 'patch': ['归档链核验未通过']}),
                         'next_step': '核对同版原厂镜像样本、归档链与参数来源，不叠加修补。'}, 1
    except SourceError as exc:
        return report | {'checks': checks_for({'sources': [str(exc)], 'patch': ['参数来源核验未通过']}),
                         'next_step': '核对同一阶段的原厂 BLS、持久参数及 GRUB 环境，不在副本补救。'}, 1
    except ValueError as exc:
        return report | {'checks': checks_for({'patch': [str(exc)]}),
                         'next_step': '核对 inspect --dump 结果、同版原厂 BLS 和目标内核。'}, 1
    if previous is not None:
        report['previous'] = previous
    if choice is not None:
        report['selection'] = choice
    checks = checks_for({'patch': []})
    for key, evidence, reason in (
        ('sources', result.source_stage, '未指定 --sources，仅预演单个 BLS'),
        ('initramfs', result.initramfs, '未提供 --initramfs，未核对镜像内容'),
        ('menu', snapshot, '未指定 --menu，未核对独立 BLS 和归档归属'),
        ('selection', choice, '未指定 --selection，未核对默认项及一次性选择'),
        ('previous', previous, '未指定 --previous-menu，未核对上次稳定项是否保留'),
    ):
        checks[key] = ({'status': 'not_checked', 'reasons': [reason]} if evidence is None
                       else {'status': 'pass', 'reasons': []})
    return report | result.summary() | {
        'checks': checks, 'next_step': '仅核对内存结果，未持久化参数或生成启动文件。',
    }, 0


def inspect_live(profiles):
    references = read_toml(ROOT / 'references.toml')
    return live.assess(probe.collect(), profiles, references)


def desktop(version, *, view=None):
    # No graphical dependencies or display connection for the CLI.
    if os.geteuid() == 0:
        print('HFL：请在普通用户的桌面会话中运行，不要使用 sudo。', file=sys.stderr)
        return 2
    # GTK_THEME=Adwaita:light/dark forces the legacy GTK stylesheet, bypassing
    # libadwaita. Preserve the requested mode via Adw only inside this process.
    theme = os.environ.get('GTK_THEME')
    mode = theme.split(':')[1] if theme in ('Adwaita:light', 'Adwaita:dark') else None
    if mode:
        del os.environ['GTK_THEME']
    try:
        try:
            from . import gui
        except (ImportError, ValueError):
            print('HFL：图形界面需要 python3-gobject、GTK 4 和 libadwaita。可改用 hfl inspect --live --brief。',
                  file=sys.stderr)
            return 2
        return gui.run(version, lambda: inspect_live(load_profiles()), mode, view=view)
    finally:
        if mode:
            os.environ['GTK_THEME'] = theme


def diagnose(args, profiles):
    if getattr(args, 'sample', None):
        sample = read_toml(args.sample)
        baselines = read_toml(TEST_STOCK)
        report = evaluate(sample, profiles, baselines)
        status = 0 if report['fixes'] else 1
        if args.command == 'inspect':
            del report['fixes']
            report['evidence'] = sample
        return report, status

    if args.command == 'inspect' and args.live:
        return inspect_live(profiles), 1
    references = read_toml(ROOT / 'references.toml')
    if args.command == 'preview':
        return preview_dump(args, profiles, references)

    validate_profiles(profiles)
    if args.sha256sum:
        return inspect_sums(args.sha256sum, profiles, references)

    tables = acpi.inventory(args.dump, dump=True)
    comparisons, issues = acpi.compare_dump(tables, profiles, references)
    return {
        'mode': 'dump', 'profile': None, 'checks': checks_for(issues),
        'acpi_comparison': comparisons, 'evidence': tables,
        'can_write': False, 'write_blockers': ['只对照历史文件，不认证机器、采集来源或当前启动'],
        'next_step': '核实采集来源；同一组文件的副本不算独立复采。',
    }, 0 if sum(not errors for errors in issues.values()) == 1 else 1


def kernel_inventory(args):
    from . import catalog, verification
    try:
        result = catalog.collect()
        if args.verify:
            result = verification.request(result)
    except (ValueError, OSError, verification.Unavailable) as exc:
        reason = str(exc) if isinstance(exc, verification.Unavailable) else '运行版本或内核清单不可用。'
        if args.json:
            print(json.dumps({'mode': 'kernels', 'can_write': False, 'error': reason}, ensure_ascii=False))
        else:
            print('HFL：' + reason, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False) if args.json else catalog.brief(result))
    return 0


def main(argv=None, *, version=__version__):
    parser = argparse.ArgumentParser(prog='hfl', description='HFL：图形修补工具与只读诊断', allow_abbrev=False)
    parser.add_argument('--version', action='version', version=f'%(prog)s {version}')
    commands = parser.add_subparsers(dest='command', required=True)
    gui = commands.add_parser('gui', help='打开图形工具或版本对比（已安装的修补版可另行授权）', allow_abbrev=False)
    display = gui.add_mutually_exclusive_group()
    display.add_argument('--compare', dest='view', action='store_const', const='compare',
                         help='直接查看离线构建对比，不检查本机')
    if comparison.BUILD_SCRIPT and comparison.BUILD_SCRIPT.is_file():
        display.add_argument('--build', dest='view', action='store_const', const='build',
                             help='由源码构建发行包并核对与 0.5.0 的离线对比，不安装')
    compare = commands.add_parser('compare', help='查看包内 0.5.0 对比结果，不采集本机信息', allow_abbrev=False)
    compare.add_argument('--json', action='store_true', help='输出构建时的逐项对比')
    inventory = commands.add_parser('kernels', help='按内核查看已有修补，不采集固件', allow_abbrev=False)
    inventory.add_argument('--json', action='store_true', help='输出结构化只读结果')
    inventory.add_argument('--verify', action='store_true', help='通过已安装的 RPM 组件申请授权，只读核对启动文件')
    inspect = commands.add_parser('inspect', help='只读检查实机或离线样本', allow_abbrev=False)
    source = inspect.add_mutually_exclusive_group(required=True)
    if TEST_STOCK.is_file():
        source.add_argument('sample', nargs='?', type=Path, help='本地模拟证据 TOML')
    source.add_argument('--dump', type=Path, help='只对照指定目录下的历史 .dat 文件')
    source.add_argument('--sha256sum', choices=('historical_stock', 'override_050_fan01'),
                        help='从标准输入比对 GNU sha256sum 清单，仅按指定对照判定')
    source.add_argument('--live', action='store_true', help='只读检查本次启动及已装 Fedora 内核')
    inspect.add_argument('--brief', action='store_true', help='配合 --live，显示中文摘要而非完整 JSON')
    if TEST_STOCK.is_file():
        plan = commands.add_parser('plan', help='仅列模拟样本的修复方案', allow_abbrev=False)
        plan.add_argument('sample', type=Path, help='本地模拟证据 TOML')
    preview = commands.add_parser('preview', help='离线预演修补，仅输出摘要', allow_abbrev=False)
    preview.add_argument('--dump', type=Path, required=True, help='历史原厂 .dat 目录')
    stock = preview.add_mutually_exclusive_group(required=True)
    stock.add_argument('--bls', type=Path, help='单份本地原厂 BLS 样本')
    stock.add_argument('--menu', type=Path, help='核对模拟菜单目录中的原厂项、独立副本和归档，须配合 --sources')
    preview.add_argument('--target', required=True, help='核对目标 Fedora 内核版本')
    preview.add_argument('--sources', type=Path, help='额外核对新装或更新阶段的模拟参数来源 TOML')
    preview.add_argument('--selection', type=Path, help='核对模拟默认项和一次性选择 TOML，须配合 --menu 和 --sources')
    preview.add_argument('--previous-menu', type=Path, help='对比更新前模拟菜单，须同时核对更新后的菜单和选择')
    preview.add_argument('--initramfs', type=Path, help='同版原厂 initramfs 本地样本，须配合 --sources')
    args = parser.parse_args(argv)
    if args.command == 'gui':
        return desktop(version, view=args.view)
    if args.command == 'compare':
        try:
            data = comparison.load()
        except (ValueError, TypeError, KeyError, OSError):
            print('HFL：缺少匹配版本的构建对比，请先从源码构建。', file=sys.stderr)
            return 2
        print(json.dumps(data, sort_keys=True, indent=2) if args.json else comparison.brief(data))
        return 0
    if args.command == 'kernels':
        return kernel_inventory(args)
    brief = args.command == 'inspect' and args.brief
    if brief and not args.live:
        parser.error('--brief 仅用于 inspect --live')
    try:
        report, status = diagnose(args, load_profiles())
    except (OSError, ValueError) as exc:
        mode = args.command
        if mode != 'preview':
            mode = next((k for k in ('live', 'dump', 'sha256sum') if getattr(args, k, None)), 'simulation')
        report = {'mode': mode, 'can_write': False, 'error': str(exc),
                  'next_step': '核对输入、读取权限和机型配置，不降低安全设置。'}
        status = 2
    if brief:
        print('HFL：实机诊断失败。' + report['next_step'] if status == 2 else live.brief(report))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return status


if __name__ == '__main__':
    raise SystemExit(main())
