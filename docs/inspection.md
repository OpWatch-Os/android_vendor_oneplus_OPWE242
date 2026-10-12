# Offline path and ELF inventory

`tools/inspect_vendor_tree.py` inspects an already-extracted local filesystem
tree. It reads the public `requirements.json` and accesses only the listed
software partition paths. It does not connect to a Watch, download firmware,
run any extracted code, modify the input files or create a ROM.

Run with Python 3.10 or later from this repository:

```sh
python3 tools/inspect_vendor_tree.py --root /path/to/extracted-stock
```

The root must contain directories such as `system/`, `vendor/`, `system_ext/`
and `product/`. Paths in the JSON report are Android paths from the public
descriptor, without host directory names or device identifiers. The report
includes availability, observed size/mode, SHA-256 and ELF header architecture
when recognized. File contents are not copied into the report.

To save a report, select a **new file under the current working directory**:

```sh
python3 tools/inspect_vendor_tree.py --root /path/to/extracted-stock --output local-report.json
```

The output's parent directory must already exist, existing files are refused
and output parents may not be detected symbolic links or reparse points. Keep
reports local; review their contents before choosing to publish any summary.

Inputs must be a stable, offline directory tree during inspection. Detected
symlinks, Windows reparse points, directories and special files are skipped;
the tool does not claim race-free isolation against another process changing
the tree concurrently. It checks metadata before and after reading and
records changed files as unverified. Default hash size limit is 1 GiB per file;
`--max-file-bytes` can select a bound up to 20 GiB.

ELF32/ELF64, endianness, machine number, version and header size are inspected.
This is not a complete ELF verifier or linker analysis. A valid ARM32 header
does not establish whether a library can be loaded by a particular service,
its dependencies resolve or its ABI matches the target. Availability and hash
also grant no rights to reuse or redistribute the named software.

The observed mode belongs to the host copy. A Windows extraction can lose
original POSIX owners/modes, symlink topology and SELinux xattrs. Original image
metadata and VINTF/SELinux/runtime checks remain independent requirements.

Synthetic checks require no stock files:

```sh
python3 tests/test_inspect_vendor_tree.py -v
```

They cover ARM32/little-endian and AArch64/big-endian headers, invalid/truncated
headers, exact hashes, size limits, missing/nonregular paths, descriptor field
allowlisting, traversal/duplicate rejection and skipping a symbolic link.
The link check is skipped only on hosts that cannot create a test symlink.
