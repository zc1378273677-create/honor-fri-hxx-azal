# 0.4.2-pre.1 · 验证范围 / Validation scope

## 新版本 / This release

2026-12-17，TDX 模式完成实机预览与安装，专用归档及条目匹配，原厂默认及七个旧入口保留。用户按新版入口指引启动；Rev 4 和参数与旧版相同，不能独立辨认菜单项。26 张 AML、AZAL.PWRS、Passthrough、明确跳过 tdx_enable。一次约 6 秒 s2idle，成功 1、失败 0，设备恢复 450 ms，非亮屏耗时。用户反馈声音、外设正常。未见新增错误，仍有既有无线、蓝牙、i8042、x2AVIC 和 NVMe NGUID 警告。

TDX mode: real preview and install on one matching laptop. The stock default and seven prior entries were retained. The user reported booting after being directed to select the new entry. Live AML and parameters cannot independently distinguish the previous TDX profile. One ~6 s s2idle cycle succeeded (450 ms device resume, not display latency). Audio and peripherals reportedly worked; prior warnings remain. No overnight result for this release.

The synthetic tests use temporary directories, not the actual boot volume. `python3 -B -m unittest -v` covers adding and preserving `iommu=pt`, both modes, conflicts, platform and symbol checks, partial/foreign files, rollback, removal, legacy preservation and log interpretation.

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

待验证：基础模式、原厂无 pt 时自动添加、实机撤销与长期待机。Base mode, adding passthrough to a clean stock profile and removal are simulated only. Other kernels, firmware and machines are outside scope.
