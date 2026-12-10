import sys
import tempfile
import unittest
from pathlib import Path
from scripts.core.record_run import record
from scripts.core.audit import audit_run

class RecorderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_success(self):
        path, data = record(self.root, "r1", [sys.executable, "-c", "print(123)"], 10)
        self.assertEqual(data["status"], "PASS")
        self.assertEqual(audit_run(path), [])
        self.assertEqual((path.parent / "stdout.log").read_text().strip(), "123")
        with self.assertRaises(FileExistsError):
            record(self.root, "r1", [sys.executable, "-c", "pass"], 10)

    def test_failure(self):
        path, data = record(self.root, "r2", [sys.executable, "-c", "raise SystemExit(7)"], 10)
        self.assertEqual(data["exit_code"], 7)
        self.assertTrue(audit_run(path))

    def test_timeout(self):
        path, data = record(self.root, "r3", [sys.executable, "-c", "import time; time.sleep(10)"], 1)
        self.assertEqual(data["status"], "FAIL")
        self.assertEqual(data["exit_code"], 124)

    def test_missing_executable(self):
        path, data = record(self.root, "r4", [str(self.root / "missing")], 10)
        self.assertEqual(data["status"], "NOT_RUN")
        self.assertTrue(audit_run(path))

    def test_traversal(self):
        with self.assertRaises(ValueError):
            record(self.root, "../escape", [sys.executable], 10)
