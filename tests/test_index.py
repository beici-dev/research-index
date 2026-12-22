"""research-index 的行为测试（通过 CLI 子进程）。"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RI = Path(__file__).resolve().parents[1] / "ri"


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.db = str(Path(self._tmp.name) / "index.json")

    def tearDown(self):
        self._tmp.cleanup()

    def ri(self, *args):
        return subprocess.run([sys.executable, str(RI), "--file", self.db, *args],
                              capture_output=True, text=True, timeout=60)


class IndexTest(Base):
    def test_add_list_update(self):
        r = self.ri("add", "--id", "assay", "--question", "可验证科研栈",
                     "--status", "published", "--priority", "P0",
                     "--repo", "https://github.com/beici-dev/assay")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = self.ri("list")
        self.assertIn("assay", r.stdout)
        r = self.ri("update", "--id", "assay", "--doi", "10.5281/zenodo.1")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(Path(self.db).read_text(encoding="utf-8"))
        entry = data["entries"][0]
        self.assertEqual(entry["doi"], "10.5281/zenodo.1")
        self.assertEqual(entry["status"], "published")  # 未改的字段保留
        self.assertEqual(entry["repos"], ["https://github.com/beici-dev/assay"])

    def test_duplicate_add_fails(self):
        self.ri("add", "--id", "x", "--question", "q")
        r = self.ri("add", "--id", "x", "--question", "q")
        self.assertEqual(r.returncode, 1)

    def test_update_missing_fails(self):
        r = self.ri("update", "--id", "nope", "--status", "merged")
        self.assertEqual(r.returncode, 1)

    def test_report_groups_by_status(self):
        self.ri("add", "--id", "a", "--question", "问题 A", "--status", "blocked")
        self.ri("add", "--id", "b", "--question", "问题 B", "--status", "published")
        r = self.ri("report")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("## blocked（1）", r.stdout)
        self.assertIn("## published（1）", r.stdout)

    def test_invalid_status_rejected(self):
        r = self.ri("add", "--id", "x", "--question", "q", "--status", "nope")
        self.assertEqual(r.returncode, 2)

    def test_corrupt_file_fails_cleanly(self):
        Path(self.db).write_text("{not json", encoding="utf-8")
        r = self.ri("list")
        self.assertEqual(r.returncode, 1)
        self.assertIn("无法读取索引", r.stderr)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
