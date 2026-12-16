# FRI-HXX BIOS 1.15 · ACPI 离线对照

## AZAL 实机适配核对（未加载补丁）

**原厂播放基线**：[实测时间线](audio-cycle-stock.json#L58-L118)。内置扬声器为默认输出且空闲时，在工程根目录执行 `python3 -B offline/audio_cycle.py`，通过 PipeWire 定向发送 3 秒全零 PCM；不改音量、不录音。事件列依次是相对秒、阶段、PCM 状态、HDA 运行状态与电源态、ACP 运行状态与电源态。首次在 0.108 s 采到 RUNNING/D0；播放进程于 3.077 s 退出，8.139 s 采到 PCM 已关闭，9.354 s 采到 HDA 已回到 suspended/D3hot，ACP 采样始终 suspended/D3cold。时间是轮询观察点，不是精确切换时刻。本次未见控制器持续活跃，不能据此推断实际音质、合盖功耗或 D3cold 能力。后续可在自然开盖后复测。

运行 `python3 offline/audio_probe.py` 可重复采集，不打开声卡。对照[原厂快照](audio-stock.json)：GP17 = 00:08.1，二级总线 193（0xc1）。c1:00.6 是 1022:15e3，类 0403，snd_hda_intel/card1，内核识别 SN6140、扬声器、耳机及麦克风接口。其 PCI `_ADR` 应为 6；这支持地址选择，不能证明厂商允许启用相应电源逻辑。c1:00.1 是已有 HDAU 的显示音频，c1:00.5 是 ACP（snd_pci_ps/card2）。

- [地址计算](../acpi-dump/SSDT21.dsl#L2858-L2887)：若 GP17.EBUS 为 0xc1 且 M083 等于内核报告的 ECAM 基址 0xe0000000，则 DADR 为 0xec106000。未直接读取固件变量；EBUS 未就绪或基址错误会影响枚举。不要直接访问物理地址。
- [PWRS](../acpi-dump/SSDT21.dsl#L3044-L3091) 同时列入 `_PR0`、`_PR3`，其开关更新 PW3S 并尝试调用可选方法，不等于实际供电测量。仅看到 D3cold 或错误消失不算验证通过。
- [M277](../acpi-dump/SSDT25.dsl#L332-L373) 在两个状态均清零且其他条件满足时可进入 [M27C](../acpi-dump/SSDT25.dsl#L217-L261) 操作 ACP 硬件。上游 [Linux 7.3 snd_pci_ps](https://github.com/torvalds/linux/blob/v7.3/sound/soc/amd/ps/pci-ps.c) 也有运行时及系统睡眠回调。两者可能协作，不能据此断言冲突。另有 [OPTS/OWAK](../acpi-dump/SSDT20.dsl#L214-L236) → [CK17](../acpi-dump/SSDT21.dsl#L3094-L3107) 直接引用 AZAL；未证明 s2idle 调用。
- 下一步：原配置下分别在播放、结束后空闲、正常睡眠恢复后比较快照，人工核对扬声器、耳机和内置麦克风。无可重复故障则不推荐部署。若以后做独立启动对照，先核实原始启动项可手动选择；出现声卡缺失、录音异常、恢复超时或功耗上升即退回原项。不要把离线候选装入默认启动项。

在工程根目录执行 `python3 offline/check.py`。使用本机 iasl、acpiexec 20260930，临时生成候选，结束只留 build 下的日志。脚本校验原始表长度、校验和及三个关键输入摘要。acpiexec 使用 `-di -l`，只检查加载和命名空间，不主动调用电源或 WMI 方法。不能模拟真实 EC、供电及 Linux PCI 驱动行为。依赖本版本的日志格式。

| 对照 | SCMD 类型警告 | AZAL 未解析 | 观察 |
|---|---:|---:|---|
| [原件](build/original.log) | 2 | 2 | SCMD 显示 Len 0000、Aml (nil) |
| [仅重编译 DSDT](build/control.log) | 2 | 2 | 报错不变 |
| [仅修改 SSDT13 副本](build/field.log) | 0 | 2 | 方法 Len 0060，ZCMD 是 AODE 字段 |
| [仅在 DSDT GP17 内添加 AZAL](build/audio.log) | 2 | 0 | 八个对象可见 |
| [两项合并](build/both.log) | 0 | 0 | 两项目标冲突消失，仍有退出诊断 |
| [额外 SSDT 放末尾](build/late.log) | 2 | 2 | 节点存在但未补回原厂方法 |
| [同一 SSDT 放原厂 SSDT 之前](build/early.log) | 2 | 0 | 原厂 _PS3、_PR3 可见 |
| [原始 DSDT 末尾追加 Scope](build/minimal.log) | 2 | 0 | 不重编译原有方法，八个对象可见 |
| [末尾追加并替换 SSDT13 副本](build/minimal-both.log) | 0 | 0 | 方法和字段分离，仍有 4 项退出诊断 |

## 最小差异方案与 GitHub 参考

[同型号记录](https://github.com/zc1378273677-create/honor-fri-hxx-fedora-suspend-fix) 处理 IOMMU/NVMe 慢恢复，不解决这里的两条报错。[FMB-P 的二进制修补器](https://github.com/ZL114514/honor-mbp14-linux-fixes/blob/d1491ebfd25bb5fe04bf05e98652588ff3700c30/patches/patch_dsdt.py) 针对另一款机器的 NFC，仅借鉴精确匹配、避免整表重编译和重算校验和的做法，未运行其脚本或采用其 AML。

原表 70363 字节，仅重编译为 70344 字节。替代方案在 DSDT 副本最后重新打开 GP17 作用域，追加 31 字节，得到 70394 字节。新增片段与 iasl 另行编译的 Scope 逐字节核对；原件范围仅偏移 4、9（长度和校验和）改变，原方法和包偏移不变。截去追加内容并重算表头后与原件完全一致。不是在原厂 SSDT 后追加新表。未提高 OEM Revision，不能当作启动升级包。

[Linux v7.3 覆盖匹配实现](https://github.com/torvalds/linux/blob/v7.3/drivers/acpi/tables.c#L547-L599) 不按文件名、长度或内容摘要区分 SSDT。不要直接覆盖 SSDT13。优先只验证音频假设，不能把离线指定表顺序当成可部署证据。

SCMD 只改变 SSDT13 的两个名称（0xCEE、0xE60）及校验和，保留 DSDT 和 SSDT17 调用。模拟器输出不是内核运行时证据。25 张 SSDT 共享匹配标识，不能按文件名定向替换。见 [内核匹配规则](https://docs.kernel.org/admin-guide/acpi/initrd_table_override.html)。

AZAL 假设 GP17 下设备 0、功能 6；DSDT 版本仅在 GP17 内增加带 `_ADR=6` 的设备，八个检查项为 `_ADR/_STA/_INI/_PS0/_PS3/_PR0/_PR3/PWRS`。早、晚两组只改变传给模拟器的参数顺序，不能保证 Linux 能提供相同顺序。不能把追加 SSDT 当作已验证方案。

**部署门槛未满足。** DSDT 重编译对照和候选均有 51 条编译警告、259 条备注、38 项优化。模拟器退出时原件报告 7 项 outstanding cache allocations，合并组仍有 4 项。需复核重编译差异、原厂音频拓扑、总线寻址和共享电源方法，再考虑独立、非默认且可回退的测试启动项。未制作启动包，不应直接部署。参见[静态审计](../acpi-dump/ACPI静态审计.md)。
