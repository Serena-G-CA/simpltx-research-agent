import json
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.publication.publication_bridge import render
from scripts.research_cli import ROOT, main
from scripts.writing.polish import polish


class ManuscriptTests(unittest.TestCase):
    def test_edit_trace_and_scope(self):
        source = "In order to test H1, we used 42 trials.\r\nA significantly outperforms B.\n"
        draft, report = polish(source)
        self.assertEqual(draft, source.replace("In order to", "To"))
        self.assertEqual(report["claim_review"][0]["line"], 2)
        self.assertEqual(report["edits"][0]["column"], 1)
        self.assertEqual(polish(draft)[1]["edits"], [])

    def test_structured_text(self):
        source = r"""# In order to
| in order to |
We used $x$ in order to test \cite{a}.
~~~
in order to
~~~
\begin{align*}
in order to
\end{align*}
$$
in order to
$$
"""
        self.assertEqual(polish(source)[0], source)

    def test_preserve_source_and_review(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d)/"body.md", Path(d)/"revision"
            src.write_text("We have the ability to measure delay.")
            self.assertEqual(main(["polish", str(src), str(out)]), 0)
            self.assertEqual((out/"draft.md").read_text(), "We can measure delay.")
            self.assertIn("ability", src.read_text())
            self.assertEqual(len(json.loads((out/"review.json").read_text())["edits"]), 1)

    def test_bundled_validation(self):
        self.assertEqual(main(["figure", "validate", str(ROOT/"examples/figure.json")]), 0)

    @unittest.skipUnless(shutil.which("dot") and shutil.which("pdffonts"), "Graphviz and Poppler")
    def test_render_inventory_and_gate(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)/"render"
            spec = ROOT/"examples/figure.json"
            with self.assertRaises(ValueError):
                render(spec, out)
            result = render(spec, out, allow=True)
            self.assertIn("figure.svg", result["artifacts"])
            self.assertTrue((out/"figure/figure.pdf").read_bytes().startswith(b"%PDF"))
            audit = json.loads((out/"figure/audit.json").read_text())
            self.assertEqual(result["quality_gate"], audit["quality_gate"])
