from hashlib import sha256
from pathlib import Path
import argparse
import os

STOCK = '55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287'
PATCHED = 'c9e8ea7e38bd9440cc0f30de61af39bdb8455e64ea6d09b0a698c4e8c020f281'
DIGEST = 'c3ed08aa53c55ccb16fd2f705e9b1d2dc964df6330825096eadb4ea71867dcbb'
CPIO = 'fri-hxx-azal-v0.2.cpio'
LIVE = Path('/sys/firmware/acpi/tables/DSDT')
DMI = {'sys_vendor':'HONOR', 'product_name':'FRI-HXX', 'board_name':'FRI-HXX-PCB', 'bios_version':'1.15'}
MEMBER = 'kernel/firmware/acpi/DSDT.aml'
# Scope (\_SB.PCI0.GP17) { Device (AZAL) { Name (_ADR, 6) } }
TERM = bytes.fromhex('10 1e 5c 2f 03 5f 53 42 5f 50 43 49 30 47 50 31 37 5b 82 0c 41 5a 41 4c 08 5f 41 44 52 0a 06')

def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def identity(root=Path('/sys/class/dmi/id')):
    for k, v in DMI.items():
        require((root / k).read_text().strip() == v, 'DMI mismatch: ' + k)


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
    require([i for i, (a, b) in enumerate(zip(stock, new)) if a != b] == [4, 9, 24], 'Unexpected diff')
    require(header(new[:-31], 2) == stock, 'Round trip failed')
    return new


def archive(aml):
    buf = bytearray()
    entries = [(n, 16877, b'') for n in ('kernel', 'kernel/firmware', 'kernel/firmware/acpi')]
    entries += [(MEMBER, 33152, aml), ('TRAILER!!!', 0, b'')]
    for i, (name, mode, data) in enumerate(entries, 1):
        fields = (i, mode, 0, 0, 2 if mode == 16877 else 1, 0, len(data), 0, 0, 0, 0, len(name) + 1, 0)
        buf.extend(('070701' + ''.join((f'{n:08x}' for n in fields)) + name + '\x00').encode())
        buf.extend(bytes(-len(buf) % 4))
        buf.extend(data)
        buf.extend(bytes(-len(buf) % 4))
    return bytes(buf) + bytes(-len(buf) % 512)


def build(stock):
    data = patch(stock)
    require(sha256(data).hexdigest() == PATCHED, 'Patched DSDT mismatch')
    blob = archive(data)
    require(sha256(blob).hexdigest() == DIGEST, 'CPIO mismatch')
    return blob


def main():
    parser = argparse.ArgumentParser(description='Local-only FRI-HXX DSDT builder')
    parser.add_argument('mode', choices=['build','status','verify'])
    args = parser.parse_args()
    identity()
    if args.mode == 'status':
        value = sha256(LIVE.read_bytes()).hexdigest()
        if value == STOCK:
            print('Stock DSDT')
            return
        require(value == PATCHED, 'Unknown DSDT')
        devices = [f.parents[1] for f in Path('/sys/bus/pci/devices').glob('*/firmware_node/path')
                   if f.read_text().strip() == r'\_SB_.PCI0.GP17.AZAL']
        require(len(devices)==1, 'Override loaded, AZAL binding absent or ambiguous')
        dev = devices[0]
        require((dev/'vendor').read_text().strip()=='0x1022' and (dev/'device').read_text().strip()=='0x15e3', 'Unexpected PCI device')
        print('AZAL v0.2 active:', dev.name, (dev/'power_state').read_text().strip())
        return
    target = Path(__file__).resolve().with_name(CPIO)
    if args.mode == 'build':
        os.umask(0o077)
        blob = build(LIVE.read_bytes())
        with target.open('xb') as f:
            f.write(blob)
    require(sha256(target.read_bytes()).hexdigest() == DIGEST, 'Archive mismatch')
    print('Verified:', DIGEST)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(f'STOP: {exc}')
