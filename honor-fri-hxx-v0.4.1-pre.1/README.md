# HONOR FRI-HXX Linux Fixes · v0.4.1-pre.1

Fedora 45 x86_64 配置预发布。一个独立 GRUB 条目同时加载 AZAL + SCMD（与 v0.3 RC1 相同的 DSDT）和 `iommu=pt`。没有旧版本依赖。仅支持 HONOR FRI-HXX / FRI-HXX-PCB / BIOS 1.15、原厂 DSDT SHA256 `55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287`。同机型表不同也拒绝，请勿跳过检查。非官方、本机实验，未在其他设备验证。

**取舍**：`iommu=pt` 让默认 DMA 域使用直通，可能降低部分设备的 DMA 隔离能力。适合已有 NVMe/IOMMU 慢唤醒症状且接受该取舍的用户；需要严格隔离时勿安装。原项无该参数时仅给实验项添加一次，原有一个则保留，冲突策略拒绝处理。ACPI 覆盖可能标记内核 taint，影响音频、待机及 AOD 通信。无需且不建议为了此包关闭安全机制。

## 使用前

备份数据，验证外部救援介质及可手动选择的原始 GRUB 启动项。使用独立 /boot、可见菜单、原厂 saved_entry、Fedora 标准单 initrd BLS。仅在运行对应原厂内核时操作；使用 v0.2 / v0.3 的用户先手选相同内核的原厂条目，不叠加。UKI、锁定内核、隐藏菜单、非空 tuned 自定义参数、非标准条目均不支持。确认 GRUB 不会自动保存手动选择。Python 3.10+、grubby、grub2-editenv、restorecon。请先审查脚本。默认 preview 只读。

```bash
sha256sum -c SHA256SUMS
python3 -B -m unittest -v
sudo /usr/bin/python3 -I -B honor.py preview
```

仅在预览成功、确认有恢复能力并接受 DMA 取舍后：

```bash
sudo /usr/bin/python3 -I -B honor.py install --accept-dma-risk --recovery-tested
sudo grubby --info=ALL
sudo grub2-editenv - list
```

核实 saved_entry 仍为原厂、无 next_entry，实验条目仅一个 iommu=pt，专用 CPIO 在原 initramfs 之前。工具不改原启动项、不自动重启。文件写入中断可留下部分文件，检查失败不要启动实验项。保存工作后手动选择 `[HONOR 0.4.1-pre.1 TEST]`，不要按序号选。启动后：

```bash
sudo /usr/bin/python3 -I -B honor.py status
journalctl -b -k -g 'Default domain type|Table Upgrade|SCMD|AZAL|IO_PAGE_FAULT|ACPI Error'
```

确认实验 DSDT 和单一参数，检查实际 IOMMU 域、音频、触控板和短时睡眠恢复。status 不能区别同参数的 v0.3 RC1。禁止用未定义的 AOD 命令验证。遇到异常手动重启选原厂入口。回到安装所用的同版本原厂内核、确认原始条目仍是默认后执行：

```bash
sudo /usr/bin/python3 -I -B honor.py remove
```

撤销仅移除这两个内容匹配的实验文件。原项已有的参数不删除。内核、固件升级前先清理；不自动迁移。默认项、表摘要或文件改变时停止，先人工核查。勿上传生成的 CPIO、固件、真实启动项和未脱敏日志。

## 证据边界

慢唤醒绕行来自此前 FRI-HXX 用户长期验证；v0.3 + 已有 iommu=pt 在 7.3.8-300.fc45.x86_64 上观察到两类 ACPI 错误消失，音频运行时进入 D3cold，ZCMD 依次执行八组读写。T7/T8 未复现正常电量下的密集唤醒。极低电量与调试同时开启时曾反复恢复，原因未定。未证明节电或真实 AOD 功能收益。v0.4 新建条目的首次启动、原厂无参数的独立设备和其他内核尚待验证。请只发布本源码目录。参考 [内核参数](https://docs.kernel.org/admin-guide/kernel-parameters.html)、[ACPI 覆盖](https://docs.kernel.org/admin-guide/acpi/initrd_table_override.html)。

## v0.4.1-pre.1 · AMD 诊断视图

`python3 -I -B diagnose.py` 查看本次启动中当前账户可读的错误，AMD 上仅隐藏内核消息 `virt/tdx: TDX not supported by the host platform`，显示过滤计数。`python3 -I -B diagnose.py --raw` 对照。无需安装或重启；不改变 journalctl、dmesg 或开机画面。已有 v0.3/v0.4 的用户只为此功能无需新建启动项。保留所有其他 TDX 和 ACPI 错误。依据：[Linux 7.3 TDX 主机检查](https://github.com/torvalds/linux/blob/v7.3/arch/x86/virt/vmx/tdx/tdx.c#L1231)。本版本使用独立条目前缀，不负责清理旧版条目。
