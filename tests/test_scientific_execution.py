import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from scripts.scientific_loop import falsify, decide
from scripts.research_memory import add, search
from scripts.publication_pipeline import run

class ScientificTests(unittest.TestCase):
    def test_counterexample(self):
        h={"domains":{"x":["0","1/3","1"]},"assumptions":[{"coefficients":{"x":1},"op":">","rhs":0}],"claim":{"coefficients":{"x":1},"op":">=","rhs":"1/2"}}
        self.assertEqual(falsify(h)["point"],{"x":"1/3"})
        self.assertEqual(falsify(h,1)["status"],"BUDGET_EXHAUSTED")
        h["claim"]["rhs"]=0
        self.assertEqual(falsify(h)["status"],"FINITE_GRID_ONLY")
    def test_decision(self):
        ledger={"split":"validation","trials":[{"status":"KEEP","value":2},{"status":"KEEP","value":1}]}
        self.assertEqual(decide(ledger,"min",0.5,4)["action"],"FREEZE_FOR_INDEPENDENT_CONFIRMATION")
        ledger["split"]="test"
        with self.assertRaises(ValueError):decide(ledger,"min",0.5,4)
    def test_memory(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);e=p/"evidence";e.write_text("data");db=p/"memory.sqlite"
            add(db,"a","risk control","observed",e);add(db,"b","risk bound","unresolved",e)
            self.assertEqual(len(search(db,"risk",["a"])),1)
            self.assertEqual(len(search(db,"risk",["a","b"])),2)
            e.write_text("modified")
            self.assertEqual(search(db,"risk",["a"])[0]["integrity"],"STALE")
    def test_publication_chain(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);t=p/"template";t.mkdir()
            (t/"main.tex").write_text("% SIMPLTX_BODY")
            b=p/"body.tex";b.write_text("body")
            s=p/"spec.json";s.write_text("{}")
            def figure(spec,out,exe,allow):
                f=out/"figure";f.mkdir(parents=True)
                (f/"figure.pdf").write_bytes(b"%PDF-fixture")
                return {"status":"RENDERED"}
            def compiler(argv,**kw):
                (kw["cwd"]/"main.pdf").write_bytes(b"%PDF-fixture")
                return SimpleNamespace(returncode=0,stdout=b"",stderr=b"")
            with patch("scripts.publication_pipeline.render",side_effect=figure),patch("scripts.publication_pipeline.subprocess.run",side_effect=compiler):
                result=run(t,b,s,p/"out","ICML","fixture",True,"fixture")
            self.assertEqual(result["status"],"PDF_BUILT")
            self.assertIn("paper/main.pdf",result["artifacts"])
