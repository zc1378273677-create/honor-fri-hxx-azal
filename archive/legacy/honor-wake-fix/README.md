# HONOR FRI-HXX Fedora 唤醒修复（持久配置）

本机曾在睡眠恢复时亮屏缓慢，伴随 NVMe `IO_PAGE_FAULT`、`persistent internal error` 和 `Identify namespace failed (-4)`。添加 `iommu=pt` 后曾恢复正常。

2026-11-27 在 Fedora 45、内核 `7.3.4-300.fc45.x86_64` 上，将参数写入所有内核及默认配置，重启日志确认 `Passthrough (set via kernel command line)`。该次记录尚未包含用户确认的亮屏计时。

## 一条命令

```bash
sudo grubby --update-kernel=ALL --args="iommu=pt"
```

本机 grubby 会同时更新已有内核启动项、`/etc/kernel/cmdline` 和 `/etc/default/grub`，供后续正常内核安装继承。保存工作并手动重启后生效。早期仅更新单个内核的命令无法覆盖本机后续内核安装。

## 带备份的脚本

下载仓库中的脚本后执行：

```bash
sudo bash fix-honor-wake.sh
```

状态检查：

```bash
sudo bash fix-honor-wake.sh --status
```

撤销所有启动项及默认配置中的 `iommu=pt`，然后手动重启：

```bash
sudo bash fix-honor-wake.sh --undo
```

撤销会移除该参数，包括运行脚本前已存在的同名参数。脚本备份保存在 `/var/backups/honor-wake-fix/`。备份和状态输出可能包含磁盘 UUID 等本机信息，请勿直接上传。

## 重启后验证

```bash
journalctl -b -k --no-pager -g 'Default domain type|IO_PAGE_FAULT|persistent internal error|Identify namespace failed'
```

模式应显示 `Passthrough`。再做一次合盖睡眠和开盖测试，核对实际亮屏速度及旧错误是否重现。

`iommu=pt` 是本机的兼容性绕行方案，会减弱部分设备的 DMA 内存隔离保护。仅适用于已核对症状的 HONOR FRI-HXX Fedora 机器。系统重装、启动方式变化或人为覆盖默认配置后需要重新检查。

本版脚本于 2026-12-14 整理，已通过 Bash 语法检查。核心 grubby 命令已在本机执行并确认生效，脚本包装本身尚未执行管理员修改测试。
