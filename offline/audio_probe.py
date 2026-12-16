"""Read-only GP17 audio snapshot; does not open any sound device."""
import json
import platform
from pathlib import Path


def attr(path):
    try:
        return path.read_text().strip()
    except OSError:
        return None


def snapshot():
    bridges = [p.resolve() for p in Path('/sys/bus/pci/devices').iterdir()
               if attr(p/'firmware_node/path') == r'\_SB_.PCI0.GP17']
    if len(bridges) != 1:
        raise SystemExit('Expected exactly one GP17 bridge')
    bridge, = bridges
    devices = {}
    for p in sorted(bridge.glob('????:??:??.?')):
        if attr(p/'class') not in ('0x040300', '0x048000'):
            continue
        row = {key: attr(p/key) for key in ('vendor', 'device', 'class', 'revision',
               'firmware_node/path', 'power/runtime_status', 'power_state',
               'power/control', 'd3cold_allowed')}
        row['driver'] = (p/'driver').resolve().name if (p/'driver').exists() else None
        row['cards'] = sorted(c.name for c in Path('/sys/class/sound').glob('card*')
                              if p in c.resolve().parents)
        slot, fn = p.name.split(':')[-1].split('.')
        row['candidate_ADR'] = hex(int(slot, 16) << 16 | int(fn, 16))
        devices[p.name] = row
    return {'kernel': platform.release(), 'bridge': bridge.name,
            'bus_decimal': attr(bridge/'secondary_bus_number'), 'audio': devices}


if __name__ == '__main__':
    print(json.dumps(snapshot(), indent=2))
