import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from scripts.mathematics.scientific_loop import falsify, decide
from scripts.research.research_memory import add, search
from scripts.publication.full_publication import run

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
            self.assertEqual(search(db,"risk",["a"],verified_only=True),[])
    def test_publication_chain(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);t=p/"template";t.mkdir()
            (t/"main.tex").write_text("% SIMPLTX_BODY\n"+r"\bibliography{simpltx-refs}")
            b=p/"body.tex";b.write_text(r"Body \cite{a} \includegraphics{simpltx-figure-1.pdf}")
            today=dt.date.today()
            row=dict(key="a",kind="inproceedings",title="Fixture",authors=["Doe, Jane"],year=today.year,venue="ICML",url="https://example.org/paper",evidence="section 2",checked_on=str(today),top_venue=True)
            s=p/"assets.json";s.write_text(json.dumps({"references":[row],"figures":[{}]}))
            def figure(specs,source,out,exe):
                f=out/"figure-1/figure";f.mkdir(parents=True)
                (f/"figure.pdf").write_bytes(b"%PDF-fixture")
                return [{"status":"RENDERED"}]
            def compiler(argv,**kw):
                (kw["cwd"]/"main.pdf").write_bytes(b"%PDF-fixture")
                return SimpleNamespace(returncode=0,stdout=b"",stderr=b"")
            with patch("scripts.publication.full_publication.figures",side_effect=figure),patch("scripts.publication.full_publication.shutil.which",return_value="fixture"),patch("scripts.publication.full_publication.subprocess.run",side_effect=compiler),patch("scripts.publication.full_publication.inspect_pdf",return_value={"status":"PASS"}):
                result=run(t,b,s,p/"out","ICML","fixture",True,True)
            self.assertEqual(result["status"],"PDF_BUILT")
            self.assertIn("paper/main.pdf",result["artifacts"])
            self.assertEqual(result["citations"],["a"])
            self.assertTrue(result["preflight"]["pass"])
