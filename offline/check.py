"""FRI-HXX 1.15: offline namespace comparison only. No boot artifacts."""
import hashlib
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
DUMP = ROOT.parent / 'acpi-dump'


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def checked(path, digest):
    b = path.read_bytes()
    require(hashlib.sha256(b).hexdigest() == digest, f'Unexpected input: {path}')
    return b


def validate(path):
    b = path.read_bytes()
    require(len(b) == int.from_bytes(b[4:8], 'little') and sum(b) % 256 == 0, str(path))


def run(work, name, args):
    p = subprocess.run(args, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors='replace', timeout=30)
    (ROOT / 'build' / (name + '.log')).write_text(p.stdout)
    p.check_returncode()
    return p.stdout


def main(work):
    (ROOT / 'build').mkdir(exist_ok=True)
    dsdt = DUMP / 'dsdt.dat'
    tables = [DUMP / f'SSDT{i}.dat' for i in range(1, 26)]
    for path in [dsdt, *tables]:
        validate(path)
    stock = checked(dsdt, '55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287')
    src = checked(DUMP / 'dsdt.dsl', '9281a76a661f39e9c728d36033cb29ea718d7b160e6f2fe37cc42851990b85b8').decode()
    field = checked(tables[12], '94e5e29eeef07fd84502e981038fdd22ace2b804bfd04d2c40ecdd69b7c67674')
    require(not any(b'ZCMD' in path.read_bytes() for path in [dsdt, *tables]), 'ZCMD collision')
    require([m.start() for m in re.finditer(b'SCMD', field)] == [0xCEE, 0xE60], 'unexpected references')
    new = bytearray(field.replace(b'SCMD', b'ZCMD'))
    new[9] = (new[9] - sum(new)) % 256
    fixed = work / 'field.aml'
    fixed.write_bytes(new)
    validate(fixed)
    anchor = 'Device (GP17)\n            {\n                Name (_ADR, 0x00080001)  // _ADR: Address'
    require(src.count(anchor) == 1, 'unexpected GP17')
    candidate = src.replace(anchor, anchor + '\n                Device (AZAL) { Name (_ADR, 0x06) }')
    for label, text in [('control', src), ('audio', candidate)]:
        (work / f'{label}.dsl').write_text(text)
        result = run(work, 'compile-' + label, ['iasl', '-ve', label + '.dsl'])
        print(label, result.splitlines()[-1])
        validate(work / (label + '.aml'))
    failures = []
    (work/'late.dsl').write_text(r'''DefinitionBlock ("", "SSDT", 2, "LOCAL", "LATEAZAL", 1) {
        External (\_SB.PCI0.GP17, DeviceObj)
        Scope (\_SB.PCI0.GP17) { Device (AZAL) { Name (_ADR, 0x06) } }
    }''')
    run(work, 'compile-late', ['iasl', '-ve', 'late.dsl'])
    # Append only the compiler's complete Scope, not the External declaration.
    scope_path = b'\x5c\x2f\x03_SB_PCI0GP17'
    term = b'\x10\x1e' + scope_path + b'\x5b\x82\x0cAZAL\x08_ADR\x0a\x06'
    validate(work/'late.aml')
    require((work/'late.aml').read_bytes()[36:] == b'\xa0\x14\x00\x15' + scope_path + b'\x06\x00' + term,
            'unexpected compiler encoding')
    minimal = work / 'minimal.aml'
    def header(data):
        buf = bytearray(data)
        buf[4:8] = len(buf).to_bytes(4, 'little')
        buf[9] = (buf[9] - sum(buf)) % 256
        return bytes(buf)
    # No OEM revision change: comparison only, not an upgrade.
    candidate_bytes = header(stock + term)
    minimal.write_bytes(candidate_bytes)
    validate(minimal)
    changed = [i for i, (a, b) in enumerate(zip(stock, candidate_bytes)) if a != b]
    require(set(changed) <= {4, 5, 6, 7, 9} and header(candidate_bytes[:-len(term)]) == stock,
            'unexpected difference or round-trip failure')
    print('stock / recompiled / minimal:', len(stock), (work/'control.aml').stat().st_size,
          len(candidate_bytes), 'changed original offsets:', changed, 'appended:', len(term))
    run(work, 'disassemble-minimal', ['iasl', '-d', minimal])
    require((work/'minimal.dsl').read_text().count('Device (AZAL)') == 1, 'AZAL device count')
    late = run(work, 'late', ['acpiexec', '-di', '-l', '-b', r'find AZAL;namespace \_SB.PCI0.GP17.AZAL 2', dsdt, *tables, work/'late.aml'])
    print('late SSDT: AZAL missing:', late.count('GP17.AZAL], AE_NOT_FOUND'), 'has _PS3:', '_PS3' in late)
    require('27 ACPI AML tables successfully' in late and late.count('GP17.AZAL], AE_NOT_FOUND') == 2 and '_PS3' not in late, 'late control')
    early = run(work, 'early', ['acpiexec', '-di', '-l', '-b', r'find AZAL;namespace \_SB.PCI0.GP17.AZAL 2', dsdt, work/'late.aml', *tables])
    print('early SSDT: AZAL missing:', early.count('GP17.AZAL], AE_NOT_FOUND'), 'has _PS3:', '_PS3' in early)
    require('27 ACPI AML tables successfully' in early and 'GP17.AZAL], AE_NOT_FOUND' not in early and '_PS3' in early and '_PR3' in early, 'early control')
    for label, base, rename, audio in [('original', dsdt, False, False),
            ('control', work/'control.aml', False, False), ('field', dsdt, True, False),
            ('audio', work/'audio.aml', False, True), ('both', work/'audio.aml', True, True),
            ('minimal', minimal, False, True), ('minimal-both', minimal, True, True)]:
        ssdt = tables.copy()
        if rename:
            ssdt[12] = fixed
        result = run(work, label, ['acpiexec', '-di', '-l', '-b',
            r'find SCMD;find ZCMD;find AZAL;namespace \_SB.PCI0.GP17.AZAL 2' if audio else 'find SCMD;find ZCMD;find AZAL', base, *ssdt])
        conflict = result.count('Type mismatch on SCMD')
        missing = result.count(r'Could not resolve symbol [\_SB.PCI0.GP17.AZAL]')
        nodes = set(re.findall(r'\b(_ADR|_STA|_INI|_PS0|_PS3|_PR0|_PR3|PWRS)\s+(?:Integer|Method|Package|Power)', result))
        print(label, 'SCMD warnings:', conflict, 'AZAL missing:', missing, 'nodes:', sorted(nodes))
        if not ('26 ACPI AML tables successfully acquired and loaded' in result
                and conflict == (0 if rename else 2) and missing == (0 if audio else 2)
                and re.search(r'\\SCMD\s+Method', result)
                and (not rename or re.search(r'\\SCMD\s+Method.*Len 0060 Aml 0x', result))
                and bool(re.search(r'\\ZCMD\s+RegionField', result)) == rename
                and (not audio or (len(nodes) == 8 and re.search(r'_ADR Integer.*= 0+6\b', result)
                                   and result.count(r'\_SB.PCI0.GP17.AZAL Device') == 1))):
            failures.append(label)
    require(not failures, f'Inspect logs: {failures}')


if __name__ == '__main__':
    with TemporaryDirectory(dir=ROOT) as tmp:
        main(Path(tmp))
