from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


MODULE_PATH = Path(__file__).with_name("doctor.py")
SPEC = importlib.util.spec_from_file_location("bk_doctor", MODULE_PATH)
assert SPEC and SPEC.loader
doctor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(doctor)


class DoctorTests(unittest.TestCase):
    def test_missing_root_needs_setup(self) -> None:
        self.assertEqual("NEEDS_SETUP", doctor.inspect(None)["overall"])

    def test_bk7258_requires_the_pinned_revision(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(doctor.subprocess, "run") as run:
            for revision, target, expected in (
                (doctor.BK7258_REVISION, "bk7258", "PASS"),
                ("a" * 40, "bk7258", "FAIL"),
                ("b" * 40, "bk7259", "PASS"),
            ):
                run.return_value.stdout = revision
                result = doctor.inspect(Path(directory), target)
                check = next(c for c in result["checks"] if c["name"] == "sdk-revision")
                self.assertEqual(check["status"], expected)

    def test_sdk_shape_is_checked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in doctor.REQUIRED_SDK_PATHS:
                path = root / relative
                if "." in path.name:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("test\n", encoding="utf-8")
                else:
                    path.mkdir(parents=True, exist_ok=True)
            result = doctor.inspect(root)
            self.assertTrue(all(item["status"] == "PASS" for item in result["checks"] if item["name"].startswith("sdk:")))


if __name__ == "__main__":
    unittest.main()
