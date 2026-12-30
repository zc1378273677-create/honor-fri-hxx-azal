"""Check the reviewed artifacts and their sources, without installing or importing HFL."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
APP = HERE.parent / 'hfl'
BUNDLE = 'HFL-0.6.0.zip'
SHA = '70728c7df7d06987c6c8223bcd40db9787a03eecb66d85eea472f74f3405d0b4'
FILES = ('hfl', 'honor-fix-linux-0.6.0-10.fc45.noarch.rpm',
         'honor-fix-linux-0.6.0-10.fc45.src.rpm', 'hfl-0.6.0-vs-0.5.0.json')


def check(ok, what):
    if not ok:
        raise SystemExit('Unexpected release data: ' + what)


def verify():
    blob = (HERE / BUNDLE).read_bytes()
    check(sha256(blob).hexdigest() == SHA, BUNDLE)
    with ZipFile(BytesIO(blob)) as delivery:
        prefix = 'HFL-0.6.0/'
        names = [prefix + name for name in (*FILES, 'SHA256SUMS', '对比说明.txt')]
        check(delivery.namelist() == names and delivery.testzip() is None, 'bundle paths')
        payloads = {name: delivery.read(prefix + name) for name in FILES}
        lines = ''.join(f'{sha256(data).hexdigest()}  {name}\n' for name, data in payloads.items())
        check(delivery.read(prefix + 'SHA256SUMS') == lines.encode(), 'inner checksums')
        check((HERE / 'SHA256SUMS').read_bytes() == (lines + f'{SHA}  {BUNDLE}\n').encode(), 'checksums')
    check(payloads[FILES[-1]] == (APP / 'comparison.json').read_bytes(), 'comparison')
    paths = [*APP.glob('*.py'), *APP.glob('profiles/*.toml'), *APP.glob('notices/*'),
             *APP.glob('ui/*'), APP / 'comparison.json', APP / 'references.toml']
    expected = {p.relative_to(HERE.parent).as_posix(): p.read_bytes() for p in paths}
    expected['__main__.py'] = (b'from hfl.__main__ import main\n'
                               b'raise SystemExit(main(version="0.6.0-10.fc45"))\n')
    with ZipFile(BytesIO(payloads['hfl'])) as app:
        check(app.testzip() is None, 'application checksum')
        check(sorted(f.filename for f in app.infolist() if not f.is_dir()) == sorted(expected), 'application files')
        for name, content in expected.items():
            check(app.read(name) == content, name)
    print('Verified HFL v0.6.0 ZIP, manifest, report, and application against the tagged sources.')


if __name__ == '__main__':
    verify()
