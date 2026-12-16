"""Private FRI-HXX experiment. No installer or system writes."""
from hashlib import sha256
from pathlib import Path
import argparse
import subprocess
import tempfile
import re

HERE = Path(__file__).resolve().parent
DUMP = HERE.parents[1] / 'acpi-dump'
STOCK = '55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287'
DMI = {'sys_vendor':'HONOR', 'product_name':'FRI-HXX', 'board_name':'FRI-HXX-PCB', 'bios_version':'1.15'}
TERM = b'\x10\x1e\x5c\x2f\x03_SB_PCI0GP17\x5b\x82\x0cAZAL\x08_ADR\x0a\x06'
MEMBER = 'kernel/firmware/acpi/DSDT.aml'
ARCHIVE = HERE / 'fri-hxx-azal-v0.2.cpio'
LIVE = Path('/sys/firmware/acpi/tables/DSDT')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def identity(root=Path('/sys/class/dmi/id')):
    for k, v in DMI.items():
        require((root/k).read_text().strip() == v, 'DMI mismatch: ' + k)


def header(data, rev):
    b = bytearray(data)
    b[4:8] = len(b).to_bytes(4, 'little')
    b[24:28] = rev.to_bytes(4, 'little')
    b[9] = (b[9] - sum(b)) % 256
    return bytes(b)


def patch(stock):
    require(sha256(stock).hexdigest() == STOCK, 'Original DSDT SHA256 mismatch')
    new = header(stock + TERM, 3)
    require(len(new) == 70394 and sum(new) % 256 == 0, 'Bad size or checksum')
    require([i for i, (a,b) in enumerate(zip(stock,new)) if a != b] == [4,9,24], 'Unexpected diff')
    require(header(new[:-31], 2) == stock, 'Round trip failed')
    return new


def archive(aml):
    # Deterministic uncompressed newc, no host paths, uid, gid or timestamps.
    buf = bytearray()
    entries = [(n, 0o40755, b'') for n in ('kernel','kernel/firmware','kernel/firmware/acpi')]
    entries += [(MEMBER, 0o100600, aml), ('TRAILER!!!', 0, b'')]
    for i, (name, mode, data) in enumerate(entries, 1):
        fields = (i,mode,0,0,2 if mode == 0o40755 else 1,0,len(data),0,0,0,0,len(name)+1,0)
        buf.extend(('070701' + ''.join(f'{n:08x}' for n in fields) + name + '\0').encode())
        buf.extend(bytes(-len(buf) % 4))
        buf.extend(data)
        buf.extend(bytes(-len(buf) % 4))
    return bytes(buf) + bytes(-len(buf) % 512)


def verify(blob, aml):
    require(blob == archive(aml), 'Unexpected archive bytes')
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        def cpio(*args):
            return subprocess.run(['cpio','--quiet',*args], cwd=tmp, input=blob,
                                  stdout=subprocess.PIPE, check=True, timeout=10).stdout
        require(cpio('-it').decode().splitlines() == ['kernel','kernel/firmware','kernel/firmware/acpi',MEMBER], 'Contents')
        raw = cpio('-i','--to-stdout',MEMBER)
        require(raw == aml, 'Extracted DSDT mismatch')
        path = Path(tmp)/'DSDT.aml'
        path.write_bytes(raw)
        tables = [DUMP/f'SSDT{i}.dat' for i in range(1,26)]
        cmd = ['acpiexec','-di','-l','-b',r'find AZAL;namespace \_SB.PCI0.GP17.AZAL 2',path,*tables]
        log = subprocess.run(cmd,cwd=tmp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                             check=True,text=True,timeout=30).stdout
        require('26 ACPI AML tables successfully' in log and 'AE_NOT_FOUND' not in log, 'Table load')
        require(log.count('Type mismatch on SCMD') == 2, 'Non-AZAL baseline changed')
        require(log.count(r'\_SB.PCI0.GP17.AZAL Device') == 1 and re.search(r'_ADR Integer.*= 0+6\b',log), 'Address')
        for node in ('_STA','_INI','_PS0','_PS3','_PR0','_PR3','PWRS'):
            require(re.search(r'\b'+node+r'\s+(Method|Package|Power)',log), node)
        for line in log.splitlines():
            if 'Error' in line or 'Warning' in line:
                print(line)
    print('Offline checks passed. DSDT:', sha256(aml).hexdigest(), 'CPIO:', sha256(blob).hexdigest())


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['build','verify','live','preflight'])
    mode = p.parse_args().mode
    identity()
    if mode == 'preflight':
        patch(LIVE.read_bytes())
        print('Live DSDT matches stock; no boot configuration checked.')
        return
    if mode == 'live':
        expected = (HERE/'patched.sha256').read_text().strip()
        digest = sha256(LIVE.read_bytes()).hexdigest()
        print('Live SHA256:',digest)
        if digest == STOCK:
            print('Stock DSDT, no AZAL override.')
            return
        require(digest == expected, 'Unknown DSDT')
        print('Experimental DSDT active; checking PCI binding.')
        devices = []
        for path in Path('/sys/bus/pci/devices').glob('*/firmware_node/path'):
            if path.read_text().strip() == r'\_SB_.PCI0.GP17.AZAL':
                dev = path.parents[1]
                require((dev/'vendor').read_text().strip() == '0x1022' and (dev/'device').read_text().strip() == '0x15e3', 'Wrong device')
                devices.append(dev.name)
        require(len(devices)==1, 'Missing or duplicate PCI binding')
        print('AZAL binding:', devices[0])
        return
    aml = patch((DUMP/'dsdt.dat').read_bytes())
    blob = archive(aml) if mode == 'build' else ARCHIVE.read_bytes()
    verify(blob, aml)
    if mode == 'build':
        with ARCHIVE.open('xb') as f:
            f.write(blob)
        with (HERE/'patched.sha256').open('x') as f:
            print(sha256(aml).hexdigest(), file=f)
    else:
        require((HERE/'patched.sha256').read_text().strip() == sha256(aml).hexdigest(), 'Digest mismatch')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise SystemExit(f'STOP: {exc}')
