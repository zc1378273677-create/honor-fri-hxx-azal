#!/usr/bin/bash
# Unprivileged Fedora 45 build. Never install the result or run a boot tool.
set -euo pipefail
(( EUID != 0 )) || { echo '请使用普通用户构建' >&2; exit 1; }
cd -- "$(dirname -- "$0")/../.."
spec=hfl/packaging/honor-fix-linux.spec
name=$(rpmspec -q --srpm --qf '%{NAME}-%{VERSION}' "$spec")
work=$(mktemp -d /tmp/hfl-build.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
mkdir -p "$work"/{SOURCES,tmp}
[[ $# -eq 0 || ( $# -eq 1 && $1 == --verify-reference ) ]] || exit 2
policy=io.github.zc1378273677-create.hfl.repair.policy
# The public build validates the recorded result; only an explicit maintainer
# check may replay the historical samples, and never on the running machine.
version=$(rpmspec -q --srpm --qf '%{VERSION}' "$spec")
report="hfl-$version-vs-0.5.0.json"
echo 'd3bf1c3d443b0e29aff2d6ef70a2dd7d5a16ca0f51b3832b1c04b035126889d7  hfl/comparison.json' | sha256sum -c -
if (( $# )); then
    /usr/bin/python3 -I -B hfl/packaging/compare050.py > "$work/measurement.json"
    cmp hfl/comparison.json "$work/measurement.json"
fi
export LC_ALL=C TZ=UTC
out=$PWD/hfl/dist/v$version
mkdir -p "$out"
# Explicit source list: no dumps, user data, installed hooks or test fixtures.
tar --sort=name --owner=0 --group=0 --numeric-owner --transform="s,^,$name/," \
    -czf "$work/SOURCES/$name.tar.gz" hfl/*.py hfl/profiles/*.toml hfl/references.toml \
    hfl/ui/{hfl.svg,laptop.svg,style.css} hfl/packaging/{io.github.zc1378273677_create.HFL.desktop,hfl-verify,hfl-repair,"$policy"} \
    hfl/comparison.json hfl/notices/{FRIFAN.dsl,COPYING.GPL-2.0,NOTICE.md}
rpmbuild -ba --define "_buildhost localhost" --define "_topdir $work" --define "_tmppath $work/tmp" "$spec"
# Extract, never install. The standalone command is byte-for-byte the RPM payload.
base=$PWD
(
    cd "$work"
    appid=io.github.zc1378273677_create.HFL
    printf '%s\n' /usr/bin/hfl /usr/libexec/hfl-repair /usr/libexec/hfl-verify "/usr/share/applications/$appid.desktop" \
        "/usr/share/icons/hicolor/scalable/apps/$appid.svg" "/usr/share/polkit-1/actions/$policy" > expected
    for part in '' /COPYING.GPL-2.0 /FRIFAN.dsl /NOTICE.md; do
        echo "/usr/share/licenses/honor-fix-linux$part" >> expected
    done
    sort -o expected expected
    rpm -qpl RPMS/noarch/*.rpm | diff -u expected -
    test -z "$(rpm -qp --scripts --triggers RPMS/noarch/*.rpm)"
    rpm2cpio RPMS/noarch/*.rpm | cpio -id --quiet './usr/bin/hfl'
    ./usr/bin/hfl --version
    ./usr/bin/hfl compare --json > measured.json
    cmp "$base/hfl/comparison.json" measured.json
    if (( $# )); then
        /usr/bin/python3 -I -B "$base/hfl/packaging/compare050.py" usr/bin/hfl > measured-rpm.json
        cmp measured.json measured-rpm.json
    fi
    install -m 0644 measured.json "$out/$report"
    install -m 0755 usr/bin/hfl "$out/hfl"
    install -m 0644 RPMS/noarch/*.rpm SRPMS/*.rpm "$out/"
    rpms=(RPMS/noarch/*.rpm SRPMS/*.rpm)
    cd "$out"
    files=(hfl "${rpms[@]##*/}" "$report")
    sha256sum "${files[@]}" > SHA256SUMS
    # The archive contains a self-contained checksum list for its four payloads.
    ./hfl compare > "$work/对比说明.txt"
    /usr/bin/python3 -I -B - "$work" "HFL-$version" "${files[@]}" <<'PY'
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

work, name, *files = sys.argv[1:]
with ZipFile(Path(work) / 'bundle.zip', 'w', compression=ZIP_DEFLATED) as bundle:
    for src in [*map(Path, files), Path('SHA256SUMS'), Path(work) / '对比说明.txt']:
        bundle.write(src, name + '/' + src.name)
PY
    install -m 0644 "$work/bundle.zip" "HFL-$version.zip"
    sha256sum "HFL-$version.zip" >> SHA256SUMS
)
