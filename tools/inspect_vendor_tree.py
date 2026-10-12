#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 OpWatch-Os contributors
"""Inventory the public required paths in a local, already-extracted stock tree.

Reads only allowlisted regular files, skips detected symlinks/reparse points,
never executes firmware or accesses a device/network, and emits no host paths.
File hashes/ELF header fields do not establish runtime compatibility or rights.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys

PARTITIONS = {"system", "system_ext", "vendor", "product", "vendor_dlkm", "system_dlkm", "odm"}
SCOPES = {"stock_runtime", "configuration_reference", "observed_supporting_library", "stock_diagnostic_behavior"}
MACHINES = {3: "EM_386", 40: "EM_ARM", 62: "EM_X86_64", 183: "EM_AARCH64", 243: "EM_RISCV"}
DEFAULT_REQUIREMENTS = Path(__file__).resolve().parents[1] / "requirements.json"
CHUNK = 1024 * 1024
MAX_DESCRIPTOR_BYTES = 4 * 1024 * 1024


def load_requirements(path: Path) -> tuple[dict, list[dict], str]:
    with path.open("rb") as source:
        raw = source.read(MAX_DESCRIPTOR_BYTES + 1)
    if len(raw) > MAX_DESCRIPTOR_BYTES:
        raise ValueError("Requirements descriptor exceeds 4 MiB limit")
    document = json.loads(raw.decode("utf-8-sig"))
    if document.get("schema_version") != 1 or document.get("device") != "OPWE242":
        raise ValueError("Expected schema 1 OPWE242 requirements descriptor")
    requirements = document.get("requirements")
    if not isinstance(requirements, list) or not 1 <= len(requirements) <= 10000:
        raise ValueError("Expected bounded nonempty requirements list")
    seen, result = set(), []
    for item in requirements:
        if not isinstance(item, dict):
            raise ValueError("Requirement must be an object")
        value = item.get("path")
        if not isinstance(value, str) or "\\" in value or ":" in value or any(ord(char) < 32 for char in value):
            raise ValueError("Invalid Android requirement path")
        path = PurePosixPath(value)
        if not path.is_absolute() or len(path.parts) < 3 or path.parts[1] not in PARTITIONS or ".." in path.parts:
            raise ValueError("Requirement path outside allowed software partitions")
        if str(path) != value or value in seen:
            raise ValueError("Noncanonical or duplicate requirement path")
        scope = item.get("scope")
        if scope not in SCOPES:
            raise ValueError("Unknown requirement scope")
        groups = item.get("groups")
        if not isinstance(groups, list) or not all(isinstance(group, str) and group.isidentifier() for group in groups):
            raise ValueError("Invalid requirement groups")
        kind = item.get("kind")
        if not isinstance(kind, str) or not kind.isidentifier():
            raise ValueError("Invalid requirement kind")
        seen.add(value)
        # Positive field selection prevents copying private source metadata.
        result.append({"path": value, "groups": groups, "kind": kind, "scope": scope})
    if document.get("path_count") != len(result):
        raise ValueError("Descriptor path_count differs from requirements list")
    return document, result, hashlib.sha256(raw).hexdigest()


def is_link_or_reparse(info) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def checked_candidate(root: Path, android_path: str) -> tuple[Path | None, str, object | None]:
    candidate = root
    for part in PurePosixPath(android_path).parts[1:]:
        candidate = candidate / part
        try:
            info = candidate.lstat()
        except FileNotFoundError:
            return None, "missing", None
        except OSError:
            return None, "unreadable_metadata", None
        if is_link_or_reparse(info):
            return None, "symlink_or_reparse_skipped", None
    if not stat.S_ISREG(info.st_mode):
        return None, "not_regular_file", info
    # Additional containment check; parent links were already refused.
    if not candidate.resolve().is_relative_to(root):
        return None, "path_escape_skipped", None
    return candidate, "regular_file", info


def elf_header(header: bytes) -> dict:
    if header[:4] != b"\x7fELF":
        return {"format": "non_ELF"}
    if len(header) < 20:
        return {"format": "ELF", "header_valid": False, "reason": "truncated_header"}
    elf_class, byte_order = header[4:6]
    needed = {1: 52, 2: 64}.get(elf_class)
    if not needed or byte_order not in (1, 2) or len(header) < needed or header[6] != 1:
        return {"format": "ELF", "header_valid": False, "reason": "invalid_ident_or_truncated_header"}
    endian = "<" if byte_order == 1 else ">"
    machine = struct.unpack_from(endian + "H", header, 18)[0]
    version = struct.unpack_from(endian + "I", header, 20)[0]
    size_offset = 40 if elf_class == 1 else 52
    declared_header_size = struct.unpack_from(endian + "H", header, size_offset)[0]
    if version != 1 or declared_header_size != needed:
        return {"format": "ELF", "header_valid": False, "reason": "invalid_header_version_or_size"}
    return {"format": "ELF", "header_valid": True, "class_bits": 32 if elf_class == 1 else 64,
            "byte_order": "little" if byte_order == 1 else "big", "machine_id": machine,
            "machine": MACHINES.get(machine, "unknown_machine"), "declared_header_size": declared_header_size,
            "complete_ELF_or_ABI_compatibility_verified": False}


def inspect_file(root: Path, item: dict, hash_limit: int) -> dict:
    result = dict(item)
    path, status, initial_info = checked_candidate(root, item["path"])
    result["status"] = status
    if path is None:
        return result
    result["bytes"] = initial_info.st_size
    result["mode_octal_observed"] = format(stat.S_IMODE(initial_info.st_mode), "04o")
    result["mode_reflects_current_host_copy_not_original_image"] = True
    if initial_info.st_size > hash_limit:
        result["status"] = "oversize_skipped"
        return result
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
        with os.fdopen(descriptor, "rb") as stream:
            opened = os.fstat(stream.fileno())
            if not stat.S_ISREG(opened.st_mode) or (opened.st_dev, opened.st_ino) != (initial_info.st_dev, initial_info.st_ino):
                result["status"] = "changed_before_read"
                return result
            digest, copied, header = hashlib.sha256(), 0, b""
            while chunk := stream.read(CHUNK):
                copied += len(chunk)
                if copied > hash_limit:
                    result["status"] = "grew_over_limit"
                    return result
                if len(header) < 64:
                    header += chunk[:64 - len(header)]
                digest.update(chunk)
            final_info = os.fstat(stream.fileno())
        if copied != opened.st_size or (opened.st_size, opened.st_mtime_ns) != (final_info.st_size, final_info.st_mtime_ns):
            result["status"] = "changed_during_read"
            return result
        # Detect path replacement/link races after the read without printing targets.
        final_path, final_status, _ = checked_candidate(root, item["path"])
        if final_path is None or final_status != "regular_file":
            result["status"] = "changed_after_read"
            return result
        result.update(status="inspected", sha256=digest.hexdigest(), **elf_header(header))
    except OSError:
        # OSError strings include host paths; intentionally omit them.
        result["status"] = "read_failed"
    return result


def save_new_report(path: Path, report: dict) -> None:
    # An explicit new output file under the current directory; never overwrite.
    current = Path.cwd().resolve()
    target = path.absolute()
    if ".." in target.parts or not target.resolve().is_relative_to(current) or target == current:
        raise ValueError("Output must remain under the current working directory")
    if not target.parent.is_dir() or target.exists():
        raise ValueError("Output parent must exist and output must be a new file")
    parent = target.parent
    while parent != current:
        if is_link_or_reparse(parent.lstat()):
            raise ValueError("Output parent may not be a symlink/reparse point")
        parent = parent.parent
    with target.open("x", encoding="utf-8") as output:
        output.write(json.dumps(report, indent=2) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="Local tree containing system/, vendor/, etc.")
    parser.add_argument("--requirements", type=Path, default=DEFAULT_REQUIREMENTS)
    parser.add_argument("--output", type=Path, help="New report file under current directory; defaults to stdout")
    parser.add_argument("--max-file-bytes", type=int, default=1024**3, help="Hash size limit per file, default 1 GiB")
    args = parser.parse_args()
    if not 1 <= args.max_file_bytes <= 20 * 1024**3:
        parser.error("--max-file-bytes must be between 1 byte and 20 GiB")
    root_input = args.root.absolute()
    if not root_input.is_dir() or is_link_or_reparse(root_input.lstat()):
        raise ValueError("Stock root must be a real directory, not a link/reparse point")
    root = root_input.resolve()
    _, requirements, descriptor_hash = load_requirements(args.requirements)
    files = [inspect_file(root, item, args.max_file_bytes) for item in requirements]
    statuses = {}
    for item in files:
        statuses[item["status"]] = statuses.get(item["status"], 0) + 1
    report = {"schema_version": 1, "device": "OPWE242", "requirements_sha256": descriptor_hash,
              "generated_utc": datetime.now(timezone.utc).isoformat(), "path_count": len(files),
              "status_counts": statuses, "files": files, "device_accessed": False,
              "network_accessed": False, "stock_code_executed": False, "host_paths_emitted": False,
              "detected_symlinks_and_reparse_points_skipped": True, "max_file_bytes": args.max_file_bytes,
              "input_tree_must_be_stable_during_inspection": True,
              "runtime_compatibility_or_redistribution_rights_verified": False,
              "original_filesystem_metadata_preservation_verified": False}
    if args.output:
        save_new_report(args.output, report)
        print(json.dumps({"report_written": True, "path_count": len(files), "status_counts": statuses}))
    else:
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError, json.JSONDecodeError):
        # Avoid publishing host paths or file contents in error messages.
        print("Inspection refused or failed: verify descriptor, directory and output arguments.", file=sys.stderr)
        raise SystemExit(1)
