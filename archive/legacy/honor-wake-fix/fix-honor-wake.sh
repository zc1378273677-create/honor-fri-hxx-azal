#!/usr/bin/env bash
set -euo pipefail

# HONOR FRI-HXX / Fedora: persist iommu=pt for installed and future kernels.
action=${1:---apply}
case "$action" in
    --apply|--status|--undo) ;;
    *) echo 'Usage: sudo bash fix-honor-wake.sh [--apply|--status|--undo]' >&2; exit 2 ;;
esac
[[ $# -le 1 ]] || exit 2
[[ $EUID -eq 0 ]] || { echo '请用 sudo bash 运行本脚本。' >&2; exit 1; }
source /etc/os-release
[[ ${ID:-} == fedora && $(cat /sys/class/dmi/id/sys_vendor) == HONOR && $(cat /sys/class/dmi/id/product_name) == FRI-HXX ]] || {
    echo '此脚本仅适用于 Fedora 上的 HONOR FRI-HXX。' >&2; exit 1;
}
command -v grubby >/dev/null
status() {
    uname -r
    echo '当前启动的 IOMMU 参数：'
    tr ' ' '\n' < /proc/cmdline | grep -E '^(iommu|amd_iommu|intel_iommu|iommu\.passthrough)=' || true
    echo '后续内核默认配置：'
    grep -H 'iommu=pt' /etc/kernel/cmdline /etc/default/grub || true
    echo '已安装内核启动项：'
    grubby --info=ALL | grep -E '^(kernel|args)='
    journalctl -b -k --no-pager -g 'Default domain type|IO_PAGE_FAULT|persistent internal error|Identify namespace failed' || true
}
if [[ $action == --status ]]; then status; exit 0; fi
# Keep a unique backup before each change, including bootloader environment.
install -d -m 700 /var/backups/honor-wake-fix
backup=$(mktemp -d /var/backups/honor-wake-fix/backup.XXXXXXXX)
chmod 700 "$backup"
for path in /etc/default/grub /etc/kernel/cmdline /boot/loader/entries /boot/grub2/grubenv; do
    if [[ -e $path ]]; then cp -a --parents "$path" "$backup/"; fi
done
grubby --info=ALL > "$backup/kernel-before.txt"
echo "备份目录：$backup"
if [[ $action == --apply ]]; then
    echo '添加 iommu=pt；部分设备的 DMA 内存隔离保护会减弱。'
    grubby --update-kernel=ALL --args='iommu=pt'
    grep -qw 'iommu=pt' /etc/kernel/cmdline
    grep '^GRUB_CMDLINE_LINUX=' /etc/default/grub | grep -qw 'iommu=pt'
else
    grubby --update-kernel=ALL --remove-args='iommu=pt'
fi
# Verify every installed entry as well as the future-kernel command line.
grubby --info=ALL | python3 -c '
import shlex, sys
expected = sys.argv[1] == "--apply"
rows = [line.strip()[5:] for line in sys.stdin if line.startswith("args=")]
if not rows:
    sys.exit("未能读取启动项，请检查备份和配置。")
for row in rows:
    args = shlex.split(row)
    tokens = args[0].split() if len(args) == 1 else args
    if ("iommu=pt" in tokens) != expected:
        sys.exit("启动项验证未通过，请检查 grubby --info=ALL。")
' "$action"
echo '配置更新并验证完成。保存工作后手动重启，再合盖唤醒验证。'
