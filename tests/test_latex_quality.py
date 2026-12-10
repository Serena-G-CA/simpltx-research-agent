import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

from scripts.publication.latex_check import format_policy, log_issues, font_rows, inspect_pdf

FONT_HEADER = ("name type encoding emb sub uni object ID\n"
               "----------------------------------------\n")
GOOD = FONT_HEADER + "ABCDEF+CMR10 Type 1 Builtin yes yes no 4 0\n"

class LatexQualityTests(unittest.TestCase):
    def test_log(self):
        log = ("Overfull \\hbox (1.5pt too wide) in paragraph\n"
               "Overfull \\vbox (2.0pt too high)\n"
               "LaTeX Font Warning: Font shape not available\n"
               "Missing character: There is no x in font\n"
               "LaTeX Warning: Citation x undefined\n"
               "LaTeX Warning: Label(s) may have changed.\n")
        self.assertEqual(len(log_issues(log)), 6)
        self.assertEqual(log_issues(log, 2), ["undefined_reference", "rerun_required",
                                             "font_substitution", "missing_glyph"])
        self.assertEqual(log_issues("Underfull \\hbox (badness 10000)"), [])

    def test_fonts(self):
        self.assertEqual(font_rows(GOOD), [{"name":"CMR10","type":"Type 1","embedded":True}])
        self.assertEqual(font_rows(FONT_HEADER + "X CID TrueType Identity-H no no yes 5 0\n")[0]["type"], "CID TrueType")
        with self.assertRaises(ValueError):
            font_rows("malformed")

    def test_policy(self):
        for p in ({"engine":"unknown"}, {"overfull_pt":float("nan")},
                  {"max_total_pages":True}, {"allowed_fonts":"CMR10"}, {"typo":1}):
            with self.subTest(p=p), self.assertRaises(ValueError):
                format_policy(p)

    def test_gate(self):
        with tempfile.TemporaryDirectory() as d:
            pdf = Path(d)/"main.pdf"
            pdf.write_bytes(b"%PDF-fixture")
            pdf.with_suffix(".log").write_text("clean")
            def run(argv, **kwargs):
                return SimpleNamespace(returncode=0, stdout=GOOD if argv[0]=="pdffonts" else "Pages: 3\n")
            with patch("scripts.publication.latex_check.shutil.which", side_effect=lambda x:x), \
                 patch("scripts.publication.latex_check.subprocess.run", side_effect=run):
                self.assertEqual(inspect_pdf(pdf)["status"], "PASS")
                report=inspect_pdf(pdf, {"max_total_pages":2, "allowed_fonts":["Other"]})
                self.assertEqual(report["status"], "BLOCKED")
                self.assertEqual(len(report["issues"]), 2)
                pdf.with_suffix(".log").unlink()
                self.assertEqual(inspect_pdf(pdf)["status"], "NOT_RUN")
            pdf.with_suffix(".log").write_text("clean")
            with patch("scripts.publication.latex_check.shutil.which", return_value=None):
                self.assertEqual(inspect_pdf(pdf)["status"], "NOT_RUN")

    def test_bad_fonts(self):
        with tempfile.TemporaryDirectory() as d:
            pdf=Path(d)/"main.pdf"
            pdf.write_bytes(b"%PDF-fixture")
            pdf.with_suffix(".log").write_text("clean")
            def run(argv, **kwargs):
                return SimpleNamespace(returncode=0, stdout=(FONT_HEADER+"F Type 3 Custom no no no 4 0\n") if argv[0]=="pdffonts" else "Pages: 1\n")
            with patch("scripts.publication.latex_check.shutil.which", side_effect=lambda x:x), \
                 patch("scripts.publication.latex_check.subprocess.run", side_effect=run):
                self.assertEqual(inspect_pdf(pdf)["issues"], ["unembedded font: F", "Type 3 font: F"])
