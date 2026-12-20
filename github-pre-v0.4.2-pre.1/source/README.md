# HONOR FRI-HXX Linux Fixes · 0.4.2-pre.1

[English](README.en.md) · [验证范围 / Evidence](VALIDATION.md)

非官方、本机限定的源码预发布。**TDX 模式已在一台匹配设备上完成安装、启动及一次短时挂起恢复；基础模式与卸载仅模拟。** 从正在运行的原厂 DSDT 本地生成未压缩 newc 归档，新增一个独立 BLS 条目，不需要安装旧版，不写 BIOS、不替换原 initramfs、不改默认项、不自动重启。只为新条目保留或补一个 `iommu=pt`。旧版均可保留，不能叠加表覆盖。

| 模式 | 菜单标题后缀 | 处理 |
|---|---|---|
| 默认 | `[HONOR 0.4.2-pre.1 TEST]` | GP17.AZAL、SCMD 转发、IOMMU 直通 |
| `--tdx` | `[HONOR 0.4.2-pre.1 TDX TEST]` | 以上 + `initcall_blacklist=tdx_enable`，对应 0.4.1.5 的运行策略 |

两个模式共用本版本唯一安装位置，二选一。切换需先回原厂撤销本版，再重新预览。TDX 开关跳过整个 Intel TDX host 初始化，不是日志过滤，不用于 Intel。默认模式仍可能看到原生 TDX 提示。`iommu=pt` 来自本机用户处理慢唤醒的绕行，可能减弱 DMA 隔离。ACPI 覆盖可能标记内核 taint，影响音频、电源管理及 AOD 通信。需要严格隔离或不能接受启动风险时不要安装。

## 前提

- 仅 HONOR FRI-HXX / FRI-HXX-PCB / BIOS 1.15 / AuthenticAMD，Fedora 45 `7.3.8-300.fc45.x86_64`。严格校验原厂 DSDT 和 SSDT13，不代表验证了所有固件表。内核或表不同即停止。
- UEFI、Secure Boot 已关闭、lockdown 为 none、支持 ACPI 表升级；不要为本工具降低安全设置。独立 `/boot`、传统 GRUB BLS、标准 ASCII Fedora 单 initrd、无额外 tuned 参数或已有 initcall 黑名单。非 UKI。TDX 模式另要求 KALLSYMS 和唯一精确的小写 `t tdx_enable`。
- 备份重要数据，实测外部救援介质、可见 GRUB 菜单和不带 TEST 的同内核原厂项。确认它是 saved_entry，未设置一次性启动，不会自动保存手选项。需要 Python 3.10+、grubby、grub2-editenv、restorecon、journalctl。不要与内核更新并行操作。

## 分阶段使用

先审阅源码，在解压目录普通用户执行。校验和只能验证一致性，不是签名。

```bash
sha256sum -c SHA256SUMS
python3 -B -m unittest -v
sudo /usr/bin/python3 -I -B honor.py status
```

`status` 分开报告实时表、参数、内核日志和本版文件匹配情况；不证明所选菜单标题。旧版 Rev 4 环境可查状态，**不能直接安装**。先手动选择原厂入口。以下示例选择 TDX；若用默认模式，预览和安装两处都去掉 `--tdx`。

```bash
sudo /usr/bin/python3 -I -B honor.py preview --tdx
```

预览只读。出现 STOP、已有安装或未知配置时先核查，不要绕过检查。仅预览符合预期、已验证救援且接受风险时，才执行写入：

```bash
sudo /usr/bin/python3 -I -B honor.py install --tdx --accept-dma-risk --recovery-tested
sudo grubby --info=ALL
sudo grub2-editenv - list
```

核实原厂仍默认、无 next_entry，原有入口均在。仅新增 `honor-042pre1-<原厂ID>.conf` 和 `/boot/honor-042pre1-<内核>.cpio`。新条目专用 CPIO 在原 initramfs 前，只有一个 `iommu=pt`，仅 TDX 模式一个跳过参数。核实后手选对应标题，不按序号。安装后检查失败时尝试撤销本次新增文件，断电或文件改变时不保证自动恢复。

```bash
sudo /usr/bin/python3 -I -B honor.py status
sudo journalctl -b -k -g 'Table Upgrade|AZAL|SCMD|Default domain type|IO_PAGE_FAULT|virt/tdx|tdx_enable'
sudo journalctl -b -p err --no-pager
```

核对 Rev 4 对应表、Passthrough、AZAL.PWRS 和原生日志。仅命令行回显不证明跳过；`explicit skip=True` 指内核明确记录跳过。核验音频、输入、虚拟化工作流、短时合盖后再做过夜测试。不要公开真实启动项、固件、CPIO 或未脱敏日志。

## 回退

异常时手选原厂，必要时使用已验证的救援介质。回到相同内核原厂环境、默认仍为原厂，在升级内核或 BIOS **之前**执行：

```bash
sudo /usr/bin/python3 -I -B honor.py remove
sudo grubby --info=ALL
sudo grub2-editenv - list
```

自动匹配两种模式，仅删除本版内容匹配的文件，先条目后归档；其他 BLS 引用该归档时停止。依赖原厂条目仍可重建，不自动迁移，不负责卸载旧版本。文件、默认项或固件变化时保留现场人工核查，不要通配删除。
