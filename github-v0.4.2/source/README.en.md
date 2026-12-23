# HONOR FRI-HXX · v0.4.2 · Fedora 45 / 7.3.9

[中文](README.md) · [Evidence and fingerprints](VALIDATION.md)

This unofficial source release targets **only `7.3.9-300.fc45.x86_64`**. It builds an ACPI override from the live stock DSDT, adds `GP17.AZAL` and an `SCMD` forwarder, and creates a separate, manually selectable GRUB entry. Kernel capabilities and offline tests have been checked. Installation, suspend/resume and removal on this kernel have not been verified on hardware.

Both profiles preserve or add exactly one `iommu=pt` on the test entry. The base title ends in `[HONOR 0.4.2 TEST]`. `--tdx` selects `[HONOR 0.4.2 TDX TEST]` and adds `initcall_blacklist=tdx_enable`, skipping Intel TDX host initialization on this AMD machine. The profiles share one slot. Passthrough can reduce DMA isolation; an override can taint the kernel and affect audio and power management.

## Requirements

- HONOR FRI-HXX / FRI-HXX-PCB, BIOS 1.15, AuthenticAMD, matching DSDT and SSDT13. TDX mode also requires KALLSYMS and exactly one local `t tdx_enable`.
- UEFI, separate `/boot`, classic GRUB BLS, single stock initramfs, no UKI. Secure Boot already off and lockdown `none`. Do not weaken security settings to run this tool.
- Back up data and test external recovery media, the visible GRUB menu and the stock 7.3.9 entry. Boot that stock entry. Do not run during updates. Requires Python 3.10+, grubby, grub2-editenv, restorecon and journalctl.
- Leave 7.3.8 entries and Rescue intact. Never stack overrides, reuse an old archive or change the default to bypass a check.

## Check and preview

Verify the ZIP against the adjacent `.sha256`, extract into a clean directory and review the source. Checksums verify consistency, not authenticity. Inside the version directory:

```sh
sha256sum -c SHA256SUMS && python3 -B -m unittest -v
uname -r
sudo grub2-editenv - list
sudo grubby --info=DEFAULT
sudo grubby --info=ALL
sudo /usr/bin/python3 -I -B honor.py status
```

Both the default ID and `saved_entry` must name the stock 7.3.9 entry with matching kernel and initramfs and no experimental CPIO. No pending `next_entry`, automatic saving of manual selections, custom tuned options or existing initcall blacklist. Expect `stock` and `absent`; runtime evidence alone cannot identify the selected menu title. Keep identifiers and raw logs private.

```sh
sudo /usr/bin/python3 -I -B honor.py preview --tdx
```

For base mode omit `--tdx` during both preview and installation. Verify the title, kernel, archive digest and IOMMU policy. Stop on any mismatch, existing or partial installation, or `STOP` message.

## Optional installation

Only after a successful preview, tested recovery and acceptance of the risks:

```sh
sudo /usr/bin/python3 -I -B honor.py install --tdx --accept-dma-risk --recovery-tested
sudo grubby --info=ALL
sudo grub2-editenv - list
```

Check that only `/boot/honor-042-7.3.9-300.fc45.x86_64.cpio` and `/boot/loader/entries/honor-042-<stock-ID>.conf` were added. The dedicated CPIO precedes the original initramfs. Check the stock default, all earlier entries and Rescue. No BIOS writes, initramfs replacement or automatic reboot. Rollback on failed postchecks is best effort.

Manually select the full test title on the next boot. Run `status` again and check `sudo journalctl -b -k` for Rev 4, Passthrough, AZAL, SCMD and errors. Only `explicit skip=True` indicates an explicit kernel skip message. Test audio, input, virtualization and a short suspend before longer trials.

## Recovery

Select the stock 7.3.9 entry without `TEST`, using external recovery media if needed. Before switching profiles or upgrading the kernel or BIOS, boot stock with the stock default and run:

```sh
sudo /usr/bin/python3 -I -B honor.py remove
sudo grubby --info=ALL
sudo grub2-editenv - list
```

Removal matches this release's files only, entry first. If files, firmware or defaults changed or another entry references the archive, stop and inspect. Never use wildcard deletion.
