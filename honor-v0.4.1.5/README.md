# HONOR 0.4.1.5 TDX TEST · 本机增量包
仅限已安装 0.4.1-pre.1、Fedora 45、7.3.8-300.fc45.x86_64 的 FRI-HXX AMD 本机。共用上版 CPIO 和 iommu=pt。只新增独立 BLS 条目，跳过整个 Intel TDX 主机初始化函数；实验目标是消除原生提示，并非修复硬件。无自动重启。先确认能手选原厂和旧版。

在本目录执行 sha256sum -c SHA256SUMS，然后 sudo /usr/bin/python3 -I -B tdx.py preview。成功后同命令将 preview 改为 install。核对 sudo grubby --info=ALL 及 sudo grub2-editenv - list，确保 saved_entry 仍为原厂且无 next_entry。手动选择 [HONOR 0.4.1.5 TDX TEST]。进入后运行 python3 -I -B tdx.py status 并检查原始日志、KVM、IOMMU、挂起。出现 STOP 暂停。异常时手选旧版，执行 sudo /usr/bin/python3 -I -B tdx.py remove；务必先卸载本入口再清理上版或更新内核。