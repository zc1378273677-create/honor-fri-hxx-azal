# Fedora 45 实验启动工具（v0.2 BLS 附件）

本附件给原 v0.2 离线包增加 bls.py，原包 README 中“没有安装器”仅指旧版。尚未在真实 /boot 安装或启动。原包 SHA256SUMS 保留，新包用 SHA256SUMS-BLS。仅适用于此机器原始 7.3.8-300.fc45.x86_64 条目。不要公开上传本机固件。先核对源代码；摘要不是签名。

## 现在只做预览

在解压目录或本文件所在目录运行 `sha256sum -c SHA256SUMS-BLS`、`python3 -B test_bls.py -v`，然后 `sudo /usr/bin/python3 -I -B bls.py preview`。不提供参数时也仅预览。管理员权限用于读取原始 DSDT、GRUB 和 BLS。STOP 时不要绕过检查。工具不改 grubenv、默认项、原始 BLS 或原始 initramfs。

## 以后单独确认后才做的操作

1. 先确认有可用的外部救援介质，保存工作，备份重要数据。原配置下先验证能调出 GRUB 菜单且能手动选择原始 Fedora 条目。menu_auto_hide=1 时不能假设可见；可在固件启动结束时持续按住 Shift 或尝试 Esc。若无法显示菜单、GRUB 记忆手选项、已有其他覆盖、引导器不支持多个 initrd 或无法确认顺序，停止。未实现自动回退，实验条目可能因排序成为第一行，不按行号选择。
2. 确认以上条件并另行同意后，才使用 `sudo /usr/bin/python3 -I -B bls.py install --recovery-tested`。它仅新增归档及 azal-test-v02- 前缀的 BLS 副本，首个 initrd 为 ACPI 包。验证 grubby 识别实验 ID、默认 ID 未变。如验证失败尝试撤销本次创建且内容匹配的文件。断电、外部修改或 SELinux 异常可能需要手工核查。grubby 识别不等于 GRUB 已正确加载。不要使用 grub2-reboot 或设置实验项为默认。
3. 重启前另查 `sudo grubby --info=ALL`、`sudo grubby --info=DEFAULT`、`sudo grub2-editenv - list`。核对原始 ID、参数、initrd 顺序和无 next_entry。任一不符则不试启动。实验仅手动选带 [AZAL v0.2 TEST] 的条目一次。按 README 验证 live 和音频，尤其注意 ACP 麦克风。覆盖可能标记内核 taint。
4. 异常则重启手选不带 TEST 的原项。确认原表 SHA 和默认 ID 恢复，当前没有待执行启动项，再运行 `sudo /usr/bin/python3 -I -B bls.py remove`。仅删内容与源项推导结果完全一致的实验文件。原项被内核更新修改或移除、默认 ID 变化时会停止；先人工核实，勿强删。实验完成后及时清理，不跨内核或固件升级保留实验项。
