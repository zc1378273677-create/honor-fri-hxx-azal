# v0.4.2 · 验证范围 / Evidence · 2026-12-21

## 7.3.9 本机只读观察 / Read-only observations

Fedora 45、`7.3.9-300.fc45.x86_64`、GRUB 2.12-84.fc45，HONOR FRI-HXX / FRI-HXX-PCB、BIOS 1.15、AuthenticAMD。UEFI、独立 ext4 `/boot`，Secure Boot 关闭，lockdown `none`。内核配置启用 ACPI_TABLE_UPGRADE、BLK_DEV_INITRD、KALLSYMS，精确匹配一个本地 `t tdx_enable`。

本次启动日志呈原厂特征：DSDT OEM Rev 2，`iommu=pt` 一次，Passthrough，无 initcall 黑名单。`SCMD` 重名一次、`GP17.AZAL` 缺失两次，原生 TDX 不支持提示一次。睡眠模式 `[s2idle]`。

**未核实**：受保护的 BLS、saved_entry、next_entry、默认项、实际 initrd 链与实时 DSDT/SSDT13 指纹。上述特征不能确定选中的启动项。未执行本机特权预览、安装、测试项启动、挂起、功耗测量或卸载。

The running kernel and its capabilities were checked. The selected entry, GRUB state, live table hashes, privileged preview, boot, sleep, power and removal remain unverified on 7.3.9.

## 离线验证 / Offline verification

使用项目留存的原厂表，在内存中重新生成 Rev 4 和未压缩 newc 归档。未读取旧实验 CPIO 作为输入。下列固件与归档均不随源码包分发。

| 对象 | 字节 | SHA-256 |
| --- | ---: | --- |
| 原厂 DSDT | 70363 | `55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287` |
| SSDT13 | 7477 | `94e5e29eeef07fd84502e981038fdd22ace2b804bfd04d2c40ecdd69b7c67674` |
| Rev 4 DSDT | 70413 | `a28d3d4d06ae50014f3a252c1c59fa59b45a21755f80a8bb4b92ec6f5c62b450` |
| newc CPIO | 71168 | `f4d47add1e692b863be76b0ed85d9f3dfcfca48f6ceffa4a5a3ba137038a3478` |

`python3 -B -m unittest -v` 在临时目录模拟两种模式、冲突拒绝、安装失败回滚、卸载和跨版本隔离。相同表生成的归档字节可相同，但新旧版本文件名和安装位置独立。7.3.8 预发行版的短测不计入本版结果。

Offline generation used saved stock tables. The bundled tests use synthetic fixtures and temporary directories. No firmware, boot images or machine-specific configuration are shipped. Results from the 7.3.8 prerelease do not establish hardware support on 7.3.9.
