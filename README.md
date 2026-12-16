# HONOR FRI-HXX · AZAL v0.2

Experimental Fedora ACPI override for one verified FRI-HXX firmware image. Build locally from the stock DSDT. No firmware binaries are distributed.

在 HONOR FRI-HXX BIOS 1.15 上，原厂 SSDT 引用了不存在的 `\_SB.PCI0.GP17.AZAL`。Linux 仍能识别 `1022:15e3`，但原厂环境下这台机器的内置 HD Audio 空闲时停在 D3hot。补充地址后，内核注册了 AZAL.PWRS，控制器绑定了固件节点，播放结束后能回到 D3cold。**只在一台机器验证过；不能保证节电。**

## 适用范围

| 项目 | 已验证条件 |
|---|---|
| DMI | HONOR / FRI-HXX / FRI-HXX-PCB，BIOS 1.15 |
| 平台 | Ryzen 5 7640HS，Fedora 45，7.3.8-300.fc45.x86_64 |
| 引导 | GRUB BLS，独立 /boot，默认项为原厂，原有 iommu=pt |
| 原表 SHA256 | `55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287` |

相同商品名甚至相同 BIOS 版本也可能有不同固件。任何不匹配都应停止。脚本沿用特定内核和 BLS 格式，其他内核默认拒绝。Linux 的 ACPI 覆盖可能标记内核 taint；新增节点可能激活原厂 ACP 共享电源逻辑。不要为此关闭安全启动或内核锁定。仅在有可验证的原厂启动入口和救援介质时实验。

## 从源码验证

依赖 Python 3.10+ 标准库、GNU cpio；实机另需 grubby、grub2-editenv 和 restorecon。命令在仓库根目录执行。先审阅脚本，使用可信、不可被其他用户写入的工作目录。无需联网或第三方 Python 包。

```bash
python3 -B -m unittest -v
python3 -B audio_probe.py
sudo /usr/bin/python3 -I -B azal.py status
```

`status` 读取在线表，区分原厂、已验证的 v0.2 和未知版本。已经处于实验系统时不要重新构建或安装。旧版 v0.2 实验入口可直接使用本项目的状态检查工具。

## 生成和预览（仅原厂启动）

```bash
sudo /usr/bin/python3 -I -B azal.py build
sudo /usr/bin/python3 -I -B azal.py verify
sudo /usr/bin/python3 -I -B bls.py preview
```

生成器只在本地从运行中的原表构建，拒绝覆盖已有归档。修改表头长度、校验和、OEM Revision 2→3，追加 31 字节 `Scope (\_SB.PCI0.GP17) { Device (AZAL) { Name (_ADR, 6) } }`。校验逐字节还原和产物摘要。归档仅含一个普通文件 `kernel/firmware/acpi/DSDT.aml`；包含本机固件，严禁提交。核查规则见 [Linux 文档](https://docs.kernel.org/admin-guide/acpi/initrd_table_override.html)。

## 手动试启动与回滚

先验证可见的 GRUB 菜单和原始入口确实可用，确认没有其他覆盖、待执行的启动项或自动记忆选择。默认项必须是正常入口；无法确认就停在预览。实验将新增一份独立 CPIO 和一个带 `[AZAL v0.2 TEST]` 的 BLS 条目。不会自动重启或安排下一次启动。先保存工作。

```bash
sudo /usr/bin/python3 -I -B bls.py install --recovery-tested
sudo grubby --info=ALL
sudo grubby --info=DEFAULT
sudo grub2-editenv - list
```

确认原厂 ID 仍为默认、无 next_entry，实验项的 CPIO 位于原 initramfs 前面，原参数及 tuned 变量保留。异常时不要启动测试。手动重启按标题选择一次实验项，不按菜单序号。启动后复查 `status`，再检查：

```bash
journalctl -b -k -g 'Table Upgrade|GP17.AZAL|SCMD|snd_|timeout'
python3 -B audio_probe.py
python3 -B audio_cycle.py
```

最后一条只适用于本机原 PipeWire 设备名及空闲内置扬声器，发送三秒全零 PCM、观察供电状态。手动核对声音、耳机、麦克风、触控板与睡眠恢复。若异常，重启选**不带 TEST** 的原始 7.3.8 入口。确认 `status` 是 Stock，原厂 ID 仍为默认，再撤销：

```bash
sudo /usr/bin/python3 -I -B bls.py remove
```

只删除内容可核实的专用文件。无自动回退。若原项或归档改变，工具会拒绝操作；先复核备份，不要强删。**内核或 BIOS 更新前先撤销**；没有自动迁移钩子。固件升级后旧 ACPI 表可能不再适用。

## 证据和边界

三次实验启动的 AZAL 解析失败均从原厂每次 2 条降至 0。观察到 D3cold → D0 → D3cold，播放结束约 6.28 秒后重新挂起。两次手动短测及 9 小时 21 分的过夜恢复后人工检查正常。过夜按电荷量与设计电压估算约 0.276 W，原厂另一次过夜约 0.231 W；起始电量及条件不同，不能证明整机节电。首次启动出现一次 ELAN 不完整报告，后两次未复现。SCMD 重名仍存在；两次实机跟踪均执行了八组原始方法调用，本项目不改变 SCMD、WMI 或 EC 策略。

维护与发布流程见 [CONTRIBUTING.md](CONTRIBUTING.md)，版本记录见 [CHANGELOG.md](CHANGELOG.md)。
