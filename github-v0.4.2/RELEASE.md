# HONOR FRI-HXX v0.4.2 · Fedora 45 / 7.3.9

本次发布将目标内核从 7.3.8 切换到 **`7.3.9-300.fc45.x86_64`**，保留 AZAL、SCMD、`iommu=pt` 和可选的 TDX 跳过策略。正式版使用独立的 `honor-042-` 前缀，从本机原厂表生成新归档。无需安装或移除 7.3.8 预发行版。

适用范围：HONOR FRI-HXX / FRI-HXX-PCB、BIOS 1.15、AMD、匹配的 DSDT 与 SSDT13、UEFI 传统 GRUB BLS。**已完成内核能力核对和离线验证，7.3.9 测试项尚未实机验证。** 仍保留 `TEST` 菜单标记。`iommu=pt` 可能减弱 DMA 隔离。

下载 `honor-fri-hxx-v0.4.2-source.zip` 和同名 `.sha256`，在空目录执行：

```sh
sha256sum -c honor-fri-hxx-v0.4.2-source.zip.sha256 &&
unzip honor-fri-hxx-v0.4.2-source.zip &&
cd honor-fri-hxx-v0.4.2 &&
sha256sum -c SHA256SUMS &&
python3 -B -m unittest -v
```

请先阅读包内中英文指南和验证记录，从 7.3.9 原厂项进行只读预览。不要复用旧归档或更改默认项绕过检查。

Source release for Fedora 45 kernel `7.3.9-300.fc45.x86_64` only. Base and optional TDX profiles use a new `honor-042-` namespace. Offline validation only for the test entry. Read the packaged guides and evidence before use.
