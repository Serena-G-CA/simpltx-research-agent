import shutil
import tempfile
import unittest
from pathlib import Path
from scripts.latex_check import check
from scripts.paper_tasks import grade,verify,ROOT

class RevisionTests(unittest.TestCase):
    def test_fixture_reference_and_input(self):
        self.assertTrue(verify())

    def test_data_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"candidate"
            shutil.copytree(ROOT/"numbers/reference",p)
            (p/"results.csv").write_text("method,accuracy\nbaseline,0.52\nnew,0.99\n")
            self.assertFalse(grade("numbers",p)["pass"])

    def test_stale_abstract(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"candidate"
            shutil.copytree(ROOT/"numbers/reference",p)
            source=p/"main.tex"
            source.write_text(source.read_text().replace("5 percentage points. % AUDIT:abstract","15 percentage points. % AUDIT:abstract"))
            self.assertFalse(grade("numbers",p)["checks"]["abstract"])

    def test_missing_graphics_and_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"main.tex"
            p.write_text(r"\includegraphics{missing.pdf}"+"\n"+r"\input{../outside}")
            self.assertEqual({e["code"] for e in check(p)["errors"]},{"missing_file","path_escape"})

    def test_duplicate_labels_and_cycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"main.tex"
            p.write_text(r"\label{x}\label{x}\input{main}")
            self.assertEqual({e["code"] for e in check(p)["errors"]},{"duplicate_label","include_cycle"})

    def test_comments_not_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"main.tex"
            p.write_text("% "+r"\ref{missing}"+"\n"+r"\label{ok}\ref{ok}")
            self.assertTrue(check(p)["pass"])
