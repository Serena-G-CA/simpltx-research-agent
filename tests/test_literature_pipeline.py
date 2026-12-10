import json
import tempfile
import unittest
from pathlib import Path
from scripts.research.literature_pipeline import ingest
from scripts.evaluation.real_paper_eval import freeze,plan,score,DIMENSIONS
from scripts.research.research_knowledge import load_registry as load

class PipelineTests(unittest.TestCase):
    def test_ingest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/"paper.txt"
            p.write_text("Risk control\nA valid p-value.\n",encoding="utf-8")
            m=ingest("risk control",[{"path":p,"reference":"fixture"}],root/"out")
            self.assertEqual(m["status"],"complete")
            self.assertEqual(m["evidence_candidates"][0]["start_line"],1)
            self.assertEqual(m["documents"][0]["source_sha256"],m["documents"][0]["text_sha256"])
            self.assertEqual(json.loads((root/"out/manifest.json").read_text())["status"],"complete")
    def test_failed_source(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(ingest("q",[{"path":Path(d)/"missing","reference":"x"}],Path(d)/"out")["status"],"failed")
    def test_eval(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"paper.tex";p.write_text("a")
            a=freeze(d);p.write_text("b")
            self.assertNotEqual(a,freeze(d))
        schedule=plan(["p1","p2"])
        grades=[{"blind_id":j["blind_id"],"status":"scored","fatal":False,"dimensions":dict.fromkeys(DIMENSIONS,2 if j["condition"]=="skill" else 1),"rationale":"fixture"} for j in schedule]
        report=score(schedule,grades)
        self.assertEqual(report["summary"]["skill"]["mean_score"],10)
        self.assertEqual(report["papers"][0]["skill_minus_base"],5)
        with self.assertRaises(ValueError):score(schedule,grades[:-1])
        grades[0]["fatal"]=True
        self.assertEqual(sum(x["fatal"] for x in score(schedule,grades)["summary"].values()),1)
    def test_theorem_dependencies(self):
        rows=load("theorems")
        self.assertGreaterEqual(len(rows),40)
        self.assertIn("markov",next(r for r in rows if r["id"]=="chebyshev")["dependencies"])
