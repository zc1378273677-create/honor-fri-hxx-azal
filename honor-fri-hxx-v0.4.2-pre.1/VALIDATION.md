# 0.4.2-pre.1 · 验证范围 / Validation scope

## 新版本 / This release

2026-12-17，本地离线构建，未对真实启动分区运行安装或撤销。Local offline build only. The synthetic tests use temporary directories, not the actual boot volume. `python3 -B -m unittest -v` covers adding and preserving `iommu=pt`, both modes, conflicts, platform and symbol checks, partial/foreign files, rollback, removal, legacy preservation and log interpretation.

本机保存的原表构建出 70413 B AML、71168 B CPIO，GNU cpio 解出相同 AML。The local stock fixture yielded the same hashes as the prior tested payload. Files are not distributed. Digests (SHA-256):

```text
stock DSDT  55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287
SSDT13      94e5e29eeef07fd84502e981038fdd22ace2b804bfd04d2c40ecdd69b7c67674
Rev 4 DSDT  a28d3d4d06ae50014f3a252c1c59fa59b45a21755f80a8bb4b92ec6f5c62b450
newc CPIO   f4d47add1e692b863be76b0ed85d9f3dfcfca48f6ceffa4a5a3ba137038a3478
```

## 历史实机结果，非本版验收 / Prior hardware evidence only

HONOR FRI-HXX BIOS 1.15, Fedora 45 7.3.8-300.fc45.x86_64, 2026-12-16/17. 0.4.1.5 used the 0.4.1 archive with existing `iommu=pt`. Rev 4 baseline had one native TDX message; the TDX boot had none and logged `initcall tdx_enable blacklisted`. No target AZAL or SCMD errors. KVM registered; guest execution untested.

| 0.4.1.5 | 合盖 / Lid closed | 中途恢复 / Intermediate resumes | 硬件驻留 / HW residency |
|---|---:|---:|---:|
| S1 battery | 46 min 08 s | 0 | 99.904% |
| T9 battery | 11 h 09 min 18 s | 5 | 99.958% |

T9 仅稳定段约 0.240 W，非整夜功耗；充电密集恢复原因未定。T9: 193 mAh over 9.2703 h at 11.55 V design voltage, about 0.240 W, **not** a whole-night average. User reported normal wake, audio, input and wireless. Frequent resumes during charging remain unexplained. No efficiency claim.

待验证：新 BLS 的真实 preview、安装、手选启动、恢复、撤销；无 pt 原厂项仅模拟。Pending: real preview/install/boot/suspend/removal of the new entry. Adding passthrough to a clean stock profile is simulated only. Other kernels, firmware and machines are outside scope.
