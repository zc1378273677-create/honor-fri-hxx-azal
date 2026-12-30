# HFL component notices

HFL is an independent project. HONOR is used to identify the hardware; the
project is not affiliated with or endorsed by the manufacturer. This release
does not add a project-wide license or change the terms of earlier releases.

`FRIFAN.dsl` is the project's ACPI fan telemetry SSDT source. It is provided
under **GPL-2.0-only**; see `COPYING.GPL-2.0`. The separate SSDT data in
`hfl/patch.py` (`FAN`) was compiled from that exact source using iASL
20260930. No manufacturer DSDT is included. To reproduce just the small
fan table in a temporary directory, without loading it:

```sh
work=$(mktemp -d)
iasl -p "$work/FRIFAN" hfl/notices/FRIFAN.dsl
python3 -B -c 'from hfl.patch import FAN; from pathlib import Path; import sys; assert Path(sys.argv[1]).read_bytes() == FAN' "$work/FRIFAN.aml"
```

The source and license are included in the standalone zipapp under `hfl/notices/`
and also installed by the RPM under `/usr/share/licenses/honor-fix-linux/`.
System tools and libraries are external dependencies, not bundled executables.
