"""Read only DSDT, SSDT instances and FACP. Never execute or export AML."""
from collections import Counter
from hashlib import sha256
import re
from struct import Struct


TABLE_NAME = re.compile(r'(DSDT|SSDT|FACP)([1-9][0-9]{0,2})?')
# ACPI common header. The checksum byte is checked as part of the entire table.
TABLE_HEADER = Struct('<4sIBx6s8sI4sI')
# ACPICA's printed fields after signature and length, with padding removed.
PRINTED_HEADER = re.compile(
    r'v[0-9]{2,3} [A-Z0-9_]{1,6} [A-Z0-9_]{1,8} (?P<oem_revision>[0-9A-F]{8}) [A-Z0-9_]{1,4} [0-9A-F]{8}')

# Only the two changed tables, not a second collection. Shared by 0.5.0 and FAN01.
OVERLAY = {
    'DSDT': {'size': 70413, 'header': 'v02 HONOR EDK2 00000004 ACPI 00040000',
             'sha256': 'a28d3d4d06ae50014f3a252c1c59fa59b45a21755f80a8bb4b92ec6f5c62b450'},
    'SSDT26': {'size': 242, 'header': 'v02 FRIHXX FRIFAN01 00000001 INTL 20260930',
               'sha256': '3452d14c0b35fb5d41349d25074617b7b1bf71bddfa6c38ce301c9c31e80f679'},
}


def inventory(directory, *, dump=False):
    """Only metadata may enter a diagnostic report."""
    return read_tables(directory, dump=dump)[0]


def read_tables(directory, *, dump=False):
    """Keep the exact DSDT bytes hashed in this pass, never reopen a dump by name."""
    dsdt = None
    sizes, headers, hashes, invalid = {}, {}, {}, []
    revision = None
    for path in sorted(directory.iterdir()):
        if dump and path.suffix.lower() != '.dat':
            continue
        name = path.stem.upper() if dump else path.name
        if not name.startswith(('DSDT', 'SSDT', 'FACP')):
            continue
        if not TABLE_NAME.fullmatch(name):
            raise ValueError('无法识别的 ACPI 表实例名')
        if name in sizes or path.is_symlink() or not path.is_file():
            raise ValueError(f'重复或非常规表文件：{name}')
        sizes[name] = path.stat().st_size
        try:
            data = path.read_bytes()
        except OSError:
            continue  # Unreadable is not absent, nor a successful comparison.
        if len(data) < TABLE_HEADER.size or len(data) != sizes[name] or sum(data) % 256:
            invalid.append(name)
            continue
        sig, length, version, oem, label, rev, creator, build = TABLE_HEADER.unpack_from(data)
        if sig != name[:4].encode() or length != len(data):
            invalid.append(name)
            continue
        oem, label, creator = (v.split(b'\0', 1)[0].strip().decode('ascii', 'replace')
                               for v in (oem, label, creator))
        fields = f'v{version:02d} {oem} {label} {rev:08X} {creator} {build:08X}'
        headers[name] = fields if PRINTED_HEADER.fullmatch(fields) else None
        hashes[name] = sha256(data).hexdigest()
        if name == 'DSDT':
            dsdt, revision = data, rev
    dynamic = directory / 'dynamic'
    if dynamic.is_symlink():
        raise ValueError('不跟随动态表目录符号链接')
    tables = {'sizes': sizes, 'headers': headers, 'sha256': hashes, 'invalid_headers': invalid,
              'dsdt_oem_revision': revision,
              'dynamic': any(dynamic.iterdir()) if not dump or dynamic.is_dir() else False}
    return tables, dsdt


def reference(profile, references):
    ref = references.get(profile['id'], {})
    count = profile['acpi']['ssdt_count']
    if not isinstance(ref, dict) or len(ref) != count + 2:
        return {}
    names = {'DSDT', 'FACP'} | {f'SSDT{i}' for i in range(1, count + 1)}
    if ref.keys() != names or not all(
            isinstance(v, dict) and v.keys() == {'size', 'header', 'sha256'}
            and isinstance(v['header'], str) and PRINTED_HEADER.fullmatch(v['header'])
            and type(v['size']) is int and v['size'] >= TABLE_HEADER.size and isinstance(v['sha256'], str)
            and re.fullmatch('[0-9a-f]{64}', v['sha256']) for v in ref.values()):
        return {}
    return ref


def layouts(profile, references):
    ref = reference(profile, references)
    result = {'historical_stock': (ref, profile['acpi']['dsdt_oem_revision'])}
    if profile['id'] == 'FRI-H56':
        result['override_050_fan01'] = (ref | OVERLAY if ref else {}, 4)
    return result


def entry_conflicts(ref, names, **columns):
    """Compare instance names and only the columns actually supplied."""
    if not ref:
        return ['缺少有效的历史表头与逐项 SHA-256 清单']
    errors = []
    if missing := ref.keys() - names:
        errors.append('缺表：' + ', '.join(sorted(missing)))
    if extra := names - ref.keys():
        errors.append('额外表：' + ', '.join(sorted(extra)))
    for field, values in columns.items():
        if drift := [n for n in ref if n in values and values[n] != ref[n][field]]:
            errors.append(f'{field} 不符：' + ', '.join(drift))
    return errors


def read_sha256sum(lines):
    """GNU untagged output only. Names are labels, never paths to open."""
    hashes = {}
    style = None
    for number, line in enumerate(lines, 1):
        row = re.fullmatch(r'([0-9a-f]{64}) [ *](/sys/firmware/acpi/tables/)?([A-Za-z0-9]+)(\.dat)?\n?', line)
        if not row:
            raise ValueError(f'第 {number} 行不是受支持的 ACPI sha256sum 记录')
        digest, directory, name, suffix = row.groups()
        if suffix:
            name = name.upper()
        if ((directory and suffix) or (style and style != (directory, suffix))
                or not TABLE_NAME.fullmatch(name) or name in hashes):
            raise ValueError(f'第 {number} 行表名无效、重复或混用不同路径格式')
        hashes[name] = digest
        style = (directory, suffix)
    if not hashes:
        raise ValueError('未收到 sha256sum 记录，请检查上游命令是否成功')
    return hashes


def conflicts(tables, ref, revision):
    """Contradictions in visible evidence only. Not a positive digest check."""
    if tables is None:
        return ['无法枚举 ACPI 表']
    sizes, hashes = tables['sizes'], tables['sha256']
    headers = tables.get('headers', {})
    errors = entry_conflicts(ref, sizes.keys(), size=sizes, header=headers, sha256=hashes)
    if tables['dynamic']:
        errors.append('存在动态表，不能按静态样本判断')
    if tables['invalid_headers']:
        errors.append('签名、表长或校验和异常：' + ', '.join(tables['invalid_headers']))
    if 'DSDT' in hashes and tables['dsdt_oem_revision'] != revision:
        errors.append('DSDT OEM Revision 不符')
    if headers.keys() != hashes.keys():
        errors.append('可读表的表头和摘要未成对')
    return errors


def journal_comparison(groups, ref):
    """ACPICA does not log sysfs instance numbers. Compare a multiset, not positions."""
    if not groups or not ref:
        return None
    seen = Counter((header, size) for header, sizes in groups.items() for size in sizes)
    missing = []
    for name, row in ref.items():
        key = (name[:4] + ' ' + row['header'], row['size'])
        if seen[key]:
            seen[key] -= 1
        else:
            missing.append(name)
    return {'matched': len(ref) - len(missing), 'missing': missing, 'extra': seen.total()}


def digest_summary(ref, hashes, errors):
    matches = None
    if ref and hashes is not None:
        matches = sum(hashes.get(n) == row['sha256'] for n, row in ref.items())
    return {'expected': len(ref) or None, 'sha256_matches': matches, 'conflicts': errors}


def compare_sums(hashes, profile, references):
    # An external list cannot supply headers, journal entries or a table_status.
    return {label: digest_summary(ref, hashes, entry_conflicts(ref, hashes.keys(), sha256=hashes))
            for label, (ref, _) in layouts(profile, references).items()}


def compare_layout(tables, ref, revision, groups):
    """Keep content evidence independent of journal coverage and boot policy."""
    errors = conflicts(tables, ref, revision)
    summary = digest_summary(ref, tables['sha256'] if tables is not None else None, errors)
    sizes = None
    status = 'not_checked'
    if tables is not None and ref:
        sizes = sum(tables['sizes'].get(n) == row['size'] for n, row in ref.items())
        status = 'match' if summary['sha256_matches'] == len(ref) else 'incomplete'
        if errors:
            status = 'mismatch'
    return summary | {'table_status': status, 'size_matches': sizes, 'journal': journal_comparison(groups, ref)}


def compare(tables, profile, references, log=None):
    groups = (log or {}).get('table_headers')
    return {label: compare_layout(tables, ref, revision, groups)
            for label, (ref, revision) in layouts(profile, references).items()}


def stock_errors(tables, comparisons):
    """Only the complete historical set can pass the original table check."""
    errors = comparisons['historical_stock']['conflicts'].copy()
    if tables:
        unreadable = tables['sizes'].keys() - tables['sha256'].keys() - set(tables['invalid_headers'])
        if unreadable:
            errors.append(f'{len(unreadable)} 张表正文不可读，不能用长度或日志替代摘要')
    return errors


def compare_dump(tables, profiles, references):
    comparisons = {p['id']: compare(tables, p, references) for p in profiles}
    issues = {name: stock_errors(tables, result) for name, result in comparisons.items()}
    return comparisons, issues
