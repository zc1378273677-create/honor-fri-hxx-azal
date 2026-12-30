%global appid io.github.zc1378273677_create.HFL
%global policy io.github.zc1378273677-create.hfl.repair.policy

Name:           honor-fix-linux
Version:        0.6.0
Release:        10%{?dist}
Summary:        HFL sleep diagnostics, reversible boot repairs and GRUB menu visibility
# No project-wide license has been selected. The bundled FRIFAN SSDT is GPL-2.0-only.
License:        LicenseRef-Not-Specified AND GPL-2.0-only
URL:            https://github.com/zc1378273677-create/honor-fri-hxx-azal
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  python3 >= 3.11
BuildRequires:  desktop-file-utils
Requires:       python3 >= 3.11
Requires:       python3-gobject-base
Requires:       gtk4 >= 4.18
Requires:       libadwaita >= 1.7
Requires:       glycin-loaders
Requires:       rpm
Requires:       python3-libdnf5 >= 5.4.10.0
Requires:       /usr/bin/pkexec
Requires:       /usr/bin/grubby
Requires:       /usr/bin/grub2-editenv
Requires:       /usr/bin/restorecon
Requires:       /usr/bin/matchpathcon
Requires:       systemd
Requires:       systemd-udev
Requires:       dracut
Requires:       cpio
Requires:       util-linux
Requires:       zstd
Requires:       xz
Requires:       gzip

%description
HFL is an unofficial tool for HONOR laptops, initially targeting the FRI-H56
on Fedora. The desktop and terminal share the same read-only diagnostics.
The desktop also shows current-boot sleep data and listens for resume events
while open. The offline comparison covers the v0.5.0 payload and boot entries.
An explicit administrator-authorized GTK transaction can create or remove
independent HFL entries or reversibly replace the running kernel's verified
HONOR 0.5.0 entry. A separate opt-in setting controls the Fedora GRUB menu.
On a supported fresh Workstation install the confirmed repair can request a
one-time GRUB menu display, preserving the saved entry and auto-hide policy.
The kernel view separates loaded repairs, boot files and compatibility.
An additional explicit operation can select the running kernel's verified
HFL or stock entry as the daily GRUB default without changing any entry.
On explicit confirmation, retain two tested kernel and module sets using
an exact DNF5 exclusion drop-in. Recheck recorded boot pairs before fallback.
Installing the package does not change DNF settings, boot settings or install a kernel hook.

%prep
%autosetup

%build
mkdir app
mv hfl/packaging/%{appid}.desktop hfl/packaging/hfl-verify hfl/packaging/hfl-repair hfl/packaging/%{policy} .
rmdir hfl/packaging
mv hfl app/
printf 'from hfl.__main__ import main\nraise SystemExit(main(version="%{version}-%{release}"))\n' > app/__main__.py
# Rebuild the same application independently of checkout mtimes, timezone
# or filesystem traversal order. Keep package resources and directory entries.
/usr/bin/python3 -I -B - <<'PYAPP'
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
root = Path('app')
with open('hfl', 'wb') as dst:
    dst.write(b'#!/usr/bin/python3 -I\n')
    with ZipFile(dst, 'w') as archive:
        for path in sorted(root.rglob('*')):
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                raise ValueError(path)
            name = path.relative_to(root).as_posix()
            if path.is_dir():
                directory = ZipInfo(name + '/')
                directory.external_attr = (0o40755 << 16) | 0x10
                archive.writestr(directory, b'')
            else:
                info = ZipInfo(name)
                info.external_attr = 0o100644 << 16
                archive.writestr(info, path.read_bytes(), ZIP_DEFLATED)
PYAPP
chmod 0755 hfl

%install
install -Dpm0755 hfl %{buildroot}%{_bindir}/hfl
install -Dpm0755 hfl-verify %{buildroot}%{_libexecdir}/hfl-verify
install -Dpm0755 hfl-repair %{buildroot}%{_libexecdir}/hfl-repair
install -Dpm0644 %{policy} %{buildroot}%{_datadir}/polkit-1/actions/%{policy}
install -Dpm0644 %{appid}.desktop %{buildroot}%{_datadir}/applications/%{appid}.desktop
install -Dpm0644 app/hfl/ui/hfl.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{appid}.svg

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{appid}.desktop
%{buildroot}%{_bindir}/hfl gui --help | grep -q -- --compare
%{buildroot}%{_bindir}/hfl compare --json | /usr/bin/python3 -I -B -c 'import json, sys; x = json.load(sys.stdin); assert x["version"] == "%{version}" and x["payload"]["cpio"]["identical"] is True'
%{buildroot}%{_bindir}/hfl kernels --help | grep -q -- --verify
%{buildroot}%{_libexecdir}/hfl-verify --apply && exit 1 || test $? -eq 2
%{buildroot}%{_libexecdir}/hfl-repair --apply && exit 1 || test $? -eq 2
/usr/bin/python3 -I -B -c 'import xml.etree.ElementTree as E; a = E.parse("%{policy}").find("action"); assert a.findtext("defaults/allow_active") == "auth_admin" and a.findtext("annotate") == "%{_libexecdir}/hfl-repair"'
%{buildroot}%{_bindir}/hfl --version
/usr/bin/python3 -I -B -c 'import sys; sys.path.insert(0, "%{buildroot}%{_bindir}/hfl"); from hfl import dashboard, replacement, grub_menu, repair, stable, retention; assert dashboard.Sleep().success is None and repair.GRUB_MENU == "grub-menu" and set(repair.SWITCH) == {"replace", "restore"} and not repair.available()'
%{buildroot}%{_bindir}/hfl inspect --help | grep -q -- --brief
%{buildroot}%{_bindir}/hfl preview --help > /dev/null

%files
%license app/hfl/notices/COPYING.GPL-2.0 app/hfl/notices/FRIFAN.dsl app/hfl/notices/NOTICE.md
%{_bindir}/hfl
%{_libexecdir}/hfl-verify
%{_libexecdir}/hfl-repair
%{_datadir}/polkit-1/actions/%{policy}
%{_datadir}/applications/%{appid}.desktop
%{_datadir}/icons/hicolor/scalable/apps/%{appid}.svg

%changelog
* Wed Dec 30 2026 HFL maintainers - 0.6.0-10
- First HFL desktop release for Fedora 45, upgrading the trial series in place.
- Make the public build independent of machine firmware and archived plugins.
- Include the GPL-2.0-only FRIFAN source, build instructions and license.

* Wed Dec 30 2026 HFL local test - 0.6.0-9.trial
- Record a confirmed kernel and repair, keep the previous one and recover across versions.
- Retain exact kernel and module builds under DNF5; add explicit release and stock boot.
- Separate same-kernel plugin restoration from choosing a confirmed fallback.

* Wed Dec 30 2026 HFL local test - 0.6.0-8.trial
- Distinguish boot evidence from installed repairs, backups and kernel checks.
- Add an opt-in same-version HFL or stock GRUB preference with rollback.
- Separate daily boot selection from restoring the 0.5.0 update plugin.

* Wed Dec 30 2026 HFL local test - 0.6.0-7.trial
- Offer one GRUB menu display for confirmed fresh Workstation installs.
- Preserve the original boot entry, default, Rescue and permanent menu preference.

* Wed Dec 30 2026 HFL local test - 0.6.0-6.trial
- Simplify overview, kernels and repair; move trial rollback into Repair.
- Report current-boot sleep events and refresh sleep statistics after resume.

* Wed Dec 30 2026 HFL local test - 0.6.0-5.trial
- Add an authenticated show/auto-hide setting for the Fedora GRUB menu.
- Preserve saved and one-shot entries, timeout, kernel parameters and HFL files.

* Wed Dec 30 2026 HFL local test - 0.6.0-4.trial
- Recognize inactive Fedora fallback counting without accepting arbitrary defaults.
- Keep active boot counters blocked and identify the failing GRUB check in the GUI.

* Wed Dec 30 2026 HFL local test - 0.6.0-3.trial
- Add one-click replacement and restoration of a verified HONOR 0.5.0 pair.
- Preserve the original GRUB menu ID, stock fallback and system parameters.

* Wed Dec 30 2026 HFL local development - 0.6.0-2.repair
- Enable opt-in repair transactions in the installed GTK application.
- Isolate the helper, require fresh administrator authorization and explicit confirmations.
- Keep installation, kernel hooks, boot selection and reboot separate.

* Wed Dec 30 2026 HFL local build - 0.6.0-1
- Compare the actual FRI-H56 firmware payload and BLS rendering against v0.5.0.
- Include the redacted comparison and allow offline GTK rebuilds without a host scan.
- Identify the new entry as HFL 0.6.0; keep the existing HONOR plug-in untouched.

* Wed Dec 30 2026 HFL local development - 0.1.0~dev9-1
- Recognize existing HONOR patches across installed Fedora kernels.
- Add a metadata-only inventory and opt-in, read-only RPM verification helper.

* Wed Dec 30 2026 HFL local development - 0.1.0~dev8-1
- Separate locked inspection and commit; bind prompts to redacted change scopes.
- Recheck files and kernel RPM evidence after consent. No privileged launcher.

* Wed Dec 30 2026 HFL local development - 0.1.0~dev7-1
- Add a read-only per-kernel operation review with blockers, scope and recovery.
- Share host, image and ACPI layout checks with the Fedora transaction.

* Wed Dec 30 2026 HFL local development - 0.1.0~dev6-1
- Add a GTK 4/libadwaita desktop for the same read-only live assessment.
- Ship a launcher and icon, without privileged actions, hooks or scriptlets.

* Wed Dec 30 2026 HFL local development - 0.1.0~dev5-1
- Protect running and recent kernel versions in diagnostics; support internal
  rollback of HFL pairs across kernels without removing any kernel packages.

* Wed Dec 30 2026 HFL local development - 0.1.0~dev4-1
- Recognize per-kernel wake settings and track internal parameter ownership.
- Report live and persistent parameter counts without changing boot settings.

* Tue Dec 29 2026 HFL local development - 0.1.0~dev3-1
- Bind the internal Fedora transaction to packaged profiles and current host inputs.

* Tue Dec 29 2026 HFL local development - 0.1.0~dev2-1
- Add brief status and protected Fedora transaction backend, no active writer.

* Tue Dec 29 2026 HFL local development - 0.1.0~dev1-1
- Package the standalone HFL CLI; no kernel hooks or scriptlets.
