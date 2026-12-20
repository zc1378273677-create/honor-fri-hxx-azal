# HONOR FRI-HXX Linux Fixes · 0.4.2-pre.1

[中文](README.md) · [Evidence](VALIDATION.md)

Unofficial source-only pre-release. **TDX mode was installed and booted on one matching laptop with one short suspend/resume. Base mode and removal are simulation-only.** It builds a local uncompressed newc archive from the running stock DSDT, adds GP17.AZAL and the SCMD forwarding fix, and keeps or adds one `iommu=pt` on a new BLS entry. No previous release is required. No firmware flashing, replacement of the original initramfs, default change or automatic reboot.

The DMA passthrough workaround may weaken isolation. ACPI overrides can taint the kernel and affect audio, power management and AOD. Optional `--tdx` skips the entire Intel TDX host initcall on this AMD target; this is not output filtering. The default profile leaves TDX alone. Do not use on Intel or lower security settings to run this tool.

## Requirements

HONOR FRI-HXX, FRI-HXX-PCB, BIOS 1.15, AuthenticAMD, Fedora 45 `7.3.8-300.fc45.x86_64` only. Exact stock DSDT and SSDT13 hashes, not all firmware tables. UEFI with Secure Boot already off, lockdown none, ACPI table upgrade support, separate `/boot`, classic GRUB BLS, standard ASCII single-initrd Fedora entry, no UKI, custom tuned values or existing initcall blacklist. TDX requires KALLSYMS and one exact local `t tdx_enable`. Python 3.10+, grubby, grub2-editenv, restorecon and journalctl.

Back up data and test external recovery and the visible stock menu entry. Keep the stock ID as saved default, no pending boot or automatic saving of manual selections. Do not run during kernel updates. Inspect the source first; checksums are not signatures.

```bash
sha256sum -c SHA256SUMS
python3 -B -m unittest -v
sudo /usr/bin/python3 -I -B honor.py status
```

Boot the matching **stock** entry before preview, install or removal. Older entries may remain. Choose one profile per kernel: `[HONOR 0.4.2-pre.1 TEST]` or `[HONOR 0.4.2-pre.1 TDX TEST]`. Below is the TDX example. For base mode omit `--tdx` from **both** commands. Remove before switching profiles.

```bash
sudo /usr/bin/python3 -I -B honor.py preview --tdx
```

Preview is read-only. Investigate any STOP; never bypass a check. Only after a successful review, tested recovery and explicit acceptance of the DMA tradeoff:

```bash
sudo /usr/bin/python3 -I -B honor.py install --tdx --accept-dma-risk --recovery-tested
sudo grubby --info=ALL
sudo grub2-editenv - list
```

Check the stock default, no next_entry, all prior entries and one new `honor-042pre1-` entry with its own same-prefix CPIO before the original initramfs. Verify one `iommu=pt` and, only for TDX, one `initcall_blacklist=tdx_enable`. Select manually by title, never by index. Rollback on failure is best effort, not power-loss safe.

```bash
sudo /usr/bin/python3 -I -B honor.py status
sudo journalctl -b -k -g 'Table Upgrade|AZAL|SCMD|Default domain type|IO_PAGE_FAULT|virt/tdx|tdx_enable'
sudo journalctl -b -p err --no-pager
```

Status separates live evidence from installed files. Neither matching AML nor parameters prove menu selection. Look for the patched table, AZAL.PWRS, Passthrough and explicit kernel skip evidence for TDX, not a command line echo. Test audio, input, virtualization and short suspend before overnight use. Keep firmware, CPIO, actual boot entries and private logs local.

## Recovery

Manually boot stock or use tested recovery media. Before upgrading firmware or the kernel, from the matching stock boot with unchanged stock default:

```bash
sudo /usr/bin/python3 -I -B honor.py remove
sudo grubby --info=ALL
sudo grub2-editenv - list
```

Removal recognizes either profile and only removes matching files of this release, entry first. It needs the original source BLS and rejects other BLS references to the archive. No automatic migration or legacy cleanup. If files or the environment changed, inspect manually; never use wildcard deletion.
