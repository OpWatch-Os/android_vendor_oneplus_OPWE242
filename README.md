# OPWE242 public vendor requirements

This repository contains a **public path descriptor**, not proprietary vendor
files. It supports research for the OnePlus Watch 3 43 mm (OPWE242) and the
experimental Android 17 / Wear OS 7 device scaffold.

`requirements.json` lists 84 paths observed in stock A.165 declarations and
the supporting graphics library sample. It groups candidates for MCU,
sensors, Health Services, graphics and vibration. It preserves the distinction
between runtime paths, configuration references, observed supporting
libraries and diagnostic behavior. Diagnostic entries do not automatically
belong in a custom ROM or authorize running factory commands.

The list contains no acquisition status, host paths, serials, networks,
credentials, source log lines or copied stock file contents. It is a starting
inventory rather than a complete proprietary-files list. A path being listed
does not prove its ABI, availability, redistribution rights, reachability or
necessity in the final product.

Any future private extraction must use stock material for the exact device
and build being analyzed. Keep extracted images and blobs outside this public
repository. Independently establish licensing, filesystem metadata, integrity,
ABI, dependencies, namespace, SELinux and VINTF behavior before integrating
anything. The published A.123 kernel source, older A.128 OTA and A.165 device
observations must not be treated as an interchangeable firmware set.

The offline [inventory tool](docs/inspection.md) reads only the public listed
paths in a stable local tree, records SHA-256 and ELF header architecture and
skips detected symlinks/reparse points. It never executes the files or accesses
a device/network. Its report is useful evidence without proving runtime
compatibility or reconstructing a flashable image.

No extraction or repacking scripts, proprietary makefiles, AVB keys, images,
MCU firmware, APK, ELF, OTA packages or binary release are included. No build,
repacked image, root, flash or hardware support is claimed. Filename ignore
rules reduce accidental additions; use an explicit allowlist and inspect each
commit before publication.

Original descriptor and documentation are licensed under Apache-2.0. This
license grants no license to the external stock software named by the paths.
