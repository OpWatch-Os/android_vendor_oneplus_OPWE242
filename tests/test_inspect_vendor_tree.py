# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 OpWatch-Os contributors
"""Synthetic ELF, hash and path-boundary checks; no stock files or device needed."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("inspector", REPO / "tools/inspect_vendor_tree.py")
inspector = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inspector)


def elf_fixture(bits, big_endian=False):
    size = 52 if bits == 32 else 64
    header = bytearray(size)
    header[:7] = b"\x7fELF" + bytes((1 if bits == 32 else 2, 2 if big_endian else 1, 1))
    order = ">" if big_endian else "<"
    struct.pack_into(order + "H", header, 18, 40 if bits == 32 else 183)
    struct.pack_into(order + "I", header, 20, 1)
    struct.pack_into(order + "H", header, 40 if bits == 32 else 52, size)
    return bytes(header)


def requirement(path="/vendor/lib/example.so"):
    return {"path": path, "groups": ["graphics"], "kind": "binary", "scope": "stock_runtime"}


class InspectionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="inspect-check-", dir=REPO)
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def test_architecture_and_byte_order(self):
        arm = inspector.elf_header(elf_fixture(32))
        arm64 = inspector.elf_header(elf_fixture(64, big_endian=True))
        self.assertEqual((arm["class_bits"], arm["machine"], arm["byte_order"]), (32, "EM_ARM", "little"))
        self.assertEqual((arm64["class_bits"], arm64["machine"], arm64["byte_order"]), (64, "EM_AARCH64", "big"))
        self.assertFalse(inspector.elf_header(elf_fixture(32)[:19])["header_valid"])
        invalid = bytearray(elf_fixture(64))
        invalid[52:54] = b"\x00\x00"
        self.assertFalse(inspector.elf_header(invalid)["header_valid"])

    def test_complete_hash_and_file_limit(self):
        file = self.root / "vendor/lib/example.so"
        file.parent.mkdir(parents=True)
        content = elf_fixture(32) + b"fixture-content"
        file.write_bytes(content)
        report = inspector.inspect_file(self.root, requirement(), 1024)
        self.assertEqual(report["status"], "inspected")
        self.assertEqual(report["bytes"], len(content))
        self.assertEqual(report["sha256"], hashlib.sha256(content).hexdigest())
        self.assertNotIn(str(self.root), json.dumps(report))
        self.assertEqual(inspector.inspect_file(self.root, requirement(), 10)["status"], "oversize_skipped")

    def test_missing_and_nonregular(self):
        self.assertEqual(inspector.inspect_file(self.root, requirement(), 1024)["status"], "missing")
        (self.root / "vendor/lib/example.so").mkdir(parents=True)
        self.assertEqual(inspector.inspect_file(self.root, requirement(), 1024)["status"], "not_regular_file")

    def test_descriptor_fields_are_allowlisted(self):
        path = self.root / "requirements.json"
        descriptor = {"schema_version": 1, "device": "OPWE242", "path_count": 1,
                      "requirements": [{**requirement(), "host_path": "private-value", "acquisition_status": "private-value"}]}
        path.write_text(json.dumps(descriptor))
        _, items, _ = inspector.load_requirements(path)
        self.assertEqual(items, [requirement()])

    def test_descriptor_rejects_escapes_and_duplicates(self):
        path = self.root / "requirements.json"
        for bad in ("/data/example", "/vendor/../example", "/vendor/lib/example\\escape", "/vendor//lib/example.so"):
            descriptor = {"schema_version": 1, "device": "OPWE242", "path_count": 1,
                          "requirements": [requirement(bad)]}
            path.write_text(json.dumps(descriptor))
            with self.assertRaises(ValueError):
                inspector.load_requirements(path)
        path.write_text(json.dumps({"schema_version": 1, "device": "OPWE242", "path_count": 2,
                                    "requirements": [requirement(), requirement()]}))
        with self.assertRaises(ValueError):
            inspector.load_requirements(path)

    def test_symbolic_link_escape_is_skipped(self):
        outside = self.root / "outside-file"
        outside.write_bytes(elf_fixture(64))
        link = self.root / "vendor/lib/example.so"
        link.parent.mkdir(parents=True)
        try:
            link.symlink_to(outside)
        except OSError:
            self.skipTest("Host does not permit creating a test symbolic link")
        result = inspector.inspect_file(self.root, requirement(), 1024)
        self.assertEqual(result["status"], "symlink_or_reparse_skipped")
        self.assertNotIn("sha256", result)


if __name__ == "__main__":
    unittest.main()
