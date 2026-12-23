# HONOR FRI-HXX v0.4.4 · Fedora 45 / 7.3.10

本版在 v0.4.3 的 AZAL、SCMD、`iommu=pt` 和 TDX 初始化跳过策略上增加 `gpiolib_acpi.ignore_wake=AMDI0030:00@18`。只过滤 GPIO 18 唤醒，保留 EC 唤醒；增加 SSDT22 与 GPIO 内核配置检查。

**这是单机实验源码，不是通用安装器。安装会写入 kernel-install 插件、创建独立 BLS 项并切换默认启动项。** 仅在 HONOR FRI-HXX / FRI-HXX-PCB、AMD 7640HS、BIOS 1.15、Fedora 45 `7.3.10-300.fc45.x86_64`、传统 GRUB BLS 环境验证。固件表、内核或回退条件不符时停止。不要降低安全设置。`iommu=pt` 可能减弱 DMA 隔离，改变唤醒来源可能导致部分设备无法唤醒。

## 实测范围

2026-12-24，单机从已核验的 C6 环境迁移，首启确认 Rev 4、Passthrough、TDX 跳过及 GPIO 18 过滤。接电合盖 5 分 52 秒，仅开盖恢复，成功 1 次、失败 0 次。设备恢复 425 ms，不是亮屏耗时。**尚未实机验证整夜表现、跨内核自动继承或卸载。** [完整记录](https://github.com/zc1378273677-create/honor-fri-hxx-azal/blob/v0.4.4/records/044-20261224.md)

## 校验和离线测试

下载下方带版本号的 `honor-fri-hxx-v0.4.4-source.zip` 和配套 `.sha256`，在空目录以普通用户执行。不要使用 GitHub 自动生成的仓库快照替代附件。

```sh
sha256sum -c honor-fri-hxx-v0.4.4-source.zip.sha256 &&
unzip honor-fri-hxx-v0.4.4-source.zip &&
cd honor-fri-hxx-v0.4.4 &&
sha256sum -c SHA256SUMS &&
python3 -B -m unittest discover -s maintenance -v
```

## 核验与回退

- 当前插件是 `maintenance/persist044.py`。已部署的机器可用 `python3 -I -B maintenance/status.py` 只读核验；受保护的菜单用 `sudo /usr/bin/python3 -I -B maintenance/persist044.py status` 核对。不要重复安装。
- 首次安装预览要求匹配的原厂环境和完好的 7.3.9 + v0.4.2 TDX 回退路径。先验证外部救援和同内核原厂入口，再审阅源码。`upgrade044.py` 仅供特定 v0.4.3 + C6 临时环境迁移，不是常规升级命令。旧版脚本随包提供用于测试，不要混用。
- 异常时在 GRUB 手选同内核不带 HONOR 的原厂项。不要为绕过 `STOP` 修改默认项或通配删除文件。遇到写入异常请保留现场，核清前不要重启。每次内核升级后重查默认项及原厂回退路径。

**English:** Device-specific source release for the tested AMD FRI-HXX only. The persistent plugin changes the default boot entry and filters GPIO 18 as a wake source without disabling EC wake. One short plugged-in suspend/resume passed. Overnight behavior, automatic migration to a new kernel and removal remain unverified on hardware. Verify stock boot and external recovery before any changes.
