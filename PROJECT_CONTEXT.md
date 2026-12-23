# HONOR Linux Suspend Fix · 2026-12-16 历史快照

> **新会话请停止阅读本页，转到 [HANDOFF.md](HANDOFF.md)。** 下文的“新 AI 从这里接手”、待安装步骤和测试计划只代表当时状态。

> **历史快照，非当前操作指令。** 2026-12-20 整理后请先读[本地工程导航](README.md)。以下进度和命令以 12 月 16 日为界；0.4.1.5、T9 及 0.4.2 后续结果见导航。原路径对照见[迁移清单](archive/MOVED.tsv)，本文相对链接已更新。

业务状态截止：2026-12-16 20:11 左右（Asia/Shanghai，北京时间）。项目根目录：`/home/zc/Project/HONOR Linux Suspend Fix`。本地私用交接，不适合作为公开 README。基于本会话可见记录、用户终端回传和工作区文件；后续如果已重启、更新内核或更改启动项，以新证据为准。

> **新 AI 从这里接手：** 用户在选择 `[HONOR 0.4.1-pre.1 TEST]` 的指引后反馈正常进入；内核状态与之相符，但本身不能辨认所选菜单项，要求消除原生 `virt/tdx` 错误。已生成独立 **0.4.1.5** 增量实验工具，尚无用户执行 `preview`、`install` 或从该入口启动的回传。先看 §6、§10，核对用户是否在迁移期间做过操作。**不要重复安装或直接重启。** 先前 `readme/README.md` 仅为 DSH 升级交接，停在 T5；子目录报告也各自对应当时阶段。历史状态以本文件为入口；执行前以新会话的用户回传、现行代码、当前启动证据为准。

标记：**[事实]** 日志、文件、测试或用户回传已支持；**[决定]** 用户明确选择或纠正；**[建议]** 尚非授权或已执行操作；**[待证]** 假设、未测功能或资料缺口。下表未单列标记的数值为本机历史读数或按所述口径估算。对话中的“发布”须区分本地打包和真正上传 GitHub。

### 60 秒交接：先判定状态，再选动作

| 需要区分 | 最后证据 | 不能据此推断 |
|---|---|---|
| 默认 / 当前 / 已安装 | `saved_entry` 是无 TEST 的 7.3.8；0.4.1 安装成功；最近启动见 Rev 4、pt | 不能由菜单第一行、`uname -r`、默认项或 Rev 4 单独判定当前入口 |
| 0.4.1 / 0.4.1.5 | 0.4.1 可读原生错误仍有 TDX 1 条；附件只有本地模拟结果 | 过滤后 0 条不等于内核不打印；附件 ZIP 存在不等于安装、启动或已发布 |
| 交接 / 执行 | 本次请求是文档审计。下一步若用户要求继续，先执行 §10 的只读核对 | 旧对话中的“可以”不是改默认、清理旧项、立即重启或 GitHub 发布的授权 |
| 证据强度 | 原始日志和用户反馈各自回答不同问题；模拟仅代表测试条件 | 新复测若与旧结论冲突，记录内核、入口、时间、供电及测试条件，不覆盖历史原始数据 |

## 1. 项目背景

- **[决定]** 本工程是用户自己的 [honor-fri-hxx-fedora-suspend-fix](https://github.com/zc1378273677-create/honor-fri-hxx-fedora-suspend-fix) 的延续。工作目录名 HONOR Linux Suspend Fix，整合版展示名 HONOR FRI-HXX Linux Fixes。用户希望最终覆盖本机 Linux 兼容性问题并对外预发布，不是把所有日志一概静音。
- **[事实]** 早期 Fedora 44 / 7.2.15 主诉睡眠恢复黑屏约 20–23 秒，曾见 AMD-Vi IO_PAGE_FAULT、NVMe 控制器重置、Identify namespace failed (-4)。用户自行加入并长期验证 `iommu=pt`，主观恢复正常；旧记录修复后有 3 次无上述故障的循环，未精测完整亮屏时长。**不是 Fedora 默认参数，也不是本轮 AI 首创。**
- **[事实]** 12/14 从一次合盖高耗电 T0 开始调查。T1–T5 显示原厂 ACPI 本来就可低功耗待机。随后通过 Linux 侧覆盖消除了 AZAL 缺失与 SCMD 命名冲突的启动诊断，未改厂商 BIOS；0.4 系列整合用户的慢唤醒绕行，当前主线是 TDX 提示处理及发布前验收。
- **[建议]** 最终交付：仅源码、严格机型及固件摘要校验、本地生成 CPIO、独立启动和可撤销、真实验收和限制说明；保留可选功能边界。未确认远端新增 Release、提交、推送或新标签。0.4.1.5 不是通用整合安装器。

## 2. 基础信息与运行环境

| 项目 | 记录 |
|---|---|
| 机型 | HONOR FRI-HXX，产品版本 M1030，主板 FRI-HXX-PCB，BIOS 1.15，旧项目记录日期字段 `03/05/2025` |
| CPU/GPU | Ryzen 5 7640HS，AMD Radeon 760M，12 逻辑线程；历史记录内存约 14.8 GiB |
| 系统 | Fedora Linux 45 Workstation，内核 `7.3.8-300.fc45.x86_64`；旧内核 `7.2.11-300.fc45.x86_64` 和 Rescue 保留。GNOME / PipeWire；历史 Fedora 44 数据不可直接外推 |
| 存储 | NVMe 476.9 GiB，EFI 600 MiB VFAT，独立 `/boot` 2 GiB ext4，Btrfs `/` 与 `/home`，root 子卷 root；8 GiB zram，未配置磁盘休眠。旧仓库提过第二块 SSD，后续 lsblk 当时只见内置系统盘，勿推断当前数量 |
| 电源 | `/sys/class/power_supply/BATT`、`ACAD/online`，设计电压 11550000 µV。满充值会变，见 4620、4566、4665、4555 mAh 等。只支持 `[s2idle]`，无 S3；`acpi.ec_no_wakeup=N` |
| ACPI | DSDT + SSDT1–25 共 26 张 AML；另有 FACP。ACPICA iasl / acpiexec / acpibin 20260930；内核日志组件版本 20260408。不要混淆内核与用户态解释器 |
| 启动 | GRUB 2.12、grubby 8.40、BLS；`GRUB_TIMEOUT=5`、`GRUB_DEFAULT=saved`、`GRUB_ENABLE_BLSCFG=true`。用户已 unset `menu_auto_hide` 且实测菜单可见。历史 Secure Boot disabled、Setup Mode、lockdown `[none]`、CONFIG_ACPI_TABLE_UPGRADE=y；新环境须复核，不建议降低安全设置 |
| 开发工具 | 系统 Python 3（发布说明 3.10+），GNU cpio、journalctl、busctl、systemd 用户服务、sha256sum、restorecon、wpctl、pw-play。工程根此前未发现 Git 工作树，gh 当时不可用。勿把工程根当远端 checkout |

**[事实] 已安装条目（截至 0.4.1 安装回传）**：同一 7.3.8 内核下有四项：无 TEST 后缀的原厂 ACPI（最后确认的 saved_entry）、`[AZAL v0.2 TEST]`、`[SCMD v0.3 RC1 TEST]`、`[HONOR 0.4.1-pre.1 TEST]`；另有旧内核和救援，共六项。`original/stock` 在本文指原厂 ACPI，**仍含用户手动 `iommu=pt`**。列出顺序会变，不能用索引或仅 `grubby --default-kernel` 判断默认项。以 `grubby --info=DEFAULT` 的 ID 加 `grub2-editenv - list` 为准。最后安装输出 `saved_entry=<machine-id>-7.3.8-300.fc45.x86_64`，无 next_entry。`boot_success=0` 刚开机可能正常，用户级 `grub-boot-success.timer` 延迟更新，不要手动伪造成功。

`K` 指完整 `7.3.8-300.fc45.x86_64`。BLS 是逐项的启动描述；CPIO 是 Linux 启动早期读取的未压缩归档；DSDT/SSDT 是固件主表/补充表，AML 是表内字节码，ASL/DSL 为源码或反编译表示，OEM Revision 是表头升级号，并非 BIOS 版本。

下列是**路径模板**，故意省略机器 ID 和根 UUID。普通 shell 在 sudo 之前展开 `*`，无权限遍历 entries 时会误报不存在；用管理员列出的完整文件名。

```text
/boot/loader/entries/<machine-id>-<K>.conf
/boot/loader/entries/azal-test-v02-<machine-id>-<K>.conf
/boot/loader/entries/scmd-test-v03-rc1-<machine-id>-<K>.conf
/boot/loader/entries/honor-041pre1-<machine-id>-<K>.conf
/boot/loader/entries/honor-0415-<machine-id>-<K>.conf   # 计划项，未确认存在
linux /vmlinuz-<K>
initrd /<可选且仅一个实验 CPIO> /initramfs-<K>.img $tuned_initrd
options root=UUID=<本机值> ro rootflags=subvol=root rhgb quiet iommu=pt $tuned_params
grub_users $grub_users
grub_arg --unrestricted
grub_class fedora
```

模板 `options` 是原厂项及既有实验项共同的基线，**不代表 0.4.1.5**。后者将 `initcall_blacklist=tdx_enable` 插到 `options` 的第一个参数位置。原厂项没有实验 CPIO；BLS 中 `/文件名` 对应本机 `/boot/文件名`，不要按 `grubby` 格式把 `/boot` 再写入 BLS。

## 3. 当前技术方案

### 3.1 方法、数据和计算

- `Lid closed/opened` 是 logind 盖子事件；`PM: suspend entry/exit` 是内核挂起区间。一次合盖可能多次 exit 再 entry；开盖常先于最后一次 exit 几十毫秒。按时间和真实操作配对，不能机械地总减一次（11:39:53 最后恢复早于开盖约 10 秒）。`success`、`fail` 为本次启动累计；`boot_s` 用 CLOCK_BOOTTIME，包含睡眠。跨启动不能相减。`total_hw_sleep` 单位 µs。`pm_wakeup_irq` 是恢复后快照而非完整因果链，7 常为 pinctrl_amd，9 为 acpi。GPE0B 与 EC 相关；gpe_all 已含单项，不相加。
- `sleep_probe.py check` 即时自检，零秒不算功耗正常；`history` 仅查当前启动，换内核/重启先 `journalctl --list-boots`；`watch` 默认要求 ≥40%、AC=0、Discharging；显式 `watch --low-battery` 仅降到 ≥30%，仅限有人看管短测，空值或越界拒绝。64 组模拟测试曾通过。记录 `start/resume/end` JSONL，时间、boot_s、battery、ac、irq、action、ec_no_wakeup、counters。`report()` 仅检查端点等基本条件，未自动剔除全部容量校准、短暂接电、采样延迟或调试干扰。`history` 按日志中开盖前出现的 exit 计数，仅作初筛。原脚本算到 Ctrl+C 的 end，研究口径通常算到开盖对应最后 resume，含少量合盖前清醒时间。
- `daily_probe.py` 监听多个盖子、挂起及设备恢复事件，另存 trigger_us、lag_ms、hda、acp，`resume_time` 为日志字符串。挂起期间进程冻结，entry 记录的快照可能延迟至恢复，**不能作睡前电量**。T8 用 close/open，内核时刻配对。日志有时恢复后集中入库，不能以日志相邻微秒差作为实际硬件用时。
- `ΔQ_mAh=(charge_now_start−charge_now_end)/1000`；`E_Wh=ΔQ_mAh×11.55/1000`；`P_W=E_Wh×3600/Δt_s`；每小时百分点 `100×ΔQ_mAh/(满充mAh×小时)`。仅对供电和容量稳定、无重启、净放电且足够长的段使用。检查所有快照及充电史，非正净放电或满充容量跳变应切段；事件间插拔不一定捕获。整数百分比会舍入，设计电压换算不是功率计。设备恢复耗时不等于开盖亮屏时间。
- `驻留率=100×Δtotal_hw_sleep/1e6 ÷ Σ(exit−entry)`；`挂起占合盖比例=100×Σ(exit−entry)/合盖秒数`。分母不同。驻留高不保证 USB 外设断电。中途清醒时长为下一 entry 减前一 exit。短测主要验功能，避免年化或宣称节电。

### 3.2 ACPI、内核参数和依赖

| 组件 | 输入 → 输出、判断依据 |
|---|---|
| AZAL | GP17 对应 00:08.1，二级总线 193=0xc1。c1:00.6 为 1022:15e3、0403、snd_hda_intel、Conexant SN6140，候选 `_ADR=6` 后实机绑定成功。c1:00.1 HDAU 显示音频；c1:00.5 ACP 1022:15e2 / snd_pci_ps。声卡编号随启动可变 |
| v0.2 | 原 DSDT 70363 B、OEM Rev 2；在表尾重开 GP17，追加 31 B 的 AZAL Device 和 `_ADR`，原方法位置不动，调整表长、checksum、OEM Revision→3，共 70394 B。原 SSDT21/25 得以挂上 `_STA/_INI/_PS0/_PS3/_PR0/_PR3/PWRS` 等。`PWRS` 同时列入 `_PR0/_PR3`，不能由此断言物理电源轨状态 |
| SCMD | 原 `\SCMD` 是零参 Serialized 方法；DSDT `WSSL` 的 S3/4/5 分支及 SSDT17 `\_SB.PEP._DSM` Microsoft 功能 7 调用。SSDT13 AODE 的 32 位同名字段与它冲突，AOD.WMAA 的 ID 5 → AM05 写此字段。v0.2 跟踪见预期全部 8 对子调用，不证明寄存器物理效果 |
| v0.3 RC1 | 在 v0.2 副本中更改 4 处 SCMD 首字符（0x5A8、0x5BE、0x5D4、0x762）为 Z，保持原 96 B 方法及 Serialized 位。追加 19 B `\_SB.SCMD` 零参转发至 `\ZCMD`。PEP 非绝对调用找到父级转发，根 `\SCMD` 留给 AOD 字段。Rev 4，70413 B，表头偏移 4、5、9、24 变化。保留真实 UPHK，所有原 SSDT 不动。不可将 EC 隔离测试表用于实机 |
| v0.4 / 0.4.1 | 从匹配的本机原表一次性生成与 RC1 **相同 AML**；独立 newc 归档内仅普通文件 `kernel/firmware/acpi/DSDT.aml` 和父目录，放原始 initramfs 前。只给实验项补齐或保留一个 `iommu=pt`，不修改源 BLS；`$tuned_*` 保留。直通绕开部分默认 DMA 转换，可能减弱 DMA 隔离；用户要求整合，不适合所有人 |
| 0.4.1.5 | 只从本机已装 0.4.1 的 BLS 派生兄弟项，**依赖同一个 0.4.1 CPIO**，额外加入 `initcall_blacklist=tdx_enable`。目标是跳过整个 Intel TDX host 初始化调用，非日志美化。有效性、对本内核实际影响未测；AMD 限定，不推广到 Intel |

**摘要锚点（SHA256）**：区分 CPIO 与其中 AML。相同 AML 不表示相同引导入口。

```text
原厂 DSDT  55276683559ee4a4b210cfb526f5e8f4e5822169e8c5fb71a67e2ee8e487d287
SSDT13     94e5e29eeef07fd84502e981038fdd22ace2b804bfd04d2c40ecdd69b7c67674
v0.2 AML   c9e8ea7e38bd9440cc0f30de61af39bdb8455e64ea6d09b0a698c4e8c020f281
v0.2 CPIO  c3ed08aa53c55ccb16fd2f705e9b1d2dc964df6330825096eadb4ea71867dcbb
RC1/0.4 AML a28d3d4d06ae50014f3a252c1c59fa59b45a21755f80a8bb4b92ec6f5c62b450
RC1 CPIO   67e8f6cd577e56e4cc980ae6cb0661127cda2e7d26596b866381ca764b3b50a7
0.4.1 CPIO f4d47add1e692b863be76b0ed85d9f3dfcfca48f6ceffa4a5a3ba137038a3478
BIOS 提取物 38c016ed323e6ea9ddba10fdc5193fa0a795729de9a6bb1a107d146275175820
```

### 3.3 版本与文件依赖（从上到下是演变，不是安装顺序）

| 版本 | `/boot/` 下独立 CPIO 文件 | 本机程序及用途 |
|---|---|---|
| v0.2 | `fri-hxx-azal-v0.2.cpio` | `azal.py live` 只识别原表和 v0.2；`bls.py` 只管此版。旧 `BLS.md` 是 v0.2 的操作说明 |
| v0.3 | `fri-hxx-scmd-v03-rc1.cpio` | `manage.py live` 可区分原表与两种实验 AML，但把所有相同 Rev4 摘要标为 RC1；不适合辨认后续入口 |
| 0.4.0-pre.1 | `honor-04pre1-<K>.cpio`（构建方案） | 仅有本地构建记录，没有确认安装，非当前目标 |
| 0.4.1-pre.1 | `honor-041pre1-<K>.cpio` | `honor.py` 在原厂环境从实时原表构建，**不依赖先装 v0.2 或 RC1**。`status` 只认内容及参数，不证明入口；`diagnose.py` 只看当前用户可读的 Error 及以上 |
| 0.4.1.5 | **没有自己的 CPIO** | `tdx.py` 只新增 `honor-0415-` 前缀 BLS；依赖上一行完整文件与 `honor-041pre1-` 条目。切勿先清理父项或把它当新装机一键包 |

[事实] 原表与实验表的 ACPI 8 位校验和均要求整表字节求和模 256 为 0。表长度是小端字节 4–7，校验和偏移 9，OEM Revision 偏移 24–27。RC1 表长 `0x112FA → 0x1130D` 有低字节进位，不要沿用“长度只变一个字节”的 v0.2 假设。对照表体而非只看长度。自定义表可能给内核加 ACPI override taint，给上游提交问题时注明并附原厂对照。

## 4. 决策与演变

1. **[事实]** 单独反编译成功，联合 `iasl -da` 在重名处失败；这不等价于 Linux 不能加载 26 张表。原 DSDT 不改逻辑整表重编译变 70344 B（51 警告、259 备注、38 优化）。故用受摘要约束的最小 AML 修改，非随意删编译报错行。
2. **[事实]** AZAL 在 SSDT21、25 被扩展，SSDT22 只有 External。新增 SSDT 放末尾即使节点出现仍有两次 AE_NOT_FOUND 且缺 _PS3；模拟放在原 SSDT 前成功，但 Linux 顺序不可假定。因此选择修改唯一 DSDT。SSDT25 的 M278/M279 初值均 1，M277 需二者清零才可能经 M27C 控制 ACP，Linux 亦管理 ACP，需回归麦克风。CK17 还引用 AZAL，不能仅看报错消失。
3. **[事实]** SSDT13 字段改名仅动 0xCEE、0xE60、checksum 0x09，离线有效；但 25 张 SSDT 同签名、OEM ID HONOR、Table ID EDK2，Rev 分别 2、4096、1。Linux 标准覆盖不按文件编号或内容摘要选择，故否决实机单独替换 SSDT13。仅重命名 DSDT 方法不加转发时 `_DSM` 返回 0 但无子调用，也否决。
4. **[决定]** AI 曾建议保留 v0.2 观察；用户明确继续 v0.3，已装已测，不能把早期“暂缓”当现状。用户随后要求合并历史 `iommu=pt`，未要求先删除该参数；无 pt 对照曾是 AI 建议，尚未执行。v0.4 继承既有成果，不是从头项目。0.4.1 的本工具过滤不满足用户对原生日志的目标；最新选择为独立 0.4.1.5，而非手动临时编辑 GRUB 或尚未制作的 0.4.2。
5. **[建议]** 不刷 BIOS、不屏蔽全部 EC 或设备唤醒、不硬编码 `_LID` 或随意改 BTTP，不将多个 DSDT CPIO 串联。不要猜测性修改全局 GRUB/dracut/内核日志等级。保留可选、可回退路径；不通过伪造状态或吞错误来验收。

## 5. 已完成的工作与证据

### 5.1 睡眠实验（北京时间，2026 年 12 月）

| 轮次与环境 | 合盖 → 开盖 | 电量 | 功耗及口径 | 中途恢复 / 驻留率 |
|---|---|---|---|---|
| T0 原厂 14 日 | 13:35:23 → 19:25:51 | 约31→14% | 约1.55 W，仅 UPower 整数；起点早约2分钟，无 JSONL | 17 / 99.75%，清醒约33 s |
| T1 原厂 14 日 | 20:56:55 → 22:24:25 | 77→76% | 36 mAh；0.284 W | 2 / 99.83% |
| T2 原厂 14–15 日 | 22:28:34 → 10:16:20 | 75→70% | 236 mAh；0.231 W | 5 / 99.96% |
| T3 原厂 15 日 | 11:18:08 → 13:48:45 | 47→45% | 65 mAh；0.298 W | 1 / 99.94% |
| T4 原厂 15 日 | 14:17:59 → 19:29:49 | 约40→38% | 122 mAh，14:16:46 第一次开盖起约0.270 W；14:06:40 开始42%到最后开盖0.382 W | 主段2 / 全程99.95% |
| T5 原厂 15 日 | 19:42:21 → 22:47:53 | 32→31% | 97 mAh；0.362 W | 2 / 99.92%，第一次回睡4.86 s 后再次恢复 |
| T6-A v0.2 16 日 | 00:03:31 → 00:03:36；00:03:43 → 00:12:59 | 31→30% | 用户手动开盖两次；含清醒2.133 W 不用于待机对比 | 0；第二段99.62%，设备恢复428/430 ms |
| T6-B v0.2 16 日 | 00:18:36 → 09:40:11 | 28→23% | 224 mAh，0.276 W；历史一次性独立记录器，低于探针门槛，勿作为常规做法 | 5 / 99.95%，GPE0B +20 |
| v0.3 跟踪 16 日 | 11:35:14 → 11:40:03 | 约5→4% | 9 次挂起各约5–7 s，累计约55 s，占合盖约19%，不是硬件驻留率 | 9 次，最后恢复也早于开盖；约28 s 后再睡 |
| T7 v0.3 16 日 | 13:02:13 → 14:59:47 | 80→79% | 满充4566→4665、余量3662→3722→3708→3684 mAh；全程不能算。13:30:32 起38 mAh/89 min≈0.295 W，最后62 min≈0.268 W | 2 / 99.89%，0失败 |
| T8 v0.3 16 日 | 15:06:16 → 15:15:25；16:33:50 → 19:37:38 | 76→76%；26→24% | 首段太短；次段满充4665→4555，17:57:01后48 mAh/约100 min≈0.331 W | 0 / 99.66%；2 / 99.94%，共4次挂起0失败 |
| T9 | 尚未进行 | — | 计划 0.4 系列充足电量过夜对照，必须注明实际入口 | — |

- **[事实]** T0 期间外置 Realtek RTL9210C USB NVMe 接入（13:32:50–19:35:46，13:57:26 USB 复位及三条 xHCI 警告，重插后 19:53:08 最终断开）。T1–5 没有相同接入证据。外置 FAT `sda2/sdb2` 曾四次异常卸载警告，不是内置 EFI。**[待证]** 约1.26 W 差值可能与外设有关；没有插拔控制实验，缓存同步也可能是恢复的结果，用户认为很可能忘拔但未实证。若复测先保护外盘数据。
- **[事实]** 12/14 20:10–20:55 的另一次合盖充电 28→77%，49 次中途恢复；20:25:25 单次 Unexpected lid state 在恢复后约7.92秒。不要和 16 日 v0.3 低电量事件混淆：11:33 5%、11:36 4%、11:41 3%，均放电，且开了跟踪。T7 关闭跟踪并充到80%，两个变量同时变化。不要故意放到临界电量。
- **[事实]** T2 四段各46 mAh，T6-B 为46/45/46/45，接近各自满充1%，但 T5 两次相隔33 s 仅7 mAh。**[待证]** 不能推断每1%必唤醒或 `_Q33` 必为根因；清醒、充电也会触发 GPE。历史 alarm 约461000 µAh，约10%绝对阈值。
- **[事实]** T8 监测15:04:49–19:40:37，实际两次合盖，16 条中间事件与 journal 一致，结束时21%；设备恢复首段1084 ms、次段446–447 ms。15:15–16:33 清醒段约76→26%，粗估约21 W，具体使用负载未回答，不能归给待机。T8 已停；之后无新监测启动记录。

### 5.2 实机验证与模拟分界

- **[事实]** v0.2 连续三次启动 Revision 3，前3次原厂每次 AZAL 缺失2条，覆盖后0条，AZAL.PWRS 注册，SCMD 冲突仍在。首次 ELAN2611 incomplete report (14/511) 一次，后两次未复现。扬声器、暂停后播放、麦克风、耳机及触控板用户确认正常，过夜后亦反馈正常。全零流开始约108–111 ms 首见 D0，结束后约6.28 s 再挂起，原厂回 D3hot，v0.2/T6-A/v0.3 回 D3cold。D3cold 是运行时内核状态，非节电测量。
- **[事实]** `AMDI0009:00` 路径 `\_SB_.PEP_`、兼容 PNP0D80。离线 Microsoft UUID `11e00d56-ce64-47ce-837b-1f898f9aa461` rev0 功能0返回 F9 01（0x01F9），rev1 为0；AMD UUID `e3f32452-febc-43ce-9039-932122d37721` rev0 掩码03。上游预期与实测均为 `3 关屏 → 7 MS进入 → 5 LPS0进入 → 6 LPS0退出 → 8 MS退出 → 4 开屏`。12/16 10:43:35–10:45:21 实机确认。`Successfully transitioned` 只说明外层有返回对象。模拟第四参数 `[0]` 与内核 NULL 转空包并非严格相同。
- **[事实]** 10:49:59、10:59:01 两次 v0.2 真机跟踪 `\SCMD`：每次1对进入退出、8对 RCMD、8对 WCMD，索引 F0–F7→F8–FF。离线原表曾见 Len 0000/Aml(nil)，不能据此认定真机失效。v0.3 11:30:11 启动 Rev4，两类报错消失，9轮 `\ZCMD` 每轮34事件顺序全对、共72读72写，六阶段均成功。**参数不完全相同**：v0.2 写入 C7 10 C8 10 5D 63 21 6B；v0.3 首轮02 FC 2A 10 BC 05 22 6B，后八轮 C7 10 C8 10 BC 05 22 6B。不能声称所有行为逐字节等价。用户态模拟重复时 WOBE→EIOC→UPHK 等待超时，独立 EC 在各版均可复现；临时隔离 UPHK 后两轮全序列通过，未隔离仅验证部分调用。模拟退出缓存诊断仍有4或7项。
- **[事实]** AOD `PNP0C14:01` 方法 GUID `ABBC0F6A-8EA1-11D1-00A0-C90629100000` 一份，无绑定和匹配模块别名；`05901221-D566-11D1-B2F0-00A0C9062910` 两份为 wmi-bmof 描述。BMOF 3184→17772 B，方法1–9依次版本、初始化、功能表、数据、RunCommand、范围步进、DIMM SPD、第二功能表、RMP。离线 AM05/WMAA 读回 SCMI=44332211、SCMD=88776655；无证据 Linux 日常使用该命令，无绑定≠无人调用。**不在实机主动执行 RunCommand。**
- **[事实]** 0.4.0-pre.1 本地构建；0.4.1-pre.1 增 `diagnose.py`。4 组 unittest 通过，用户手动从原厂环境 preview/install，`preserved`，新增独立项，19:58:26 启动后见 01130D / Rev4、26 AML、AZAL.PWRS、三个音频设备 D3cold、5 WMI、IOMMU Passthrough，未见 SCMD/AZAL/IO_PAGE_FAULT，systemd 无失败。可读 Error 原始1条 TDX、过滤0。用户报告选择新项，**单凭参数和表不能区分 RC1**。内核更新和干净 Fedora 无 pt 实机路径未测。

### 5.3 复测判据与纠错

- **[事实]** T6、T7 是最终实际编号。早期提议的“外接硬盘 T6”“EC 屏蔽 T5/T6”都未执行；T4 是第二轮中电量，T5 才是低电量。T8 已是日常实测，不是先前建议的过夜实验。T9 是计划名。T1/T2/T3 若按 end 计算会分别得到约 0.307/0.233/0.382 W；T4 按 end 约 0.415 W、T5 约 0.412 W。不要与表中数值混用。
- **[事实]** T8 原报告对不满足条件的**整段**显示 `—`；0.331 W 属于另取稳定子段的补算（1121→1073 mAh，17:57:01→19:37:38），不是三小时平均。T7 全段结束电荷甚至高于起点，不可给出负功耗。`charge_full` 是电量计估计的当时满充值，并非设计容量；电压换算也不能作为能耗归因。
- **[事实]** v0.3 模拟负对照去掉作用域转发，六阶段仍可全部返回 0 但方法执行 0 次。真机 v0.3 每轮 34 事件 = 1 对 ZCMD + 8 对 RCMD + 8 对 WCMD；核对顺序和索引，不要把动态写入值硬编码为通过条件。实机只跟踪到目标方法树，不能据此认定 WMI、并发、关机/S4 等路径全部正确。`ZCMD` 保留原序列化标志，转发包装本身非序列化。v0.2 根方法为 SCMD；v0.3/0.4 的根 SCMD 已是字段，应跟踪根 ZCMD。
- **[事实]** 真实 v0.4.1 初检只读了状态、日志、服务和过滤结果，没有在该版本完成睡眠、音频全流程或 AMD 虚拟化回归。前一轮 v0.3 自动静音测试不是人工听音确认。TDX 原始 1 条、过滤 0 条仅对应 19:58 这次启动初检；在之前一次不同启动阶段曾为 8→7，数字不是永久基线。

## 6. 当前问题、风险与未证实信息

- **[事实]** 原生日志 `virt/tdx: TDX not supported by the host platform` 来自上游 `tdx_enable()` 缺少 TDX_HOST_PLATFORM 时的 pr_err 和 -ENODEV，`subsys_initcall(tdx_enable)`。AMD 不支持 Intel TDX 属预期；非 ACPI 故障。0.4.1 只对 AuthenticAMD、kernel transport、精确文本做显示过滤，`--raw` 可对照。**[待证]** 0.4.1.5 是否实际跳过该函数及是否带来其他日志。`CONFIG_KALLSYMS=y` 和符号存在不等于跳过成功。脚本只认本地小写 `t` 符号，若编译器重命名、内核版本或 BLS 空白格式不符可能 STOP；先核实，勿直接删保护条件。
- **[事实]** 0.4.1.5 生成时只模拟条目生成、与原项只差标题/参数、拒绝原项/重复/额外 initrd、失败回滚和移除；未确认实际 GRUB。没有主动开关 AMD SVM/KVM。**[建议]** 日常使用先保留原厂默认；仅为美观跳过初始化不应推广为所有 AMD 的安全默认项。
- **[待证]** 低电异常、T0 外设、RTC 偶发174/279 ms、键盘 `e077`/0xf7、ath11k 国家监管域 -22、Bluetooth HCI、x2AVIC、i8042 AUX、NVMe NGUID、GNOME 背光警告等均未统一修复。`_Q19/_Q1A` 写 LIDS 后 Notify；`_REG` 也通知；`_LID` 读 LSTE，EC 不可用默认开盖，Z009 等锁300 ms 超时可能默认合盖。无证据哪条触发警告。不能承诺“所有 bug 已修”。
- **[风险]** 不同启动时 ACPI 表内地址可能变。0.4 工具严格绑定 DSDT 摘要，未对新机器全部 SSDT 内容做同等强度验证。独立项与当前内核及原 BLS 相依，内核更新、原项变化会使撤销工具拒绝操作。手动回退不等于自动恢复。调试/无声流验证不是实际听感；功耗下降未证实。不要把测试版称为正式稳定版。
- **[资料边界]** 早期 DSH 迁移前完整对话不可见；T0 无逐次探针，依赖旧报告及当时可查日志。journal 可能轮转，不保证实机跟踪原文全部留存。T6-B 临时服务、部分解码及测试运行器是对话内一次性代码；没有确认可重复执行的独立源文件。未核对远端当前分支、许可证、发布权限或用户迁移期间的动作。这里不复述密码、UUID、机器 ID 等。

### 6.1 代码审计：失败条件与实际保护范围

- **[代码事实]** `tdx.py` 锁定 `7.3.8-300.fc45.x86_64`、AuthenticAMD、HONOR/FRI-HXX/1.15，检查运行中 AML 摘要及 `/boot/honor-041pre1-<K>.cpio` 摘要。没有复核主板字段、每张 SSDT 或证明这次启动使用的就是该 CPIO。即使运行 v0.3，若 v0.4.1 文件存在，也可能通过同一 AML 检查。不要从 `preview OK` 反推启动项。
- **[代码事实]** `tdx.py render` 要求准确的 `title` 后缀、`version`、`linux`、`initrd` 和原 options 排列；只接受预设的字段集合及空格分隔。源 `options` 中已有黑名单、额外参数、不同排版或重复键会拒绝。`saved_entry` 必须为原厂，`next_entry/prev_saved_entry/blsdir/tuned_initrd/tuned_params/menu_auto_hide` 均不能有非空值。`menu_auto_hide=0` 也是非空；不要再误建议将它设为 0。`remove` 同样要读源项、核对默认环境及重建内容。`Already exists` 不表示该文件正确；先只读比对。
- **[代码事实]** `status` 只计当前内核参数及筛选日志，不列出已安装 BLS，也不验证 KVM、表摘要或是否来自指定入口；它可能输出含参数的日志，公开前脱敏。`install OK` 只表示写入后工具在管理器输出中找到了 ID 等，不能保证引导器实际选择、initrd 顺序和恢复能力。模拟器及 mock 的退出码也不能代替具体断言。
- **[建议]** `honor.py` 的内核版本规则比本机 TDX 附件宽，但仍只面向相应 Fedora 45 x86_64 经典 BLS、独立 `/boot`、标准单 initrd、无不兼容参数和匹配原表。不是跨发行版、跨固件自动适配。发布前复查已有 `initcall_blacklist` 等未被统一解析器覆盖的选项；不能把安装脚本当成任意个性化 BLS 的无损编辑器。旧版本的回滚测试为模拟，未证明电源中断时原子回退。源项/内核变化后不要强行卸载或手写删除通配符。

## 7. 文件与代码索引

以下相对路径均以项目根为起点，迁移时保留整个目录，绝不能只移动交接文档。代码块为路径清单；末尾附现场存在性与发行包摘要。

```text
readme/README.md、readme/SHA256SUMS   旧交接与升级前快照，后续有意修改导致摘要变化
睡眠诊断记录.md、T2-过夜测试.md、T3-中电量测试.md、T8-日常合盖记录.md
sleep_probe.py、daily_probe.py         单轮及多开合事件记录；后者依赖前者
sleep-20261214-205629.jsonl T1     sleep-20261214-222828.jsonl T2
sleep-20261215-111724.jsonl T3     sleep-20261215-140640.jsonl T4
sleep-20261215-194202.jsonl T5     sleep-20261216-000303.jsonl T6-A
sleep-20261216-001814.jsonl T6-B   sleep-20261216-130125.jsonl T7
daily-20261216-150449.jsonl T8
原厂bios/、bios-1.15/FHPHX115-BIOSIMG.fd   只读；双层 NSIS/EFI 静态提取32 MiB，未验证签名/全部卷边界，非可刷 SPI 备份
honor-wake-fix/                        用户早期慢唤醒项目，保留原样
acpi-dump/{dsdt,facp,SSDT1…SSDT25}.{dat,dsl}  原始表与反编译源
acpi-dump/SSDT分析.md、ACPI静态审计.md、joint/iasl.log  表间冲突与调用路径
offline/check.py、README.md、build/*.log     九组对照；默认临时 AML，非安装包
offline/audio_probe.py                  只读 sysfs，自动定位 GP17
offline/audio_cycle.py                  仅空闲默认内置扬声器，3s 全零 PCM，轮询 D0→挂起
offline/audio-stock.json、audio-cycle-stock.json、audio-cycle-azal-20261215.json、audio-cycle-T6A-20261216.json
offline/AZAL-v0.2-首次实机验证.md         当时的初验，后续进度见本文
offline/azal-v0.2/azal.py               build/verify/preflight/live；verify 依赖工程布局
offline/azal-v0.2/bls.py、test_bls.py、BLS.md  v0.2 专用，默认 preview，8 组模拟测试
offline/scmd-v03/README.md、matrix-20261216.json    字段改名离线对照，非最终方案
offline/scmd-v03/scope_trial.py、dispatch_check.py、*.sim.log  作用域、类型、子方法和 WMI 模拟
offline/scmd-v03/cycle_compare.py、cycle-evidence.json、isolated_cycles.py、isolated-report.json
offline/scmd-v03/linux_sequence.py、linux-sequence.json、aod-bmof-methods.txt
offline/scmd-v03/rc1/verify_rc1.py、report.json   依赖 v0.2 归档和原始表，临时验证，不直接安装
offline/scmd-v03/boot-rc1/manage.py        v0.3 独立入口，preview/install/remove/live
offline/scmd-v03/audio-2026-12-16T11-32-18.json    v0.3 音频实测
honor-fri-hxx-v0.4.0-pre.1/             已被 0.4.1 取代；不必单独安装
honor-fri-hxx-v0.4.1-pre.1/             当前整合源码基线，honor.py / diagnose.py / test_honor.py / test_tdx.py / README.md / SHA256SUMS
honor-v0.4.1.5/                         最新本机实验附件，tdx.py / README.md / SHA256SUMS
```

**关键行号**（当时 DSL 行号）：DSDT 183–205/306–316/3964–3966 WSSL、SCMD、_PTS，6785 GP17，7867 ECOK，7912–7924 _REG，8057 LSTE，8615–8658 电池和盖子通知，10365–10382 _BTP，10503–10528 _LID。SSDT13 1077–1092 AODE、1155–1168 AM05、1255–1286 WMAA；SSDT17 536、771–839 PEP；SSDT21 2703–3091 AZAL、3096–3107 CK17；SSDT20 214–236 OPTS/OWAK；SSDT25 164–169、217–261、263–399、401–429 共享状态与电源方法。

**旧包边界**：v0.2 的 experimental.zip 和首版 BLS.zip 是历史件；需要旧版复现时优先 BLS-r2，首版解析器曾拒绝真实 BLS；模拟 372 B、实机 373 B，放宽空白处理后通过，但未定位那一个字节，排版是推测。SCMD-v0.3-RC1-offline.zip 只是模拟；实际 RC1 包在 boot-rc1。旧版 v0.2、RC1 CPIO 或 ZIP 可能含完整本机 DSDT，不公开。部分研究脚本用 `open('x')` 保留现有证据，重跑前读代码，使用隔离副本，别删旧日志。早期输出里的 `offsline` 是拼写错误。

## 8. 参考资料与证据等级

没有已确认引用的学术论文；依据是本机实测、固件、内核源码和公开案例。外部仓库只借鉴方法，不能直接安装其 AML。

| 资源 | 用途与边界 |
|---|---|
| [用户原仓库](https://github.com/zc1378273677-create/honor-fri-hxx-fedora-suspend-fix) · [Fedora 相近机型讨论](https://discussion.fedoraproject.org/t/solved-honor-magicbook-x14-plus-2024-slow-wake-from-sleep-nvme-reset-fedora-43-ryzen-8845hs/178813) | 慢唤醒历史；本机只验证 pt，不照搬多参数 |
| [Linux 内核参数](https://docs.kernel.org/admin-guide/kernel-parameters.html) · [睡眠状态](https://docs.kernel.org/admin-guide/pm/sleep-states.html) | IOMMU、initcall 和 s2idle 语义 |
| [ACPI 覆盖文档](https://docs.kernel.org/admin-guide/acpi/initrd_table_override.html) · [v7.3 tables.c](https://github.com/torvalds/linux/blob/v7.3/drivers/acpi/tables.c#L547) | 未压缩 newc 前置、匹配字段、OEM 版本及重复 SSDT 风险 |
| [v7.3 TDX](https://github.com/torvalds/linux/blob/v7.3/arch/x86/virt/vmx/tdx/tdx.c#L1231) · [init/main.c](https://github.com/torvalds/linux/blob/v7.3/init/main.c) | 诊断来源与初始化黑名单处理；需看 Fedora 实机 |
| [v7.3 s2idle](https://github.com/torvalds/linux/blob/v7.3/drivers/acpi/x86/s2idle.c) · [ACPICA sysfs](https://github.com/torvalds/linux/blob/v7.3/drivers/acpi/sysfs.c) | DSM 顺序、trace_method_name 与 method/disable 语义 |
| [AMD ACP](https://github.com/torvalds/linux/blob/v7.3/sound/soc/amd/ps/pci-ps.c) · [盖子文档](https://github.com/torvalds/linux/blob/master/Documentation/firmware-guide/acpi/acpi-lid.rst) · [button.c](https://github.com/torvalds/linux/blob/master/drivers/acpi/button.c) | ACP 运行时回调及盖子事件兼容性 |
| [FMB-P 修复](https://github.com/denis-bb/honor-fmb-p-dsdt) · [最小二进制修补案例](https://github.com/ZL114514/honor-mbp14-linux-fixes/blob/d1491ebfd25bb5fe04bf05e98652588ff3700c30/patches/patch_dsdt.py) | 同品牌不同 Intel 机型 NFC 问题；仅借鉴唯一匹配和校验和 |
| [Ubuntu 适配](https://github.com/drphilth/honor-magicbook-pro-14-ubuntu) · [1.16 专版](https://github.com/astenir/honor-fmb-p-bios-1.16-dsdt) · [colorcube](https://github.com/colorcube/Linux-on-Honor-Magicbook-14-Pro) | 工程组织、版本约束与适配经验，非本机验证 |
| [ACPICA PR 1061](https://github.com/open-acpica/acpica/pull/1061) · [Pop!_OS 2769](https://github.com/pop-os/pop/issues/2769) | 另一荣耀机型命名空间崩溃；HP 相同 AZAL 报错，无同机型修复结论 |
| [LenovoLegionLinux 46](https://github.com/johnfanv2/LenovoLegionLinux/issues/46) · [MSI-EC 98](https://github.com/BeardOverflow/msi-ec/discussions/98) | AOD GUID、BMOF 调查线索；相同 GUID 不代表命令通用 |

## 9. 用户偏好与协作规则

- **[事实]** 用户以中文交流，实际操作过 Fedora、sudo、GRUB 及实机对照，拥有上述 GitHub 项目，能贴回终端输出。曾说带笔记本上课；专业、职业、学历及开发水平未自述。**[建议]** 根据互动，用中文先说结果，给可直接复制的分阶段命令；“继续”结合最近任务理解。不要把推测的表达偏好当成用户禁令。长文交接与本轮直接修订是明确要求。
- **[决定]** 用户强调项目归本人、`iommu=pt` 早由本人添加且长期验证、期望 0.4 统一处理未带参数的 Fedora。用户要原生 TDX 报错消失，不满足于过滤；要求专门 0.4.1.5。希望保留真实日常开合盖场景，能在后台连续记录。用户主动取消了菜单自动隐藏。之前拒绝了持久化终端插件卡片，不要重新推销。不能假定能看到侧边栏 Bash，普通会话以用户贴回 sudo 输出为准。
- **[协作边界]** 用户手动 sudo 输入本机密码，不索取密码。助手处理只读诊断和工程内代码、模拟及日志，系统改动先交代范围和恢复方法。用户手动合盖、开盖、重启、选项；不要未经新请求主动挂起、刷写、重启、设置默认项或对外上传。当前任务仅交接。命令中的 `$tuned_params` 和 `$tuned_initrd` 是字面 BLS 变量。新会话先看运行环境，路径要加引号，权限和工具不保证继承。
- **[建议]** 低电量不要无人值守过夜，保存工作、留足电量、通风桌面，关闭调试后再测；探针不保护电池。若启用 ACPICA trace，方法名用 printf 不带换行，`method` 定向而非 `enable` 全局。单次结束恢复 `trace_state=disable`、`pm_debug_messages=0`，新会话先读取当前值。实测基线 `trace_method_name=(null)`、`trace_state=disable`、`trace_debug_level=16`、`trace_debug_layer=128`，CONFIG_ACPI_DEBUG=y。避免外部终端日志中的密码、UUID、设备序列号、原始固件进入 GitHub。

## 10. 新会话接手清单

### P0 · 先弄清 0.4.1.5 进度

**[事实]** 最近一次确认的完整入口是 0.4.1-pre.1。0.4.1.5 仅打包和模拟，未确认真实 `tdx_enable` 符号或安装状态。没有新的已知采集任务。接手时若用户已反馈输出，直接分析，不用重复操作。以下是分阶段命令，不要一次性全部执行。

```bash
cd '/home/zc/Project/HONOR Linux Suspend Fix/honor-v0.4.1.5'
sha256sum -c SHA256SUMS
uname -r
python3 -I -B tdx.py status
journalctl -b -k -g 'virt/tdx|tdx_enable|Default domain type|Table Upgrade|AZAL.PWRS|SCMD|IO_PAGE_FAULT' --no-pager
```

本地核对当前命令行和实际 BLS，贴回前去除根 UUID、机器 ID 等。先让用户在本机运行以下只读命令（本会话没有访问受保护 BLS 目录的普通用户权限）：

```bash
sudo grub2-editenv - list
sudo grubby --info=DEFAULT
sudo grubby --info=ALL
sudo /usr/bin/python3 -I -B ../honor-fri-hxx-v0.4.1-pre.1/honor.py status
```

| 状态 | 下一步（建议） |
|---|---|
| `tdx skip: 1` | 已有运行参数，先做 P1。无对应 BLS 时可能是 GRUB 临时编辑或另一入口，不能当作安装成功 |
| 无运行参数，但已有 `honor-0415-` 条目 | 已写入但当前未带参，或已有条目不符。核对源和实验项是否仅差标题与一个参数；不要重新安装。若一致且用户要求试启动，按下方手动选项流程 |
| 无参数、无实验项，0.4.1 及回退入口均匹配 | 在当前附件目录只读执行 `sudo /usr/bin/python3 -I -B tdx.py preview`。先检查 `tdx_enable` 是否能按脚本规则匹配，返回 STOP 时保留原配置查因 |
| 重复参数、未知表、疑似错误入口、内核更新或源条目缺失 | 暂停。先核对当前内核、启动项及 `saved_entry`。不要更改脚本固定摘要、绕过检查或重建覆盖表来凑匹配 |

**[建议]** 仅在未安装且预览通过、用户明确继续、救援路径和原厂默认可用时，才由用户执行下面的写入步骤：

```bash
sudo /usr/bin/python3 -I -B tdx.py install
sudo grubby --info=ALL
sudo grub2-editenv - list
```

预期只多一个 `[HONOR 0.4.1.5 TDX TEST]`，使用同一 0.4.1 CPIO、同一原始 initramfs；`iommu=pt` 和 `initcall_blacklist=tdx_enable` 各一次，无其它 blacklist。核对 saved_entry 原厂、无 next_entry、菜单可见后，手动按标题选一次。不能承诺自动恢复。工具不安装 ACPI 原包，若 `0.4.1` 不存在先查原因。

### P1 · TDX 实机验收、异常回退

**验收标准**：记录入口标题及时间；当前命令行跳过参数和 pt 各 1 次，核对原生内核日志有完整启动上下文、同内核未带参基线有目标提示，带参运行时没有该提示。若能捕获明确的内核跳过记录，再称“确认跳过”；仅参数存在且提示消失，表述为“本次未见原提示，符合预期”。`tdx_enable` 出现在内核命令行回显中不算执行证明。其他新错误单独评估；不要用诊断过滤后的计数作结论。

- 重启后再次 `python3 -I -B tdx.py status`；直接 `journalctl -b -p err --no-pager`，先用 `journalctl --list-boots` 确认对照的启动 ID，再用 `journalctl -k -b <实际启动ID>` 对照同内核的无跳过参数启动（不要假定一定是 `-1`），核实参数、初始化跳过证据、原生 TDX 文本数、其他真实错误。工具计数为可读范围，空日志不能判定成功。若参数在但错误仍在，检查符号/编译差异和内核消息；不要扩大黑名单或全局降日志级别。
- 检查 `kvm_amd`、`/dev/kvm`、用户实际虚拟化工作流（如有），IOMMU 域、无 NVMe 重置、Rev4/26 表、AZAL、输入及音频空闲/播放后回落。`python3 -B offline/audio_probe.py` 需在工程根目录；`audio_cycle.py` 会向指定扬声器发 3 秒全零流，不录音。完成 5–10 分钟手动短测，比较亮屏体感、音频和 journal。不承诺解决所有日志。
- 异常时手动启动非 TEST 原厂或已有 0.4.1。从原厂默认未变、0.4.1 源条目仍完整的环境，在 0.4.1.5 目录运行 `sudo /usr/bin/python3 -I -B tdx.py remove`。**必须先撤销 0.4.1.5 再考虑清理 0.4.1**。后者须回到相同内核原厂环境由 `honor.py remove` 撤销；v0.3 用自身 `manage.py remove`，v0.2 用自身 `bls.py remove`。勿在运行实验项时删依赖；源项或摘要改变即停。0.4.1.5 是单独入口，预览成功不等于已启动。

### P2 · T9 与发布条件

1. 用户明确开始后再启动 T9。建议 ≥50%、断电、断开外置存储、关闭调试、记录内核和实际入口。先查 `systemctl --user list-units --all 'honor-*-probe.service'`，并确认 `/sys/module/acpi/parameters/trace_state` 为 disable、`/sys/power/pm_debug_messages` 为 0。用户终端可在工程根执行 `python3 sleep_probe.py check`、`python3 sleep_probe.py watch`；若要求后台，参考下面命令，确保首条写入再手动合盖。

```bash
cd '/home/zc/Project/HONOR Linux Suspend Fix'
python3 -B sleep_probe.py check
# 仅确认电量和供电合格、没有现有采集并决定用后台方式时执行下一行
systemd-run --user --collect --unit=honor-t9-probe.service --working-directory="$PWD" --property=KillSignal=SIGINT --property=KillMode=mixed /usr/bin/python3 -Bu sleep_probe.py watch
systemctl --user status honor-t9-probe.service --no-pager
```

开盖后 `systemctl --user stop honor-t9-probe.service`，核实 end、最后 resume、开盖时间和 success；若前台 watch 用 Ctrl+C。注销或重启可能中断，不跨启动。若仅要求查看，不停止。充电、满充跳变或短段只评兼容性。

2. 对照 0.4.1 与 TDX 附件，尽量每次只改一个变量；确认旧版入口、撤销和再次安装。干净 Fedora 无 pt 实机路径未验证，公开说明“自动添加只做模拟测试”。记录固件摘要和硬件边界，考虑将 TDX 作为可选项而非默认。不要把已验证的 v0.3 结果冒充新版本实机数据。
3. 发布前核实用户仓库、分支、许可、维护方式、测试机范围、升级时依赖清理。发布白名单仅源码、文档、测试、校验；禁止直接推整个工作区。0.4.1.5 是四段式本机测试名，若转标准语义化版本由用户决定。GitHub 上传、覆盖旧项目或更改默认启动仍需明确任务。

**给下一位 AI 的一句话**：先只读确认是否已试 0.4.1.5；若未安装且源项符合 §10 条件，再执行附件预览，保留用户原有 `iommu=pt` 和全部回退项。不要重新制作 v0.2/0.3、重新导出固件或把 T9 当作已完成。

## 附录 · 本地证据入口与交接时文件校验

以下是相对项目根的快速入口；必须同时保留原工程，单独下载此 Markdown 不包含证据文件。摘要用于比对本地版本，不是签名。

- [readme/README.md](<readme/README.md>)
- [readme/SHA256SUMS](<readme/SHA256SUMS>)
- [睡眠诊断记录.md](<records/睡眠诊断记录.md>)
- [T2-过夜测试.md](<records/T2-过夜测试.md>)
- [T3-中电量测试.md](<records/T3-中电量测试.md>)
- [T8-日常合盖记录.md](<records/T8-日常合盖记录.md>)
- [sleep_probe.py](<sleep_probe.py>)
- [daily_probe.py](<daily_probe.py>)
- [acpi-dump/ACPI静态审计.md](<acpi-dump/ACPI静态审计.md>)
- [acpi-dump/SSDT分析.md](<acpi-dump/SSDT分析.md>)
- [acpi-dump/dsdt.dsl](<acpi-dump/dsdt.dsl>)
- [acpi-dump/SSDT13.dsl](<acpi-dump/SSDT13.dsl>)
- [acpi-dump/SSDT17.dsl](<acpi-dump/SSDT17.dsl>)
- [acpi-dump/SSDT21.dsl](<acpi-dump/SSDT21.dsl>)
- [acpi-dump/SSDT25.dsl](<acpi-dump/SSDT25.dsl>)
- [offline/README.md](<offline/README.md>)
- [offline/azal-v0.2/BLS.md](<offline/azal-v0.2/BLS.md>)
- [offline/scmd-v03/rc1/report.json](<offline/scmd-v03/rc1/report.json>)
- [offline/scmd-v03/boot-rc1/manage.py](<offline/scmd-v03/boot-rc1/manage.py>)
- [honor-fri-hxx-v0.4.1-pre.1/honor.py](<honor-fri-hxx-v0.4.1-pre.1/honor.py>)
- [honor-fri-hxx-v0.4.1-pre.1/diagnose.py](<honor-fri-hxx-v0.4.1-pre.1/diagnose.py>)
- [honor-v0.4.1.5/README.md](<honor-v0.4.1.5/README.md>)
- [honor-v0.4.1.5/tdx.py](<honor-v0.4.1.5/tdx.py>)
- [honor-v0.4.1.5/SHA256SUMS](<honor-v0.4.1.5/SHA256SUMS>)

```text
SHA256  本地版本文件
2c66324188d71a961e04270e890b4f73957442e68a65780bc5356da6de00ce6c  honor-fri-hxx-v0.4.0-pre.1.zip
59c56e9a26f412eafa78a8dafdac582f4f2bd68d61875602bbe851e36e5209e0  honor-fri-hxx-v0.4.1-pre.1.zip
da5acb3418c79b867cb7227b6d9157deb4d2d88fd9816a0c6f5f8680c96d6586  honor-v0.4.1.5.zip
b058a80ff07c564d17fe3be4df0300f3c86b03a9cb5dee6a8d7eaac5a1439292  honor-v0.4.1.5/tdx.py
417d6b631de026f72d5bb30aa9d4eff8ede5fb5cf68b5f4a16fdbef242c1ea61  honor-fri-hxx-v0.4.1-pre.1/honor.py
```

### 审计复核：样本与启动版本不要混淆

旧交接生成器把期望记录数写成 8，导致末尾断言失败。实际是 **8 份 sleep + 1 份 daily**；T6 拆为两轮，T0 无 JSONL。以下是本次从原件解析得到的事件数，resume 含开盖恢复，不能直接视为中途唤醒。所有列出的记录均含 start 和 end。

| 记录 | JSONL 行数 | resume 条数 |
|---|---:|---:|
| [daily-20261216-150449.jsonl](<records/daily-20261216-150449.jsonl>) | 18 | 4 |
| [sleep-20261214-205629.jsonl](<records/sleep-20261214-205629.jsonl>) | 5 | 3 |
| [sleep-20261214-222828.jsonl](<records/sleep-20261214-222828.jsonl>) | 8 | 6 |
| [sleep-20261215-111724.jsonl](<records/sleep-20261215-111724.jsonl>) | 4 | 2 |
| [sleep-20261215-140640.jsonl](<records/sleep-20261215-140640.jsonl>) | 6 | 4 |
| [sleep-20261215-194202.jsonl](<records/sleep-20261215-194202.jsonl>) | 5 | 3 |
| [sleep-20261216-000303.jsonl](<records/sleep-20261216-000303.jsonl>) | 4 | 2 |
| [sleep-20261216-001814.jsonl](<records/sleep-20261216-001814.jsonl>) | 8 | 6 |
| [sleep-20261216-130125.jsonl](<records/sleep-20261216-130125.jsonl>) | 5 | 3 |

本次为文档审计，未运行安装/撤销、未主动调用固件方法、未启动采样或修改系统。复核范围：上表 JSONL 结构、本地引用可达性、所列版本包与脚本摘要、原厂 DSDT/SSDT13、BIOS 提取物及 v0.2/RC1 归档摘要、0.4.1 与 0.4.1.5 目录清单和对应 ZIP 内容。历史运行日志、用户实机体验和外部链接未全部重新验证；表中历史测量不因此升级为独立复现实验。
