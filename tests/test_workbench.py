import json
import tempfile
import unittest
from pathlib import Path
from scripts.core.workbench import render

class WorkbenchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def state(self, name, data):
        path = self.root / name / "state.json"
        path.parent.mkdir()
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_escape(self):
        self.state("run", {"status": "<script>", "stages": {"<stage>": {"status": "<done>"}}})
        page = render(self.root)
        for escaped in ("&lt;script&gt;", "&lt;stage&gt;", "&lt;done&gt;"):
            self.assertIn(escaped, page)
        self.assertNotIn("<script>", page)

    def test_empty_and_malformed(self):
        self.state("bad", []).write_text("{", encoding="utf-8")
        self.state("bad-shape", {"stages": []})
        page = render(self.root)
        self.assertIn("No readable research checkpoints found.", page)
        self.assertIn("<strong>0</strong>", page)

    def test_dashboard_is_local_and_responsive(self):
        self.state("run", {"status": "COMPLETE", "calls": 3})
        page = render(self.root)
        for value in ("<strong>1</strong>", "COMPLETE", "<td>3</td>", "name=\"viewport\"", "Content-Security-Policy", "prefers-color-scheme"):
            self.assertIn(value, page)
        self.assertNotIn("https://", page)
        self.assertNotIn("<script", page)

    def test_status_is_visible_and_escaped(self):
        self.state("run", {"status": "<unsafe>"})
        self.assertIn('<span class="status">&lt;unsafe&gt;</span>', render(self.root))

    def test_symlink_and_oversized_are_omitted(self):
        path = self.state("large", {})
        path.write_bytes(b" " * 1_000_001)
        self.state("valid", {"status": "DONE"})
        link = self.root / "alias"
        try:
            link.symlink_to(self.root / "valid", target_is_directory=True)
        except OSError:
            self.skipTest("symlinks unavailable")
        page = render(self.root)
        self.assertIn("<strong>1</strong>", page)
        self.assertNotIn('scope="row">alias', page)
        self.assertNotIn('scope="row">large', page)
