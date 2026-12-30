# HFL · HONOR, Fix Linux!

[中文](README.md) · [v0.6.0 downloads and checksums](https://github.com/zc1378273677-create/honor-fri-hxx-azal/releases/tag/v0.6.0) · [Validation](docs/validation.md) · [Build](hfl/README.md)

An unofficial, experimental sleep and resume tool for the **2024 HONOR X14, FRI-H56, Ryzen 5 7640HS**, BIOS/EC 1.15 on Fedora 45 x86_64. The desktop UI is in Chinese. It distinguishes an active repair from an installed file, shows suspend results, and lets you retain a known-good kernel and its matching repair.

![HFL desktop showing active repair and sleep results, simulated](docs/images/overview.png)

**Not a generic HONOR fix.** `FRI-HXX` or `C233` alone is not a match. Requires matching ACPI tables, UEFI, a separate `/boot`, Fedora GRUB with BLS, s2idle and a supported layout. The fresh-install flow targets standard Workstation Btrfs. Do not disable Secure Boot or kernel lockdown to use HFL. Back up your data and verify you can boot a stock entry first.

## Install or upgrade

Download `honor-fix-linux-0.6.0-10.fc45.noarch.rpm` from the release page. Run in its download directory. The RPM is **unsigned**. SHA-256 checks integrity, not authorship.

```sh
echo 'f970fc77e06786a1ad807a1bb4bef9a8611e818f7807b3ad2751b185dc8c123d  honor-fix-linux-0.6.0-10.fc45.noarch.rpm' | sha256sum -c - &&
sudo dnf install ./honor-fix-linux-0.6.0-10.fc45.noarch.rpm &&
/usr/bin/hfl gui
```

Installing the tool does not apply a repair, change the boot default or install DNF exclusions. Run the GUI as a regular user. If you only need diagnostics, use the portable `hfl` file after verifying it against `SHA256SUMS`.

## Before changing boot settings

1. On a supported stock installation, **一键修补** creates a separate entry after authorization and confirmation. Adding `iommu=pt` requires separate consent: it is system-wide and may reduce DMA isolation. Reboot manually and select `[HFL 0.6.0]` for the right kernel.
2. Keep GRUB visible. After a successful sleep and resume, **设为稳定版** selects the tested default and protects that kernel and its modules through DNF5. Keep up to two confirmed pairs. This is not a backup; two older protected versions plus a running candidate can block updates.
3. **回退到此版** selects a rechecked older pair for subsequent boots. If the new kernel fails to boot, choose a known-good or stock entry in GRUB. **恢复原厂启动** selects the running kernel's stock entry; it does not uninstall anything.
4. Standalone HFL does not automatically patch new kernels. If you replaced HONOR 0.5.0 for a trial, use **恢复 0.5.0 更新插件** before kernel updates. This restores the same-version entry and update hook, not an older kernel.
5. Before removing HFL, undo a trial replacement if applicable. Release retained versions with **解除保护**. To remove standalone repairs, boot the stock default, keep GRUB visible and use **撤销全部修补**. Removing the RPM alone leaves boot entries, parameters and DNF rules behind.

The repair payload was tested on one laptop. The release's full installation and cross-kernel recovery paths were tested in isolation, not on live hardware. Fan telemetry is read-only. See [component notices](hfl/notices/NOTICE.md).
