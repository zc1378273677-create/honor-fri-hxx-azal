# HONOR Linux Suspend Fix · 新对话交接

**核对时间：2026-12-24 00:36 北京时间。** [0.4.4 首启及接电短测通过](records/044-20261224.md)，临时项已移除。挂起 5 分 52 秒，仅开盖恢复，成功/失败 1/0。[C6](records/C6-20261223.md) 76%→89% 两段仅开盖恢复，属上次启动。勿重复升级或清理。

## 先核实，不重装

从根目录执行 `python3 -I -B maintenance/status.py`。无需 sudo，不写系统；若与下文冲突，以实时核查为准。只在需要核验受保护的菜单时运行 `sudo python3 -I -B maintenance/persist044.py status`。参数和日志不能单独证明菜单标题。

- 本机 HONOR FRI-HXX / FRI-HXX-PCB，AMD 7640HS，BIOS 1.15，Fedora 45，s2idle。默认 7.3.10-300.fc45.x86_64 + HONOR 0.4.4 TDX GPIO18，插件与[源码](maintenance/persist044.py)一致，保留同版 0.4.3 回退项。
- 首启已核实 Rev 4、TDX 跳过、Passthrough、`Ignoring wakeup on pin 18`、`ec_no_wakeup=N`。跨内核自动继承、卸载、长测尚未实机验证。
- 回退：GRUB 手选同版不带 HONOR 的原厂项。另有 7.3.9 + 0.4.2 TDX、7.3.8 + 0.4.2-pre.1 TDX、各自原厂及 Rescue。升级后重查，旧内核不保证永久保留。不要为核验而修改默认项。

## 下一步按任务选一条

1. **[C5-B](records/C5-B-20261223.md) 已复现。** 接电 0x32，逐格 6/6 次恢复决定前有 0x33，均有 IRQ 7（AMD GPIO）、9（ACPI）。IRQ 30 对应 GPIO 18。双 IRQ 剩余计数仍是假设。C6 仅测试 GPIO 18 唤醒过滤；原 C5 脚本要求 ignore_wake 为空，不能直接复用。
2. **系统更新：** 查新内核原厂与 HONOR 项、默认项、归档链、`HONOR STOP` 和启动证据。插件仅在兼容性与默认项检查通过时处理。先查状态，不重跑安装，发现异常时保留现场。

两轮均已结束并还原，PM debug 0。写系统、改默认、调试、清理和重启需本轮确认。不要永久禁用 EC（曾导致开盖不醒），不刷 BIOS，不复用旧归档。

## 复制到新对话

> 接管 HONOR Linux Suspend Fix。先只读 HANDOFF.md，执行里面的只读快照，简报当前版本、待验证项和建议下一步。按需查上游和单份报告，不加载全部历史。中文简洁，未经确认不改系统。
