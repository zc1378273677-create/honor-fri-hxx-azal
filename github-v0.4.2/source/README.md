# HONOR FRI-HXX · v0.4.2 · Fedora 45 / 7.3.9

[English](README.en.md) · [验证记录与固件指纹](VALIDATION.md)

本版只适配 `7.3.9-300.fc45.x86_64`。它从本机原厂 DSDT 生成 ACPI 覆盖表，补充 `GP17.AZAL` 节点和 `SCMD` 转发，新增一个供手动选择的 GRUB 测试项。**7.3.9 上已核对内核能力并完成离线测试，尚未验证实机安装、挂起恢复和卸载。** 版本号是正式版，启动项保留 `TEST` 标识。

| 模式 | 菜单标题后缀 | 新增项的内核参数 |
| --- | --- | --- |
| 基础 | `[HONOR 0.4.2 TEST]` | 保留或补一个 `iommu=pt` |
| TDX | `[HONOR 0.4.2 TDX TEST]` | 同上，另加 `initcall_blacklist=tdx_enable` |

两种模式共用一个安装位置。TDX 模式在本 AMD 平台跳过 Intel TDX 主机初始化，并非过滤日志。`iommu=pt` 可能减弱 DMA 隔离，ACPI 覆盖可能标记内核 taint，影响音频和电源管理。不能接受风险时请停在只读预览。

## 1. 核对环境

- 仅 HONOR `FRI-HXX` / `FRI-HXX-PCB`、BIOS 1.15、AuthenticAMD、表指纹匹配的机器。TDX 模式还要求 KALLSYMS 中恰好一个本地 `t tdx_enable`。
- UEFI、独立 `/boot`、传统 GRUB BLS、单一原厂 initramfs、非 UKI。Secure Boot 已关闭、lockdown 为 `none`。不要为使用本工具降低安全设置。
- 备份数据，验证外部救援介质、GRUB 菜单和同内核原厂项可用。手动选择 **7.3.9 原厂项**启动。不得同时进行系统更新。需要 Python 3.10+、grubby、grub2-editenv、restorecon 和 journalctl。
- 7.3.8 的原厂、旧实验项和 Rescue 可以保留。本版不迁移或卸载旧项。不要把旧 CPIO 放进新项，不要改默认项来绕过检查。

## 2. 校验和只读预览

在下载目录核对同名 `.sha256`，解压至空目录。校验和只能检查一致性，不能证明来源。阅读源码后，在解压的版本目录执行：

```sh
sha256sum -c SHA256SUMS && python3 -B -m unittest -v
uname -r
sudo grub2-editenv - list
sudo grubby --info=DEFAULT
sudo grubby --info=ALL
sudo /usr/bin/python3 -I -B honor.py status
```

确认 `saved_entry` 和默认 ID 均指向 7.3.9 原厂项，无 `next_entry`、自动保存选择、额外 tuned 参数或 initcall 黑名单。原厂项使用同版 vmlinuz 和唯一同版 initramfs，无实验 CPIO。`status` 中 DSDT 应为 `stock`，本版应为 `absent`。日志和参数不能单独证明所选菜单项。请勿公开原始 ID、UUID 或启动输出。

```sh
sudo /usr/bin/python3 -I -B honor.py preview --tdx
```

基础模式在预览和安装时均去掉 `--tdx`。本机若原厂项已有 `iommu=pt`，预览应显示 `preserved`。核对内核、菜单标题和[归档指纹](VALIDATION.md)。**出现 STOP、已有安装、部分安装或任何不符，请停止。**

## 3. 选择性安装与检查

仅在预览成功、已验证救援且接受上述风险时执行：

```sh
sudo /usr/bin/python3 -I -B honor.py install --tdx --accept-dma-risk --recovery-tested
sudo grubby --info=ALL
sudo grub2-editenv - list
```

仅新增 `/boot/honor-042-7.3.9-300.fc45.x86_64.cpio` 和 `/boot/loader/entries/honor-042-<原厂ID>.conf`。核对新项专用归档排在原 initramfs 前，参数无重复，原厂仍默认，旧项和救援项仍在。脚本不替换原 initramfs、不写 BIOS、不自动重启。安装后检查失败会尝试撤销本次写入，断电或文件改变可能使撤销失败。

核实后自行重启，按完整标题手选测试项。启动后运行：

```sh
sudo /usr/bin/python3 -I -B honor.py status
sudo journalctl -b -k -g 'Table Upgrade|AZAL|SCMD|Default domain type|IO_PAGE_FAULT|virt/tdx|tdx_enable'
sudo journalctl -b -p err --no-pager
```

确认 Rev 4、Passthrough、ACPI 报错变化；TDX 模式中 `explicit skip=True` 才表示内核明确记录了跳过。先核验音频、输入、虚拟化和短时合盖，再考虑长测。

## 4. 回退

异常时手选不带 `TEST` 的 **7.3.9 原厂项**，必要时使用救援介质。切换模式或更新内核、BIOS 前，在同内核原厂环境、默认仍为原厂时撤销本版：

```sh
sudo /usr/bin/python3 -I -B honor.py remove
sudo grubby --info=ALL
sudo grub2-editenv - list
```

仅撤销内容匹配的本版文件，先条目后归档。若原厂条目、固件或文件已变，或其他项引用归档，请保留现场核查，禁止通配删除。
