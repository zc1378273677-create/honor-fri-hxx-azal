# 荣耀 X14 锐龙版 2024（FRI-H56）Linux 睡眠与唤醒修复

**HONOR Linux Suspend Fix** 是针对荣耀 X14 锐龙版 2024 的非官方实验项目，重点排查 Fedora 下充电合盖后频繁自动唤醒、待机耗电和 ACPI 报错，记录 Linux 挂起（s2idle）与恢复的实测结果。

**使用与更新：** 我目前在这台荣耀 X14 上日常使用 v0.4.4 补丁，暂未发现明显问题。我会跟进 Linux 内核更新，适配补丁通常会随新内核一同发布，有时会晚几天。

## 如何确认是同一款电脑？

| 识别方式 | 本项目的测试机 |
| --- | --- |
| 官方商品名 | 荣耀笔记本 X14 锐龙版 2024 R5 集显 16GB+512GB (FRI-H56) |
| 购买时常用名称 | 荣耀X14 锐龙版 2024 |
| 处理器 | AMD Ryzen 5 7640HS |
| Linux 读取的 DMI 信息 | 产品 `FRI-HXX` · 主板 `FRI-HXX-PCB` · BIOS `1.15` |

`FRI-H56` 是商品型号，`FRI-HXX` 是这台测试机在 Linux 中显示的产品标识。可用以下只读命令依次查看产品、主板和 BIOS 版本，无需 `sudo`：

```sh
cat /sys/class/dmi/id/product_name /sys/class/dmi/id/board_name /sys/class/dmi/id/bios_version
```

**同名或同系列不代表兼容。** 使用前还需核对对应版本要求的内核、ACPI 表和引导方式。

**关于指纹识别：** 这款荣耀 X14 的指纹识别器可以在 Fedora 下驱动，但按我在 Linux 下的实际体验，操作繁琐，日常使用并不方便，因此不建议专门为它安装驱动。本项目不提供指纹驱动，后续也没有集成计划。

## 版本与测试记录

**[v0.5.0 · 原生 ACPI 风扇转速监测](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.5.0)** · [升级限制与回退](github-v0.5.0/RELEASE.md)。仅支持已验证的 FAN01 环境从 0.4.4 迁移；只读 RPM，不调速。实机 FAN01 恢复后读数正常，新版独立启动项已部署，首启待验证。

**[下载 v0.4.4 · Fedora 45 / 7.3.10](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.4.4)** · [使用限制与回退](github-v0.4.4/RELEASE.md) · [实验索引](records/README.md) · [交接](HANDOFF.md)

> **v0.4.4 是单机实验插件，安装会改变默认启动项。** 目前仅在一台 FRI-HXX 上完成接电短测和过夜测试。下方 v0.4.2 的操作步骤不适用于 v0.4.4。

| 用途 | 入口 | 状态 |
|---|---|---|
| 本机日常使用 | [v0.4.4 持久化插件](maintenance/persist044.py) | 7.3.10 TDX GPIO18 已设为默认，[首启和 5 分 52 秒接电短测通过](records/044-20261224.md)。保留原厂和 v0.4.3 回退项。 |
| 独立分发包 | [v0.4.2 使用指南](github-v0.4.2/source/README.md) | 仅 7.3.9，手动选择，不自动继承。不是当前本机安装步骤。 |
| 充电合盖研究 | [C5-B](records/C5-B-20261223.md) · [C6](records/C6-20261223.md) | v0.4.4 过滤 GPIO 18 唤醒，保留 EC 唤醒。触发机制仍待验证。 |

日常只读核实：`python3 -I -B maintenance/status.py`。新会话不用加载旧聊天、长篇交接或原始日志。

## v0.4.2 分发包（以下至实测表前仅适用于 7.3.9）

**[v0.4.2 正式版 · Fedora 45 / 7.3.9](github-v0.4.2/RELEASE.md)** · [中文使用指南](github-v0.4.2/source/README.md) · [English guide](github-v0.4.2/source/README.en.md) · [验证记录](github-v0.4.2/source/VALIDATION.md)

> [!WARNING]
> **7.3.9 的 TDX 测试项已完成短测与合盖充电测试，卸载仍待验证。** 新版尚无电池过夜功耗结论，充电时频繁恢复的原因也未确定。

### 这台电脑能用吗？

以下条件必须同时满足。同一商品名或 BIOS 版本不保证 ACPI 表相同。

| 检查项 | v0.4.2 要求 |
| --- | --- |
| 机型与主板 | HONOR `FRI-HXX` / `FRI-HXX-PCB`，AMD 平台，BIOS 1.15 |
| 操作系统 | Fedora 45，内核 `7.3.9-300.fc45.x86_64` |
| 固件表 | 原厂 DSDT 和 SSDT13 均须匹配[已验证的 SHA-256](github-v0.4.2/source/VALIDATION.md) |
| 引导方式 | UEFI、传统 GRUB BLS、独立 `/boot`、非 UKI；同内核原厂项仍为默认项 |
| 安全与恢复 | 环境已允许 ACPI 表覆盖，Secure Boot 已关闭、lockdown 为 `none`，且已验证原厂入口和外部救援介质 |

**不要为了运行工具而降低安全设置。** 测试项使用 `iommu=pt`，可能减弱 DMA 隔离。ACPI 覆盖也可能影响音频和电源管理。任何条件不符或预览出现 `STOP`，请停止操作。

### v0.4.2 做了什么？

[工具源码](github-v0.4.2/source/honor.py) 从本机原厂 DSDT 生成 ACPI 覆盖表，补充 `GP17.AZAL` 音频设备节点和 `SCMD` 方法转发。工具新增独立的 BLS 启动项，不刷写 BIOS，不替换原 initramfs，不更改默认启动项，也不依赖旧版。

- **基础模式**：在测试项中保留或补充一个 `iommu=pt`。
- **TDX 模式**：在基础模式上增加 `initcall_blacklist=tdx_enable`，跳过 Intel TDX 主机初始化，而非过滤日志。该选项仅针对本项目的 AMD 测试平台。

本版同一时间只能安装一种模式。7.3.8 的旧项可以保留。不要叠加旧版覆盖表、复用旧归档或直接使用其他机器导出的固件。

### 下载与检查

1. 将 [v0.4.2 源码包](github-v0.4.2/honor-fri-hxx-v0.4.2-source.zip)和[配套校验文件](github-v0.4.2/honor-fri-hxx-v0.4.2-source.zip.sha256)放在同一空目录。
2. 在下载目录以普通用户运行以下命令。需要 Python 3.10+ 和 `unzip`。这些步骤只校验、解压和运行模拟测试，不安装启动项。

```bash
sha256sum -c honor-fri-hxx-v0.4.2-source.zip.sha256 &&
unzip honor-fri-hxx-v0.4.2-source.zip &&
cd honor-fri-hxx-v0.4.2 &&
sha256sum -c SHA256SUMS &&
python3 -B -m unittest -v
```

3. 校验通过后，阅读[使用指南与回退步骤](github-v0.4.2/source/README.md)。从同内核原厂入口启动，先做只读预览。校验和只能验证文件一致性，模拟测试不能替代硬件检查。

**出现异常时**，从 GRUB 手动选择不带 `TEST` 的原厂项。升级内核或 BIOS 前，先按指南在原厂环境中撤销本版；不要通配删除启动文件。

**本机日常维护**：在项目根目录执行 `python3 -I -B maintenance/cleanup.py` 快看运行和已装内核。完整只读盘点、精简实验项、恢复备份及卸载指定旧内核见[内核清理速查](maintenance/README.md)。维护工具独立于发布包。

## 实测结果与未解决问题

| 记录 | 观察结果 | 如何解读 |
| --- | --- | --- |
| [v0.4.2 · 7.3.9 基线和离线验证](github-v0.4.2/source/VALIDATION.md) · [实机启动记录](records/Fedora更新交接-20261221.md) | TDX 项启动后 DSDT Rev 4 生效，内核明确跳过 `tdx_enable`。与前一次同内核原厂启动相比，ACPI 错误日志从 5 条降至 0 条。 | 静音流停止后声卡短时仍为 D0，后续合盖前已为 D3cold。 |
| [C2 · 7.3.9 TDX 充电合盖](records/C2-充电合盖-20261221.md) | 95 次成功挂起、0 次失败。45%–99% 仍有 55 次恢复，首次读到 100% 后明显减少。 | 接电记录不能推算电池过夜功耗。 |
| [v0.4.2-pre.1 · TDX 短测](github-pre-v0.4.2-pre.1/source/VALIDATION.md) | 一次约 6 秒的 s2idle 成功恢复，设备恢复耗时 450 ms | 不是亮屏耗时。基础模式、缺少 `iommu=pt` 时自动补充及卸载仅做过模拟测试。 |
| [v0.4.1.5 · T9 电池过夜](records/T9-过夜测试.md) | 合盖 11 小时 9 分 18 秒，中途恢复 5 次，硬件驻留率 99.958% | 约 0.240 W 是旧版稳定子段的估算值，不是整夜平均值，也不是新版数据。 |
| [C1 · 充电合盖](records/C1-充电合盖-20261217.md) | 充电期间 55 次恢复与电量变化发生在同一秒，回睡间隔中位数约 28 秒 | 未独立确认启动入口；时间相关性不足以证明是电量变化或 EC 触发了恢复。 |

## 仓库导航

| 要查找的内容 | 位置 |
| --- | --- |
| 7.3.9 正式版 | [v0.4.2 发布说明](github-v0.4.2/RELEASE.md) · [源码、测试和文档](github-v0.4.2/source/) |
| 7.3.8 预发行版 | [v0.4.2-pre.1 下载](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.4.2-pre.1) · [发布说明](github-pre-v0.4.2-pre.1/RELEASE.md) · [源码、测试和文档](github-pre-v0.4.2-pre.1/source/) |
| 开发时的工作快照 | [v0.4.2-pre.1 工作目录](honor-fri-hxx-v0.4.2-pre.1/) 保留安装前的说明；使用时以发布文档为准。 |
| 采样与报告 | [实验索引](records/README.md) · [放电探针](sleep_probe.py) · [日常及充电探针](daily_probe.py)。探针写入运行时工作目录。 |
| ACPI 研究 | [静态审计](acpi-dump/ACPI静态审计.md) · [离线实验](offline/README.md) · [SCMD 分析](offline/scmd-v03/README.md) |
| 旧版工具 | [AZAL v0.2](honor-fri-hxx-azal/) · [v0.4.1-pre.1](honor-fri-hxx-v0.4.1-pre.1/) · [v0.4.1.5](honor-v0.4.1.5/) |
| 历史资料 | [早期记录](readme/README.md) · [阶段性研究笔记](PROJECT_CONTEXT.md) · [旧版与快照](archive/) · [路径迁移对照](archive/MOVED.tsv) |
| 固件研究材料 | [厂商包与提取物](firmware/) 仅用于静态分析，不是可刷写的救援备份，使用本工具无需下载。 |

反馈问题时，请说明机型、BIOS、内核、测试模式、供电状态和复现步骤。请先移除序列号、UUID、用户名和本机路径，不要提交原始固件、启动归档或未脱敏日志。
