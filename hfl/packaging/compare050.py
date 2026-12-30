"""Release build gate, intentionally not included in the application or RPM.

Run in an isolated Python interpreter first with the source and then with the
extracted RPM. Use the pinned upstream generator, not a previously built CPIO.
Only redacted measurements go to stdout; both real payloads stay in memory.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys


PROJECT = Path(__file__).resolve().parents[2]
COMMIT = '28f556ff856c292d6b599f5bbc1ee319270ef22c'
TARGET = '7.3.10-300.fc45.x86_64'


def pair(before, after):
    return {'identical': before == after, 'old_size': len(before), 'size': len(after),
            'old_sha256': sha256(before).hexdigest(), 'sha256': sha256(after).hexdigest()}


def compare():
    from hfl import __version__, bls, boot, config, menu, patch, probe

    # Import the project copy only after checking the pinned GitHub revision.
    source = PROJECT / 'maintenance/persist050.py'
    digest = sha256(source.read_bytes()).hexdigest()
    if digest != probe.HOOK_050 or source.is_symlink():
        raise ValueError('0.5.0 源码与对照版本不同')
    sys.path.insert(1, str(PROJECT / 'maintenance'))
    import persist050 as old
    if Path(old.__file__).resolve() != source or old.CPIO != patch.H56_CPIO_SHA256:
        raise ValueError('0.5.0 来源不符')

    refs = config.read_toml(config.ROOT / 'references.toml')
    profile, stock = patch.read_stock(PROJECT / 'acpi-dump', config.profiles(), refs)
    archive = patch._h56_archive(stock)
    payload = {'dsdt': pair(old.build(stock), patch._scmd_azal(stock)),
               'fan': pair(old.FAN, patch.FAN), 'cpio': pair(old.archive(stock), archive)}
    if not all(item['identical'] for item in payload.values()):
        raise ValueError('0.6.0 修补载荷变化，停止打包并检查实现')

    # Existing redacted stock BLS, no inference from a live or archived boot menu.
    fixtures = PROJECT / 'hfl/tests/fixtures'
    raw = menu.load(fixtures / 'menu', TARGET).stock
    before = old.render(raw, TARGET)
    after, additions = bls.render(raw, TARGET, profile, sources=config.read_toml(fixtures / 'update.toml'))
    left, right = map(bls.fields, (before, after))
    changed = sorted(k for k in left.keys() | right.keys() if left.get(k) != right.get(k))
    args = boot.relevant_args(right['options'])
    if (additions or changed != ['initrd', 'title'] or args != [*old.TDX.split(), 'iommu=pt']
            or before.replace(old.TITLE.encode(), bls.TITLE.encode()).replace(
                b'/' + old.TAG.encode(), b'/' + bls.TAG.encode()) != after):
        raise ValueError('启动项出现超出标题和归档路径的差异')

    fresh = (fixtures / 'fedora-45.conf').read_bytes()
    try:
        old.render(fresh, TARGET)
    except ValueError:
        pass
    else:
        raise ValueError('0.5.0 缺参行为变化')
    new, required = bls.render(fresh, TARGET, profile, sources=config.read_toml(fixtures / 'install.toml'))
    if required != ('iommu=pt',) or new != after:
        raise ValueError('0.6.0 缺参预演与已继承的目标不一致')

    return {
        'mode': 'offline-comparison', 'can_write': False, 'version': __version__,
        'baseline': '0.5.0', 'baseline_commit': COMMIT, 'baseline_sha256': digest,
        'profile': profile['id'], 'stock_tables': len(refs[profile['id']]), 'payload': payload,
        'bls': {'source': 'fixture', 'target': TARGET, 'changed_fields': changed,
                'title_suffix': [old.TITLE.strip(), bls.TITLE.strip()],
                'early_archive': [f['initrd'].split()[0] for f in (left, right)],
                'same_options': left['options'] == right['options'], 'relevant_args': args,
                'missing_pt': ['reject', 'requires_separate_consent']},
    }


if __name__ == '__main__':
    if not sys.flags.isolated or len(sys.argv) > 2:
        raise SystemExit(2)
    sys.path.insert(0, str(Path(sys.argv[1]).resolve() if sys.argv[1:] else PROJECT))
    print(json.dumps(compare(), sort_keys=True, indent=2))
