<p align="center"><img src="hfl/ui/hfl.svg" alt="HFL" width="80"></p>

<h1 align="center">HFL · 荣耀 X14 Linux 睡眠修复</h1>

<p align="center">HONOR, Fix Linux! &nbsp;·&nbsp; Fedora 45 &nbsp;·&nbsp; FRI-H56 &nbsp;·&nbsp; 非官方实验项目</p>

<p align="center">
  <a href="https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/download/v0.6.0/honor-fix-linux-0.6.0-10.fc45.noarch.rpm"><strong>下载 v0.6.0 RPM</strong></a> ·
  <a href="https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.6.0">发行说明与校验</a> ·
  <a href="docs/guide.md">使用与回退</a> ·
  <a href="docs/validation.md">实测边界</a> ·
  <a href="README.en.md">English</a>
</p>

HFL 针对荣耀 X14 锐龙版 2024 在 Linux 下接电合盖后意外唤醒、待机耗电和 ACPI 报错的问题。你可以查看本次启动是否加载了修补、检查睡眠记录，并把确认好用的**内核和对应修补一起保留**。

| 查看本次睡眠 | 区分内核与修补 | 新版异常时回退 |
| :---: | :---: | :---: |
| [![概览：最近一次睡眠和设备恢复](docs/images/overview.png)](docs/images/overview.png) | [![内核：运行版和稳定版](docs/images/kernels.png)](docs/images/kernels.png) | [![修补：回退到已确认的旧版](docs/images/next.png)](docs/images/next.png) |

*点击图片放大。以上为隔离测试截图，7.3.11 是模拟版本。*

## 先确认是不是这台电脑

| 条件 | 当前支持范围 |
| --- | --- |
| 型号 | 荣耀笔记本 X14 锐龙版 2024 **FRI-H56**，Ryzen 5 7640HS |
| 固件 | `FRI-HXX` / `FRI-HXX-PCB`，BIOS 与 EC **1.15**，还需匹配 ACPI 表 |
| 系统 | Fedora 45 x86_64、UEFI、传统 GRUB + BLS、独立 `/boot`、s2idle；新装路径按 Workstation 标准 Btrfs 布局检查 |

> [!WARNING]
> `FRI-HXX` 或 `C233` 相同不足以证明兼容。其他型号（包括 FRI-H76）请勿套用。先备份数据，确认能从 GRUB 选择原厂项。Secure Boot 或内核锁定启用时不安装覆盖；不要为使用本工具降低安全设置。

## 安装或升级图形工具

关闭旧窗口，在 Fedora 45 宿主机终端运行。下面的命令只下载并安装工具，**不会自动修补、修改 GRUB 默认项或添加 DNF5 保留规则**。RPM 未签名，SHA-256 仅用于核对文件；不信任来源时请勿安装。

```sh
work=$(mktemp -d) && cd "$work" &&
curl -fLO https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/download/v0.6.0/honor-fix-linux-0.6.0-10.fc45.noarch.rpm &&
echo 'f970fc77e06786a1ad807a1bb4bef9a8611e818f7807b3ad2751b185dc8c123d  honor-fix-linux-0.6.0-10.fc45.noarch.rpm' | sha256sum -c - &&
sudo dnf install ./honor-fix-linux-0.6.0-10.fc45.noarch.rpm &&
/usr/bin/hfl gui
```

也可以从应用菜单打开 **HFL 睡眠修复**。不要用 `sudo` 启动图形界面。只想诊断？使用[便携程序](docs/guide.md#只读诊断)即可。

## 按你的情况选择

- **第一次使用**：看[原厂启动界面](docs/images/fresh.png)。在「概览」点「一键修补」，核对并确认后，手动重启选同版 `[HFL 0.6.0]`。首次新建不改默认项。若需新增系统级 `iommu=pt`，会另行确认；该参数可能降低 DMA 隔离。
- **已装 0.6.0 试用 RPM**：直接升级工具，无需重做修补。如果提示自动修补暂停，请按[旧插件恢复步骤](docs/guide.md#已有-honor-050)操作后再更新内核。
- **已装 HONOR 0.5.0**：不必替换就能使用诊断。试用 HFL 会暂停原更新插件；恢复插件会撤下同版试用项，不是回退内核。两者的早期修补内容相同。
- **旧版或其他实验项**：不要叠加安装或自行删除。请看[历史版本](CHANGELOG.md)，确认原厂回退路径后再决定。

## 想把这次修补留下来？

1. 在「概览」开启 GRUB 菜单显示，手选修补项启动，确认睡眠和唤醒正常。
2. 在「修补」点 **设为稳定版**。授权后将本版设为默认，通过 DNF5 保留对应内核和模块，最多两套。不会把旧修补复制到新内核。
3. 新内核表现不好，点旧版旁的 **回退到此版**，下次默认启动旧组合。若无法进入系统，先在 GRUB 手选旧修补项或原厂项。

**保护不是备份。** 这不会自动回退，也不防止手动删除。两套受保护旧版加上当前运行版可能占满更新名额。卸载工具前请先处理保留规则和修补文件。详见[更新、回退与卸载](docs/guide.md)。

## 项目资料

[实机记录与模拟测试](docs/validation.md) · [源码、构建与测试](hfl/README.md) · [变更记录](CHANGELOG.md) · [反馈问题](https://github.com/zc1378273677-create/honor-fri-hxx-azal/issues)

反馈时请提供机型、固件版本、内核版本、HFL 版本、操作步骤和脱敏摘要。不要公开机器 ID、完整启动参数、固件、归档或原始日志。历史研究目录不是当前安装包。
