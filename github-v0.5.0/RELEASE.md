# HONOR FRI-HXX v0.5.0 · 原生 ACPI 风扇转速监测

仅面向 Fedora 45 传统 GRUB BLS、FRI-HXX C233、BIOS/EC 1.15 和 7.3.10-300.fc45.x86_64 的已验证 FAN01 环境。不是通用安装器。保留 0.4.4 的 Rev 4、TDX 跳过、iommu=pt 和 GPIO 18 唤醒过滤。新插件生成独立的 DSDT + FRIFAN01 早期归档；通过 GFNS、_FST 和 Linux acpi-fan 只读报告 RPM。无手动调速、曲线控制、EC 写入或 DKMS。

实机 FAN01 挂起恢复后 sensors 读到 1972–1976 RPM，ACPI 错误 0。0.5.0 重建的归档与 FAN01 逐字节一致；这不等于新版启动项、跨内核继承和卸载已实测。异常读数可能显示为不可用。未附本机 DSDT、CPIO、日志或固件。

解压后在包根目录以普通用户运行 `sha256sum -c SHA256SUMS` 和 `python3 -B -m unittest discover -s maintenance`。acpi-fan/FRIFAN.dsl 为自有 SSDT 源码，插件内嵌其编译结果。旧版脚本仅作基线与测试依赖，不执行旧安装器。

先执行 `python3 -I -B maintenance/status.py`。仅限已从 FAN01 启动且默认项为 0.4.4 的机器，以 `sudo /usr/bin/python3 -I -B maintenance/upgrade050.py` 预检；确认回退可用后追加 `--apply` 才写入。操作新增独立 BLS 和归档、替换 kernel-install 插件并切换默认，兼容更新也可能自动切换默认。核验 `sudo /usr/bin/python3 -I -B maintenance/persist050.py status`。不自动重启。遇 STOP 先保留现场。

ACPI 覆盖可能影响启动、音频、温控读数及唤醒，iommu=pt 可能降低 DMA 隔离。异常时 GRUB 手选同版 0.4.4 或原厂；这仅回退本次启动，不恢复旧插件。完整移除新版需先从同版原厂启动，执行 `sudo /usr/bin/python3 -I -B maintenance/persist050.py uninstall` 预览，核实后加 `--apply`，恢复原厂默认并移除新版插件及其管理项。保留旧菜单项和 FAN01。不要降低安全设置。
