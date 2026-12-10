import tempfile
import unittest
from pathlib import Path
from scripts.research.literature_store import add,search,arxiv_download
from scripts.research.research_knowledge import load_registry as load

class StoreTests(unittest.TestCase):
    def test_persistent(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/"paper.txt"; db=root/"index.sqlite"
            p.write_text("Risk control\nIndependent calibration",encoding="utf-8")
            a=add(db,p,"fixture"); b=add(db,p,"fixture")
            self.assertEqual(a,b)
            hits=search(db,"calibration")
            self.assertEqual(len(hits),1)
            self.assertEqual(hits[0]["source_sha256"],a["source_sha256"])
            p.write_text("Different version",encoding="utf-8")
            self.assertNotEqual(add(db,p,"fixture")["id"],a["id"])
            self.assertEqual(search(db,"unrelated"),[])
    def test_download(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"paper.pdf"
            a=arxiv_download("2107.07511v1",p,lambda url:b"%PDF-fixture")
            self.assertEqual(a["url"],"https://arxiv.org/pdf/2107.07511v1")
            with self.assertRaises(FileExistsError):arxiv_download("2107.07511v1",p,lambda url:b"%PDF-fixture")
            with self.assertRaises(ValueError):arxiv_download("https://example.org",p)
            with self.assertRaises(ValueError):arxiv_download("2107.07511v1",p,lambda url:b"html")
    def test_theorem_target(self):
        self.assertGreaterEqual(len(load("theorems")),100)
