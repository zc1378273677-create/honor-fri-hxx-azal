"""In-memory patch core. Keep offline previews separate from the running firmware input."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from . import acpi, bls, boot, live
from .initramfs import ImageError, inspect as inspect_image
from .matcher import validate_profiles


H56_FIXES = {'scmd_azal', 'hfn0_readonly', 'gpio_ignore_wake', 'skip_tdx', 'iommu_pt'}
H56_CPIO_SHA256 = '81bde94b748996104777b6b6d457fdeb17f483264b64ef16b7e2f1a4021d7065'
# Read-only HFN0 from acpi-fan/FRIFAN.dsl, not a firmware DSDT.
FAN = bytes.fromhex(
    '53534454f200000002f746524948585846524946414e303101000000494e544c30092620a00a0015'
    '5c47464e53080110420c5c5f53425f5b82490b48464e30085f4849440c41d00c0b085f5549440014'
    '155f53544100a00c5b125c47464e5300a40a0fa400144c085f4653540870120d03000cffffffff0c'
    'ffffffff60705c47464e5311060a0802080061a00992938e610a03a460a00a929387610b0001a460'
    'a00b9293838861000000a460a01092939e610a030afd0011030afda4607083886101006270838861'
    '0a020063a00c9193620aff93630affa4607d79630a08006264a00e9294640b1027706488600a0200'
    'a460'
)


@dataclass(frozen=True, repr=False)
class Candidate:
    reference: str
    archive: bytes
    entry: bytes
    system_additions: tuple[str, ...]
    source_stage: str | None = None
    initramfs: dict | None = None
    entry_only: bool = False

    def summary(self):
        """Do not serialize AML, root UUID, machine ID or the full command line."""
        entry = bls.fields(self.entry)
        result = {
            'reference': self.reference, 'target': entry['version'], 'system_additions': self.system_additions,
            'cpio': {'size': len(self.archive), 'sha256': sha256(self.archive).hexdigest()},
            'bls': {'initrd': entry['initrd'].split(), 'relevant_args': boot.relevant_args(entry['options'])},
        }
        if self.source_stage is not None:
            action = 'inherited' if self.source_stage == 'update' else 'preserve'
            if 'iommu=pt' in self.system_additions:
                action = 'would_persist_entry' if self.entry_only else 'would_add'
            result['sources'] = {'stage': self.source_stage, 'iommu_pt': action}
        if self.initramfs is not None:
            result['initramfs'] = self.initramfs
        return result


def _scmd_azal(stock):
    """FRI-H56 only, after the entire stock set has matched."""
    data = bytearray(stock)
    for offset in (0x5a8, 0x5be, 0x5d4, 0x762):
        if data[offset:offset + 4] != b'SCMD':
            raise ValueError('SCMD 引用不符')
        data[offset] = ord('Z')
    data += b'\x10\x1e\x5c\x2f\x03_SB_PCI0GP17\x5b\x82\x0cAZAL\x08_ADR\x0a\x06'
    data += b'\x10\x12\x5c_SB_\x14\x0bSCMD\x00\x5cZCMD'
    data[4:8] = len(data).to_bytes(4, 'little')
    data[24:28] = (4).to_bytes(4, 'little')
    data[9] = (data[9] - sum(data)) % 256
    return bytes(data)


def _cpio(files):
    """Reproduce v0.5.0 newc ordering, modes, inode numbers and zero padding."""
    out = bytearray()
    items = [(n, 0o40755, b'') for n in ('kernel', 'kernel/firmware', 'kernel/firmware/acpi')]
    items.extend(('kernel/firmware/acpi/' + name, 0o100600, data) for name, data in files)
    items.append(('TRAILER!!!', 0, b''))
    for num, (name, mode, body) in enumerate(items, 1):
        fields = (num, mode, 0, 0, 2 if mode == 0o40755 else 1, 0, len(body), 0, 0, 0, 0, len(name) + 1, 0)
        out.extend(('070701' + ''.join(f'{v:08x}' for v in fields) + name + '\0').encode('ascii'))
        out.extend(bytes(-len(out) % 4))
        out.extend(body)
        out.extend(bytes(-len(out) % 4))
    return bytes(out) + bytes(-len(out) % 512)


def _h56_archive(dsdt, *, override=False):
    # v0.5.0 persist050.archive: never patch an already upgraded DSDT twice.
    if not override:
        dsdt = _scmd_azal(dsdt)
    for name, data in (('DSDT', dsdt), ('SSDT26', FAN)):
        ref = acpi.OVERLAY[name]
        if len(data) != ref['size'] or sum(data) % 256 or sha256(data).hexdigest() != ref['sha256']:
            raise ValueError(f'{name} 输出不符合覆盖对照')
    blob = _cpio([('DSDT.aml', dsdt), ('SSDT-FRIFAN.aml', FAN)])
    if sha256(blob).hexdigest() != H56_CPIO_SHA256:
        raise ValueError('早期 CPIO 与 v0.5.0 不一致')
    return blob


def _require_h56(profile):
    if profile['id'] != 'FRI-H56' or set(profile['fixes']) != H56_FIXES:
        raise ValueError('没有适用于该机型和功能组合的修补实现')


def running_archive(profile, references, *, update, host):
    """For the locked file transaction only. No path, dump or old CPIO input."""
    validate_profiles([profile])
    _require_h56(profile)
    tables, dsdt = acpi.read_tables(Path('/sys/firmware/acpi/tables'))
    layouts = acpi.compare(tables, profile, references, host['log'])
    environment, issues = live.runtime(host | {'acpi': tables}, profile, layouts)
    if issues:
        raise ValueError('本次启动特征与实时 ACPI 表不一致')
    key = live.required_layout(environment, update=update is True)
    if not key or layouts[key]['table_status'] != 'match':
        raise ValueError('本次启动的完整 ACPI 表不符合操作要求，只有更新可沿用已核实的覆盖表')
    if not dsdt or sha256(dsdt).hexdigest() != tables['sha256']['DSDT']:
        raise ValueError('当前 DSDT 与本次读取的摘要不一致')
    return _h56_archive(dsdt, override=key == 'override_050_fan01')


def read_stock(directory, profiles, references):
    """One matched historical input for preview, local rebuild and release comparison."""
    validate_profiles(profiles)
    tables, dsdt = acpi.read_tables(directory, dump=True)
    _, issues = acpi.compare_dump(tables, profiles, references)
    matches = [p for p in profiles if not issues[p['id']]]
    if not matches:
        reasons = '；'.join(f'{name}：{errors[0]}' for name, errors in issues.items())
        raise ValueError('整组原厂表未匹配：' + (reasons or '缺少机型配置'))
    if len(matches) != 1:
        raise ValueError('多份原厂表对照匹配，不能唯一确定修补方案')
    profile = matches[0]
    _require_h56(profile)
    return profile, dsdt


def prepare(directory, raw, release, profiles, references, *, sources=None, initramfs=None):
    """Match a historical dump, not a machine. No live input, installation or migration."""
    profile, dsdt = read_stock(directory, profiles, references)
    entry, additions = bls.render(raw, release, profile, sources=sources)
    stage = sources['stage'] if sources is not None else None
    image = None
    if initramfs is not None:
        if sources is None:
            raise ImageError('检查归档链须同时提供 --sources，不能假定 GRUB 和 TuneD 变量为空')
        image = inspect_image(initramfs, release)
    entry_only = bool(additions and 'iommu=pt' in bls.fields(raw)['options'].split())
    return Candidate(profile['id'], _h56_archive(dsdt), entry, additions, stage, image, entry_only)
