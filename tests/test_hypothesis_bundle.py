import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from scripts.mathematics.hypothesis_loop import run
from scripts.publication.submission_bundle import bundle

class HypothesisBundle(unittest.TestCase):
    def test_hypothesis(self):
        with tempfile.TemporaryDirectory() as d:
            state=run("test",lambda r:json.dumps({"statement":"x squared nonnegative","problem":{"variables":["x"],"goal":[{"powers":[2],"coefficient":1}]}}),Path(d)/"run",1)
            self.assertEqual(state["attempts"][0]["status"],"PROVED")
    def test_bundle(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);root=p/"paper";root.mkdir()
            (root/"main.tex").write_text("test")
            (root/"main.pdf").write_bytes(b"%PDF-1.4\n")
            (root/".env").write_text("private")
            # Stub PDF parser only for this archive fixture.
            from unittest.mock import patch
            with patch.dict("sys.modules",{"pypdf":None}):
                m=bundle(root,p/"paper.zip","example")
            with zipfile.ZipFile(p/"paper.zip") as z:
                self.assertNotIn(".env",z.namelist())
                self.assertIn("submission-manifest.json",z.namelist())
            self.assertEqual(m["status"],"MANUAL_REVIEW_REQUIRED")
