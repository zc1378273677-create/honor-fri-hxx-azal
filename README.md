# HONOR Linux Suspend Fix · FRI-HXX

针对 HONOR FRI-HXX 笔记本的非官方 Linux 挂起与唤醒实验。项目研究合盖后频繁恢复、音频控制器空闲电源状态和 ACPI 报错，并提供一个可从 GRUB 手动选择的测试启动项。

**[下载 v0.4.2-pre.1 预发行版](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.4.2-pre.1)** · [中文使用指南](github-pre-v0.4.2-pre.1/source/README.md) · [English guide](github-pre-v0.4.2-pre.1/source/README.en.md) · [验证记录](github-pre-v0.4.2-pre.1/source/VALIDATION.md)

> [!WARNING]
> 仅在一台匹配设备上完成了 TDX 模式的短时挂起与恢复。**新版尚无过夜功耗结论，充电时频繁恢复的原因也未确定。** 如果只是想了解测试结果，请直接阅读下方记录，无需修改启动配置。

## 这台电脑能用吗？

以下条件必须同时满足。同一商品名或 BIOS 版本不保证 ACPI 表相同。

| 检查项 | v0.4.2-pre.1 要求 |
| --- | --- |
| 机型与主板 | HONOR `FRI-HXX` / `FRI-HXX-PCB`，AMD 平台，BIOS 1.15 |
| 操作系统 | Fedora 45，内核 `7.3.8-300.fc45.x86_64` |
| 固件表 | 原厂 DSDT 和 SSDT13 均须匹配[已验证的 SHA-256](github-pre-v0.4.2-pre.1/source/VALIDATION.md) |
| 引导方式 | UEFI、传统 GRUB BLS、独立 `/boot`、非 UKI；同内核原厂项仍为默认项 |
| 安全与恢复 | 环境已允许 ACPI 表覆盖，Secure Boot 已关闭、lockdown 为 `none`，且已验证原厂入口和外部救援介质 |

**不要为了运行工具而降低安全设置。** 测试项使用 `iommu=pt`，可能减弱 DMA 隔离。ACPI 覆盖也可能影响音频和电源管理。任何条件不符或预览出现 `STOP`，请停止操作。

## 新版做了什么？

[工具源码](github-pre-v0.4.2-pre.1/source/honor.py) 从本机原厂 DSDT 生成 ACPI 覆盖表，补充 `GP17.AZAL` 音频设备节点和 `SCMD` 方法转发。工具新增独立的 BLS 启动项，不刷写 BIOS，不替换原 initramfs，不更改默认启动项，也不依赖旧版。

- **基础模式**：在测试项中保留或补充一个 `iommu=pt`。
- **TDX 模式**：在基础模式上增加 `initcall_blacklist=tdx_enable`，跳过 Intel TDX 主机初始化，而非过滤日志。该选项仅针对本项目的 AMD 测试平台。

同一时间只能安装一种模式。不要叠加旧版覆盖表，也不要直接使用仓库中其他机器导出的固件或启动归档。

## 下载与检查

1. 下载[带版本号的源码包](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/download/v0.4.2-pre.1/honor-fri-hxx-v0.4.2-pre.1-source.zip)和[配套校验文件](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/download/v0.4.2-pre.1/honor-fri-hxx-v0.4.2-pre.1-source.zip.sha256)，放在同一目录。不要用 GitHub 自动生成的 **Source code (zip)** 代替该附件。
2. 在下载目录以普通用户运行以下命令。需要 Python 3.10+ 和 `unzip`。这些步骤只校验、解压和运行模拟测试，不安装启动项。

```bash
sha256sum -c honor-fri-hxx-v0.4.2-pre.1-source.zip.sha256 &&
unzip honor-fri-hxx-v0.4.2-pre.1-source.zip &&
cd honor-fri-hxx-v0.4.2-pre.1 &&
sha256sum -c SHA256SUMS &&
python3 -B -m unittest -v
```

3. 校验通过后，阅读[使用指南与回退步骤](github-pre-v0.4.2-pre.1/source/README.md)。从同内核原厂入口启动，先做只读预览。校验和只能验证文件一致性，模拟测试不能替代硬件检查。

**出现异常时**，从 GRUB 手动选择不带 `TEST` 的原厂项。升级内核或 BIOS 前，先按指南在原厂环境中撤销本版；不要通配删除启动文件。

## 实测结果与未解决问题

| 记录 | 观察结果 | 如何解读 |
| --- | --- | --- |
| [v0.4.2-pre.1 · TDX 短测](github-pre-v0.4.2-pre.1/source/VALIDATION.md) | 一次约 6 秒的 s2idle 成功恢复，设备恢复耗时 450 ms | 不是亮屏耗时。基础模式、缺少 `iommu=pt` 时自动补充及卸载仅做过模拟测试。 |
| [v0.4.1.5 · T9 电池过夜](records/T9-过夜测试.md) | 合盖 11 小时 9 分 18 秒，中途恢复 5 次，硬件驻留率 99.958% | 约 0.240 W 是旧版稳定子段的估算值，不是整夜平均值，也不是新版数据。 |
| [C1 · 充电合盖](records/C1-充电合盖-20261217.md) | 充电期间 55 次恢复与电量变化发生在同一秒，回睡间隔中位数约 28 秒 | 未独立确认启动入口；时间相关性不足以证明是电量变化或 EC 触发了恢复。 |

## 仓库导航

| 要查找的内容 | 位置 |
| --- | --- |
| 当前预发行版 | [发布说明](github-pre-v0.4.2-pre.1/RELEASE.md) · [发布源码、测试和文档](github-pre-v0.4.2-pre.1/source/) |
| 开发时的工作快照 | [v0.4.2-pre.1 工作目录](honor-fri-hxx-v0.4.2-pre.1/) 保留安装前的说明；使用时以发布文档为准。 |
| 采样与报告 | [全部记录](records/) · [放电探针](sleep_probe.py) · [日常及充电探针](daily_probe.py)。探针写入运行时工作目录。 |
| ACPI 研究 | [静态审计](acpi-dump/ACPI静态审计.md) · [离线实验](offline/README.md) · [SCMD 分析](offline/scmd-v03/README.md) |
| 旧版工具 | [AZAL v0.2](honor-fri-hxx-azal/) · [v0.4.1-pre.1](honor-fri-hxx-v0.4.1-pre.1/) · [v0.4.1.5](honor-v0.4.1.5/) |
| 历史资料 | [早期记录](readme/README.md) · [阶段性研究笔记](PROJECT_CONTEXT.md) · [旧版与快照](archive/) · [路径迁移对照](archive/MOVED.tsv) |
| 固件研究材料 | [厂商包与提取物](firmware/) 仅用于静态分析，不是可刷写的救援备份，使用本工具无需下载。 |

反馈问题时，请说明机型、BIOS、内核、测试模式、供电状态和复现步骤。请先移除序列号、UUID、用户名和本机路径，不要提交原始固件、启动归档或未脱敏日志。
