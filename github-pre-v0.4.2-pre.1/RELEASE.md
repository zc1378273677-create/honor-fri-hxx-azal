# HONOR FRI-HXX Linux Fixes v0.4.2-pre.1

**实验性预发布 · Experimental pre-release**

仅限 HONOR FRI-HXX / FRI-HXX-PCB、BIOS 1.15、AMD、Fedora 45 `7.3.8-300.fc45.x86_64`，须匹配 DSDT 与 SSDT13 摘要。不是通用安装器。

- 从原厂环境独立构建 AZAL + SCMD 覆盖表，不再依赖 0.4.1。另建 GRUB 条目，原厂默认不变。
- 新条目保留或补充一个 `iommu=pt`，可能降低 DMA 隔离。可选 `--tdx` 跳过 Intel TDX host 初始化，不过滤日志。
- TDX 模式在一台机器上完成安装、启动及一次短时 s2idle 恢复。基础模式、缺少 pt 时自动添加及撤销仅模拟。过夜数据属于旧版，不代表新版。充电期间频繁唤醒原因未定。

下载下方 **source.zip** 结尾的独立附件，核对外部 SHA-256 和包内清单。先读中文说明并验证救援路径，从同内核原厂入口执行只读预览。不要降低安全设置。异常时手动选择原厂入口；内核升级前按文档撤销。

---

Only for the exact hardware, firmware and kernel above with matching DSDT and SSDT13. Builds the ACPI override locally and creates an independent GRUB entry without changing the default. No older release required. `iommu=pt` may weaken DMA isolation. Optional `--tdx` skips Intel TDX host initialization on this AMD target, not just its log message.

TDX mode was tested on one machine with one short s2idle cycle. Base mode, automatic addition of missing passthrough and removal are simulation-only. Overnight measurements belong to the previous release. Frequent resumes while charging remain unexplained.

Use the attached package ending in **source.zip**. Verify its checksum, read the English README and test recovery before previewing from stock. Do not lower security settings. Select stock manually if anything goes wrong; remove before upgrading the kernel.
