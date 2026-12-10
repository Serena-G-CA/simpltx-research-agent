import unittest
import tempfile
import json
from pathlib import Path
from scripts.core.workbench import render
class WorkbenchTest(unittest.TestCase):
    def test_escape(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"run";p.mkdir()
            (p/"state.json").write_text(json.dumps({"status":"<script>","stages":{}}))
            page=render(d)
            self.assertIn("&lt;script&gt;",page)
            self.assertNotIn("<script>",page)
