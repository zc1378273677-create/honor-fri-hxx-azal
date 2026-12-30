**HFL 的首个图形发行版。** 在同一窗口看本次睡眠、区分当前已加载的修补和磁盘上的旧归档，保留确认好用的内核与对应修补。新内核睡眠异常时，可以选择回到上次确认的组合。

[中文使用指南](https://github.com/zc1378273677-create/honor-fri-hxx-azal/blob/v0.6.0/docs/guide.md) · [验证范围](https://github.com/zc1378273677-create/honor-fri-hxx-azal/blob/v0.6.0/docs/validation.md) · [English](https://github.com/zc1378273677-create/honor-fri-hxx-azal/blob/v0.6.0/README.en.md)

## 下载哪个文件？

| 需要 | 文件 |
| --- | --- |
| 安装或升级图形工具 | [honor-fix-linux-0.6.0-10.fc45.noarch.rpm](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/download/v0.6.0/honor-fix-linux-0.6.0-10.fc45.noarch.rpm) |
| 只读诊断 | `hfl`，校验后 `chmod +x ./hfl`，再运行 `./hfl gui` |
| 离线保存全部文件 | `HFL-0.6.0.zip`，不是 GitHub 自动生成的 Source code |
| 复核与构建 | `SHA256SUMS`、`.src.rpm`、与 0.5.0 的对比 JSON |

**只适用于已核验的荣耀 X14 锐龙版 2024 FRI-H56 / Ryzen 5 7640HS、BIOS 与 EC 1.15、Fedora 45 x86_64。** 需要匹配固件、GRUB/BLS、独立 `/boot` 及支持的系统布局。不要仅凭 `FRI-HXX` 或 `C233` 尝试。不要关闭安全保护来绕过检查。

关闭旧窗口，在下载 RPM 的目录执行。RPM 未签名，校验值用于检查文件完整性。

```sh
echo 'f970fc77e06786a1ad807a1bb4bef9a8611e818f7807b3ad2751b185dc8c123d  honor-fix-linux-0.6.0-10.fc45.noarch.rpm' | sha256sum -c - &&
sudo dnf install ./honor-fix-linux-0.6.0-10.fc45.noarch.rpm &&
/usr/bin/hfl gui
```

## 更新与回退

- 试用 RPM 可原位升级，无需重修。安装工具本身不改变启动项、默认项或 DNF5 配置。
- 新装独立修补项后，手动重启选择同版 `[HFL 0.6.0]`。保留原厂入口；如需系统级 `iommu=pt` 会另行确认，它可能降低 DMA 隔离。
- 确认启动和睡眠正常后可「设为稳定版」。最多保护两套，回退前复核文件。不能开机时先在 GRUB 手选旧版或原厂项。保留规则不等于备份，两套受保护旧版加运行版可能阻止下一次更新。卸载工具前先处理保护和修补。
- **独立 HFL 不自动修补后续内核。** 从 0.5.0 替换试用的用户，更新内核前须恢复 0.5.0 更新插件。此操作恢复同版修补与插件，不是回退内核。

这是非官方实验工具。与 0.5.0 的早期修补载荷逐字节相同。实机记录来自一台 7.3.10 试用环境；发行版全新安装、跨版回退和 DNF5 更新保护仅经隔离验证。未验证所有新内核，请先备份并确认 GRUB 原厂回退可用。
