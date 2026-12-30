"""Fedora initramfs check. List newc members, never unpack them to disk."""
from contextlib import ExitStack
from hashlib import file_digest
from io import BufferedReader
import os
import re
import stat
import subprocess


MAX_IMAGE = 256 << 20
MAX_OUTPUT = 512 << 20
NEWC = b'070701'
DECODERS = {
    b'\x28\xb5\x2f\xfd': ('zstd', '/usr/bin/zstd', '-dcq'),
    b'\x1f\x8b': ('gzip', '/usr/bin/gzip', '-dc'),
    b'\xfd7zXZ\0': ('xz', '/usr/bin/xz', '-dc', '--memlimit-decompress=128MiB'),
}
MICROCODE = {b'kernel/x86/microcode/AuthenticAMD.bin', b'kernel/x86/microcode/GenuineIntel.bin'}
MODULE = re.compile(rb'(?:usr/)?lib/modules/([^/]+)(?:/(.+))?')


class ImageError(ValueError):
    """No raw paths or tool output in diagnostics."""


def _run(stack, source, *argv):
    # skipcpio needs seekable input. Cap each anonymous output via RLIMIT_FSIZE.
    output = stack.enter_context(os.fdopen(os.memfd_create('hfl'), 'w+b', buffering=0))
    source.seek(0)
    try:
        proc = subprocess.run(['/usr/bin/prlimit', f'--fsize={MAX_OUTPUT}', '--', *argv],
                              stdin=source, stdout=output, stderr=subprocess.PIPE, timeout=30,
                              env={'LC_ALL': 'C', 'PATH': '/usr/bin'}, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ImageError(f'{argv[0]} 检查失败：核对工具、归档格式或大小限制') from exc
    if proc.stderr:
        raise ImageError(f'{argv[0]} 报告异常，不能确认归档完整')
    output.seek(0)
    return output


def _members(listing):
    # GNU cpio -tvn, LC_ALL=C. Device nodes have separate major/minor columns.
    for line in listing:
        kind = line[:1]
        columns = 9 if kind in (b'b', b'c') else 8
        row = line.rstrip(b'\n').split(None, columns)
        if len(row) != columns + 1 or len(row[0]) != 10:
            raise ImageError('无法判读 CPIO 清单')
        name = row[-1].removeprefix(b'./')
        if kind == b'l':
            name = name.partition(b' -> ')[0]
        if name != b'.' and any(part in (b'', b'.', b'..') for part in name.split(b'/')):
            raise ImageError('归档成员路径异常')
        if name == b'kernel/firmware/acpi' or name.startswith(b'kernel/firmware/acpi/'):
            raise ImageError('原厂 initramfs 已含 ACPI 路径，拒绝叠加')
        yield name, kind, kind == b'-' and row[4].isdigit() and int(row[4]) > 0


def _check(listing, release, early):
    modules = 0
    microcode = set()
    for name, kind, regular in _members(listing):
        if early:
            if kind == b'd' and name in (b'.', b'kernel', b'kernel/x86', b'kernel/x86/microcode'):
                continue
            if not regular or name in microcode or name not in MICROCODE | {b'early_cpio'}:
                raise ImageError('未知早期归档，只接受微码段')
            microcode.add(name)
            continue
        if name in MICROCODE or name in (b'early_cpio', b'squash-root.img', b'squashfs-root.img', b'erofs-root.img'):
            raise ImageError('主归档包含早期标记或未支持的嵌套镜像')
        match = MODULE.fullmatch(name)
        if match:
            if match[1] != release.encode('ascii'):
                raise ImageError('initramfs 含其他内核版本的模块路径')
            if regular and re.fullmatch(rb'.+\.ko(?:\.(?:xz|gz|zst))?', match[2] or b''):
                modules += 1
    if early and microcode.isdisjoint(MICROCODE):
        raise ImageError('未证实早期归档仅为微码段')
    if not early and not modules:
        raise ImageError('主归档缺少目标内核的非空模块文件')
    return modules


def _scan(stack, image, release):
    has_microcode = False
    compression = 'none'
    while True:
        magic = image.read(6)
        for prefix, (label, *cmd) in DECODERS.items():
            if magic.startswith(prefix):
                compression = label
                image = _run(stack, image, *cmd)
                magic = image.read(6)
                break
        if magic != NEWC:
            raise ImageError('不支持的 initramfs 格式或压缩方式')
        # GNU cpio stops at the first trailer. Check what remains even after the main segment.
        tail = _run(stack, image, '/usr/lib/dracut/skipcpio', '/proc/self/fd/0')
        more = os.fstat(tail.fileno()).st_size > 0
        if more and (has_microcode or compression != 'none'):
            raise ImageError('initramfs 有额外归档或非零尾段')
        listing = _run(stack, image, '/usr/bin/cpio', '-itvn', '--quiet', '-H', 'newc')
        with BufferedReader(listing) as rows:
            modules = _check(rows, release, early=more)
        if not more:
            return {'early_microcode': has_microcode, 'compression': compression, 'module_files': modules}
        has_microcode, image = True, tail


def inspect(path, release):
    """Only a local image named for the target. Never open paths from BLS text."""
    if path.name != f'initramfs-{release}.img':
        raise ImageError('镜像文件名与目标原厂 initramfs 不一致')
    try:
        with ExitStack() as stack:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            source = stack.enter_context(os.fdopen(fd, 'rb', buffering=0))
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode) or not 0 < st.st_size <= MAX_IMAGE:
                raise ImageError('须提供非空且不超过 256 MiB 的普通 initramfs 文件')
            digest = file_digest(source, 'sha256').hexdigest()
            source.seek(0)
            result = _scan(stack, source, release)
            if os.fstat(fd).st_ctime_ns != st.st_ctime_ns:
                raise ImageError('核验期间镜像发生变化')
            return result | {'size': st.st_size, 'sha256': digest}
    except OSError as exc:
        raise ImageError('无法只读检查 initramfs，请核对本地普通文件及工具环境') from exc
