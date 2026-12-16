# HONOR FRI-HXX · AZAL v0.2（仅本机实验，尚未启动）

**未安装。不要刷写 BIOS，不要把 CPIO 单独当作 initramfs，不要在其他机器上加载。** 包含本机原始 ACPI 内容，勿公开上传。没有安装器，校验脚本不能阻止手动错装。仅在 HONOR FRI-HXX / FRI-HXX-PCB / BIOS 1.15 且实时原表完全一致时考虑实验。

## 归档与复核

- `fri-hxx-azal-v0.2.cpio`：未压缩 newc，仅一个普通文件 `kernel/firmware/acpi/DSDT.aml`。原厂 70363 字节，实验 70394 字节。追加 31 字节 GP17.AZAL（_ADR=6），原有区域仅长度、校验和、OEM Revision 2→3 三字节不同。与离线模型不同，此版本具备升级版本号。
- 原表 SHA256：`55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287`。目标表见 `patched.sha256`，文件完整性见 `SHA256SUMS`。摘要非数字签名。
- 在本目录执行 `sha256sum -c SHA256SUMS`。在原项目布局内可运行 `python3 -B azal.py verify`：依赖上两级的 `acpi-dump`、cpio 和 acpiexec。`build` 仅用于空输出目录的同布局重建，拒绝覆盖。解压交付 ZIP 后若无原表不能重跑模拟器；`live`、`preflight` 不需要项目数据。
- 已测试原始 SHA、反向还原、归档提取比对、26 表加载及八个 AZAL 对象；原有 SCMD 两条警告与模拟器退出的七项缓存诊断仍存在。测试了错误厂商、机型、主板、BIOS、截断、损坏、重复修补和缺失绑定时的拒绝。未验证电源方法和实际音频功能。

## Fedora 45 单次试验设计（未执行）

1. 先备份工作并确认救援介质、原始启动项和手动进入 GRUB 菜单均可用。确认当前内核 7.3.8-300.fc45.x86_64 的加载链确为可独立选择的 BLS 条目，支持按顺序加载多个 initrd；UKI、隐藏菜单无法恢复、未知路径或锁定策略不允许时停止，不关闭安全机制。
2. 使用有权限的只读环境执行 `python3 -B azal.py preflight` 核对运行中的原表；也可由管理员只读计算 `sha256sum /sys/firmware/acpi/tables/DSDT` 比对上面的原表值。当前普通用户无读取权限，尚未完成。核对 BIOS 未更新、内核支持 CONFIG_ACPI_TABLE_UPGRADE、当前引导配置没有其他覆盖。任一项不符即停止。
3. 仅在另行确认后安排独立、非默认实验条目。保留原内核、完整原始 initramfs、微码和参数（包括 iommu=pt）；实验条目在原 initrd 链前加入此未压缩 CPIO，核对引导器实际顺序。不得替换原始镜像、写全局 dracut 配置或改变默认条目。确认不会记忆上次选择为新默认。参见 [Linux 官方覆盖规则](https://docs.kernel.org/admin-guide/acpi/initrd_table_override.html)。
4. 手动选择一次实验条目。内核可能标记 ACPI override taint。先确认 `python3 -B azal.py live` 输出实验摘要和唯一 1022:15e3 的 AZAL 绑定（需有权读取系统表）；若输出 Stock 则未生效。查看 `journalctl -b -k -g 'Table Upgrade|Override|AZAL|SCMD|snd_|ACP|timeout'`，不可仅以报错消失判成功。
5. 在本目录运行 `python3 -B audio_probe.py`、`python3 -B audio_cycle.py`，对照原始 JSON。后者播放 3 秒全零数据，需要默认内置扬声器空闲；不测音质。另行人工验证扬声器、耳机切换、麦克风和正常挂起恢复。新节点可能启用 ACP 共享电源控制；D3cold 不等同于功耗下降。
6. 回滚：出现启动异常、无声、麦克风失效、恢复超时或新增错误时，重启手动选择未修改的原厂条目。确认 `live` 回到 Stock 摘要和原有音频表现。只在确认原项正常后移除独立实验条目与专用 CPIO。不要删除原内核、原 initramfs 或救援条目。当前未安装，无需回滚。
