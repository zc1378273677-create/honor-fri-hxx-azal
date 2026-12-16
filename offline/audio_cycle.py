"""Send 3 seconds of PCM silence to the FRI-HXX speaker, observe runtime PM."""
import datetime
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from audio_probe import snapshot

SINK = 'alsa_output.pci-0000_c1_00.6.HiFi__Speaker__sink'
HDA = '0000:c1:00.6'
ACP = '0000:c1:00.5'


def main():
    initial = snapshot()
    hda = initial['audio'][HDA]
    if hda['device'] != '0x15e3' or len(hda['cards']) != 1:
        sys.exit('Unexpected HDA configuration')
    pcm = Path('/proc/asound') / hda['cards'][0] / 'pcm0p/sub0/status'
    target = subprocess.check_output(['wpctl', 'inspect', '@DEFAULT_AUDIO_SINK@'], text=True)
    if SINK not in target or pcm.read_text().strip() != 'closed' or hda['power_state'] == 'D0':
        sys.exit('Expected idle onboard speaker as default sink')
    start = time.monotonic()
    events = []

    def observe(phase):
        devices = snapshot()['audio']
        state = [phase, pcm.read_text().splitlines()[0].strip()]
        for addr in (HDA, ACP):
            state += [devices[addr]['power/runtime_status'], devices[addr]['power_state']]
        if not events or events[-1][1:] != state:
            events.append([round(time.monotonic() - start, 3), *state])
            print(*events[-1], file=sys.stderr, flush=True)

    stamp = datetime.datetime.now().astimezone().isoformat()
    observe('before')
    with tempfile.TemporaryFile() as data:
        data.write(bytes(48000 * 2 * 2 * 3))
        data.seek(0)
        cmd = ['pw-play', '--raw', '--rate=48000', '--channels=2', '--format=s16', '--target=' + SINK, '-']
        with subprocess.Popen(cmd, stdin=data) as player:
            try:
                while player.poll() is None and time.monotonic() - start < 10:
                    observe('stream')
                    time.sleep(.1)
            finally:
                if player.poll() is None:
                    player.kill()
            if player.wait():
                sys.exit('pw-play failed or timed out')
    end = time.monotonic()
    while time.monotonic() - end < 20:
        observe('after')
        if events[-1][3] == 'suspended' and time.monotonic() - end >= 10:
            break
        time.sleep(.2)
    active = any(e[1] == 'stream' and 'RUNNING' in e[2] and e[3:5] == ['active', 'D0'] for e in events)
    print(json.dumps(dict(start=stamp, initial=initial, stream_end_s=round(end-start, 3),
                          observed_s=round(time.monotonic()-start, 3), events=events,
                          running_d0=active, suspended_after=events[-1][3]=='suspended'), indent=2))


if __name__ == '__main__':
    main()
