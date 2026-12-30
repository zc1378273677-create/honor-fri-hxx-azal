"""Offline 0.5.0 comparison. No host probe, old plug-in import or firmware output."""
from hashlib import sha256
import json
from pathlib import Path

from . import __version__, acpi, bls, config, patch


RESULT = f'hfl-{__version__}-vs-0.5.0.json'
BUILD_SCRIPT = config.ROOT / 'packaging' / 'build.sh' if isinstance(config.ROOT, Path) else None


def load():
    # The runtime reads only its own embedded build report, never a user-selected report.
    path = config.ROOT / 'comparison.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    entry = data['bls']
    if (data['version'] != __version__ or data['baseline'] != '0.5.0' or data['can_write'] is not False
            or data['mode'] != 'offline-comparison' or data['profile'] != 'FRI-H56' or data['stock_tables'] != 27
            or entry['source'] != 'fixture' or not bls.KERNEL.fullmatch(entry['target'])
            or entry['same_options'] is not True or entry['changed_fields'] != ['initrd', 'title']
            or entry['title_suffix'] != ['[HONOR 0.5.0 TDX GPIO18 FAN]', bls.TITLE.strip()]
            or entry['early_archive'] != [f"/{tag}{entry['target']}.cpio" for tag in ('honor-050-', bls.TAG)]
            or entry['missing_pt'] != ['reject', 'requires_separate_consent']):
        raise ValueError('版本或启动项对比不匹配')
    expected = {'dsdt': acpi.OVERLAY['DSDT']['sha256'], 'fan': acpi.OVERLAY['SSDT26']['sha256'],
                'cpio': patch.H56_CPIO_SHA256}
    for name, digest in expected.items():
        item = data['payload'][name]
        if (item['identical'] is not True or item['old_sha256'] != digest or item['sha256'] != digest
                or type(item['size']) is not int or item['size'] != item['old_size'] or item['size'] <= 0):
            raise ValueError('历史修补摘要或大小不符')
    return data


def rebuild(directory, report):
    """Reproduce the packaged ACPI result from a local .dat set, not from /boot."""
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError('原厂表目录不可用')
    refs = config.read_toml(config.ROOT / 'references.toml')
    _, dsdt = patch.read_stock(directory, config.profiles(), refs)
    archive = patch._h56_archive(dsdt)
    expected = report['payload']['cpio']
    if len(archive) != expected['old_size'] or sha256(archive).hexdigest() != expected['old_sha256']:
        raise ValueError('重建归档与 0.5.0 不符')
    return len(archive)


def brief(data):
    payload, entry = data['payload'], data['bls']
    names = ' → '.join(entry['title_suffix'])
    paths = ' → '.join(entry['early_archive'])
    return '\n'.join([
        'HFL 0.6.0 · 历史样本的构建对比，不是本机试启动或唤醒测试。',
        f"HONOR {data['baseline']} → HFL {data['version']} · {data['profile']} · 离线构建对比",
        f"原厂历史表 {data['stock_tables']} 张；DSDT Rev 4（{payload['dsdt']['size']} 字节）和"
        f" FRIFAN01（{payload['fan']['size']} 字节）均逐字节相同。",
        f"早期 CPIO：{payload['cpio']['size']} 字节，逐字节相同。SHA-256：{payload['cpio']['sha256']}",
        f"同一份 {entry['target']} 启动项样本，仅两处不同：", names, paths,
        '已有 iommu=pt 时，启动参数完全一致。缺失时 0.5.0 拒绝；0.6.0 新装需另行确认持久化。',
        '0.5.0 由内核插件管理，可切换默认项；0.6.0 提供图形界面和 RPM，经确认可暂停插件、原位替换或恢复，保留 GRUB 选择 ID。',
        '另行确认可保留两套稳定版、恢复原厂启动或回退到已记录的组合；这不会自动修补新内核。',
        '移除内核时，0.5.0 可按条件清理本版文件；0.6.0 不自动清理。',
        '便携程序只读。只有安装后的 RPM 窗口可发起授权复核，确认后才写入。',
    ])
