# Fedora 内核与 HONOR 启动项维护速查

**已部署的机器先查状态，不重复安装。** 从工程根目录运行 `python3 -I -B maintenance/status.py`。v0.4.4 的受保护配置用 `sudo /usr/bin/python3 -I -B maintenance/persist044.py status` 核验。[v0.4.4 指南](../github-v0.4.4/RELEASE.md) · [首启记录](../records/044-20261224.md)。下文 v0.4.3 插件和清理工具不管理 v0.4.4。

## v0.4.3 持久化基线（本机实验）

只支持 FRI-HXX 原厂表与已验证 Rev 4、BIOS 1.15、Fedora 45 x86_64、标准 7.3.10-300 起的候选内核。不是 GPIO18 实验版。保留 AZAL、SCMD、`iommu=pt` 和 TDX 跳过，不关闭 EC，不更改 logind。**不会解决已知的充电唤醒问题。**

以下仅供首次部署。`preview` 与 `install` 都要求原厂环境，不是已修复环境的自检命令。

```bash
sudo /usr/bin/python3 -I -B maintenance/persist.py preview
sudo /usr/bin/python3 -I -B maintenance/persist.py install
sudo /usr/bin/python3 -I -B maintenance/persist.py status
```

首次安装要求运行 7.3.10 或之后的匹配原厂内核、7.3.9 + 0.4.2 TDX 回退文件完好、外部救援已实测。安装命令重新预览，输入 `INSTALL` 才写入。只安装独立的 `/etc/kernel/install.d/99-honor-fri.install`、`/boot/honor-043-<版本>.cpio` 和 `honor-043-<原厂ID>.conf`，核对后将默认改为 `[HONOR 0.4.3 TDX TEST]`；不覆盖原厂，不重启。不依赖项目路径或用户主目录。`iommu=pt` 可能减弱 DMA 隔离，ACPI 覆盖可能影响音频与唤醒。

遵循 [systemd 262 插件顺序](https://github.com/systemd/systemd/blob/v262/man/kernel-install.xml#L70-L85)，在 Fedora 的 20-grub、92-tuned 和 95-set-boot-entry 之后执行。此机 `layout=other`，systemd 检测 ESP 为 `/boot/efi`，GRUB 实际使用 `/boot/loader/entries`。仅当目标已由 Fedora 设为原厂默认或已是匹配的本版默认才继续。核对目标 config、System.map、vmlinuz 与模块目录、initramfs 内容、原厂参数及救援项。更新时若实时表已是匹配的 Rev 4，直接重新封装，不叠加补丁。遇到不兼容或自定义环境时停止本次处理、向 stderr 报告 `HONOR STOP`，不强制覆盖默认选择。静态检查不保证启动或恢复成功，升级后请复核 `status` 和 `sudo grubby --info=DEFAULT`。

**回退：** 手选相同内核不带 HONOR 的原厂项。也可手选仍在的 7.3.9 TDX 临时救援。Fedora 的内核版本保留数量仍生效，未来更新可能移除旧内核；该插件不固定 7.3.9，不负责旧版实验项。删除内核事件仅清理与该版本匹配、非默认、非运行中的 0.4.3 文件，异常时保留现场。停用插件及其所有匹配项需在当前原厂环境执行：

```bash
sudo /usr/bin/python3 -I -B maintenance/persist.py uninstall
sudo /usr/bin/python3 -I -B maintenance/persist.py uninstall --apply
```

先恢复当前原厂默认，再移除插件、对应条目和归档。遇到 `STOP` 不通配删除。不要与 DNF 或其他引导操作并行。卸载与升级只做过模拟验证。

## 清理工具

从项目根目录运行。**默认只读；先看保留项，再决定是否清理。** 这是本机维护工具，不是 v0.4.2 发布包的安装器，不会改默认项或安排重启。

```bash
# 快看运行和已装内核，无需 sudo
python3 -I -B maintenance/cleanup.py

# 完整盘点：原厂项、实验项、Rescue、默认项、一次性启动和可恢复备份
sudo /usr/bin/python3 -I -B maintenance/cleanup.py
```

**只有两版内核时不用卸载内核。** 想精简菜单就只处理明确不要的实验项。不要按 GRUB 序号或只按版本前缀删除。下表都是预览；`KVER` 取盘点输出中的完整版本，`NAME` 取备份目录短名。

| 目的 | 在 `sudo /usr/bin/python3 -I -B maintenance/cleanup.py` 后追加 |
| --- | --- |
| 移走指定实验项，不动原厂内核 | `--profiles 0.4.2-pre.1`（仅示例，不代表应删除） |
| 处理共享归档的两项 | `--profiles 0.4.1.5 0.4.1-pre.1` |
| 卸载一版已无实验项引用的旧内核 | `--kernel KVER` |
| 恢复一组已移走的实验项 | `--restore NAME` |

**执行流程：** 确认已从原厂项启动、救援可用、无并行系统更新。先预览，核对目标及保留数量，得到明确同意后才在**同一条命令**末尾加 `--apply`。这会直接执行，不再询问。每次只做表中的一种操作，完成后重新盘点。若旧内核仍有实验项，必须先单独处理实验项。遇到 `STOP` 保留现场，切勿改默认项绕过保护。

## 哪些内容能恢复？

- **实验项：** 先移 BLS，再移不再被引用的 CPIO；目标是 `/boot/.honor-retired-XXXXXXXX`，仅 root 可读。只动菜单，不会明显释放 `/boot` 空间。0.4.1.5 可单独移走，0.4.1-pre.1 在被依赖时不可单独移走。0.4.2 与 0.4.2-pre.1 即使归档摘要相同，也按路径分别处理。
- **恢复：** 仅恢复备份中的已知实验项，要求对应原厂内核和文件仍可验证。先恢复 CPIO 再恢复 BLS，不覆盖现有文件。也兼容[首次清理的备份布局](../records/Fedora更新交接-20261221.md)，忽略其中的旧 DNF 计划。成功后文件已移回，目录可为空。移入或恢复时若复核失败会尝试回滚；断电、并发改动或回滚冲突时必须人工核查。
- **内核包：** 不在实验项备份内。保护运行中、默认、最新两版和 Rescue。预览只查询 RPM 和引用；执行时 DNF5 先生成事务，严格核对仅移除目标版本的 `kernel`、`kernel-core`、`kernel-modules`、`kernel-modules-core`、`kernel-modules-extra`，否则停止。已执行的 RPM 事务不自动回滚，需要同版可信软件包才能重装。

## 适用范围与验证

本机 Fedora 45 x86_64、独立 `/boot`、传统 GRUB BLS、标准原厂参数和既定的 DSDT/SSDT13。只读盘点接受当前内核原厂或已匹配的 0.4.3 默认项；指定清理或恢复目标时仍要求运行原厂、默认也是原厂。若不满足请停止，勿为通过检查擅改默认。只读盘点不证明实际手选了哪个菜单项。**不要与 DNF、安装器或其他引导操作同时运行。**

静态实验项：`azal`、`scmd`、`0.4.1-pre.1`、`0.4.1.5`、`0.4.2-pre.1`、`0.4.2`、`0.4.3-pre.1`（GPIO18 单独实验）。持久化 0.4.3 可盘点，不属于 `--profiles`，撤销见前文。内核列表从 RPM 读取，按内核、标题、参数、文件名与归档摘要识别。新版本需更新[识别逻辑](cleanup.py)并对照生成器补测，不要扩大通配范围。

```bash
# 普通用户，在临时目录模拟；不执行真实 DNF 或写入 /boot
python3 -B -m unittest discover -s maintenance -v
```

本工具已做模拟测试和普通用户 RPM 盘点；此前的实机清理由[一次性历史脚本](../records/retire_7211.py)完成，不能算作新工具的实机写入验证。不要重跑历史脚本。
