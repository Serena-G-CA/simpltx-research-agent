import json
import tempfile
import unittest
from pathlib import Path
from scripts.core.research_orchestrator import run,STAGES
from scripts.evaluation.retrieval_benchmark import metrics,evaluate
from scripts.research.citation_graph import graph
from scripts.research.reasoning_engine import obligations
import hashlib
from scripts.research.hybrid_rag import build,query_index,catalog
from scripts.writing.claim_review import candidates,audit
from scripts.mathematics.formal_math import polynomial_identity,lean_check

class AgentTests(unittest.TestCase):
    def test_metrics(self):
        m=metrics(["a","b"],{"b":3},2)
        self.assertEqual(m["recall"],1)
        self.assertEqual(m["mrr"],.5)
        self.assertLess(m["ndcg"],1)
        self.assertEqual(evaluate()["cases"],12)
    def test_citations(self):
        g=graph([{"id":"W1","referenced_works":["https://openalex.org/W2"]}])
        self.assertEqual(len(g["nodes"]),2)
        self.assertEqual(g["edges"][0]["target"],"W2")
    def test_reasoning(self):
        self.assertTrue(obligations("control barrier function")["steps"])
    def test_workflow(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);inputs=root/"inputs";inputs.mkdir();(inputs/"paper.txt").write_text("fixture")
            cfg=root/"config.json";cfg.write_text(json.dumps({"question":"risk control","model_id":"fixture","model_command":["model"],"experiment_command":["experiment"],"experiment_outputs":["results.csv"],"timeout":5,"max_model_calls":9}))
            out=root/"output"
            writing_stages=[]
            def fake(argv,cwd,payload,timeout):
                if argv[0]=="model":
                    stage=cwd.name.split("-attempt-")[0]
                    request=json.loads(payload)
                    system=request["system"]
                    if stage in ("analysis","draft","review","revision"):
                        evidence=json.loads(request["user"])["observed_evidence"]["outputs"][0]
                        self.assertEqual(evidence["coverage"],"complete")
                        self.assertIn("accuracy,0.5",evidence["text"])
                    if stage in ("draft","review","revision"):
                        self.assertIn("## Abstract",system)
                        self.assertIn("### Abstract evidence anchors",system)
                        self.assertIn("## Introduction",system)
                        self.assertIn("## Method",system)
                        self.assertIn("## Introduction: decision, obstruction, mechanism",system)
                        self.assertIn("### Mechanism and assurance boundaries",system)
                        writing_stages.append(stage)
                    else:
                        self.assertNotIn("## Abstract",system)
                if argv[0]=="experiment":
                    (cwd/"results.csv").write_text("metric,value\naccuracy,0.5")
                return 0,"fixture output",""
            self.assertEqual(run(cfg,inputs,out,runner=fake)["status"],"BLOCKED")
            s=run(cfg,inputs,out,True,False,resume=True,runner=fake)
            self.assertEqual(s["status"],"BLOCKED")
            s=run(cfg,inputs,out,True,True,resume=True,runner=fake)
            self.assertEqual(s["status"],"DRAFT_READY")
            self.assertEqual(s["calls"],9)
            self.assertEqual(writing_stages,["draft","review","revision"])
            self.assertTrue(all(s["stages"][k]["status"]=="DONE" for k in STAGES))
            (out/s["draft"]).write_text("changed")
            with self.assertRaises(ValueError):run(cfg,inputs,out,True,True,resume=True,runner=fake)

class QualityTests(unittest.TestCase):
    def test_embeddings(self):
        docs=catalog()
        encode=lambda texts:[[1,0] if "cbf" in t.lower() else [0,1] for t in texts]
        idx=build(docs,encode,"fixture")
        self.assertEqual(query_index("cbf",idx,docs,encode,"fixture")["mode"],"hybrid")
        with self.assertRaises(ValueError):
            query_index("cbf",idx,dict(docs,extra="new"),encode,"fixture")
    def test_claims(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"paper.txt";p.write_text("We prove a bound.\nAccuracy improved by 5%.")
            self.assertEqual(len(candidates(p)["claims"]),2)
            e={"path":"paper.txt","sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"quote":"5%"}
            ledger=[{"claim_id":"c","claim":"accuracy","evidence":[e]}]
            self.assertEqual(audit(d,ledger)[0]["status"],"location_verified")
            p.write_text("changed")
            self.assertEqual(audit(d,ledger)[0]["status"],"binding_failed")
            e["path"]="../other.txt"
            with self.assertRaises(ValueError):audit(d,ledger)
    def test_math(self):
        try: import sympy
        except ImportError: self.skipTest("optional SymPy unavailable")
        t={"variables":["x"],"left":[{"powers":[1],"coefficient":"1/2"},{"powers":[1],"coefficient":"1/2"}],"right":[{"powers":[1],"coefficient":1}]}
        self.assertTrue(polynomial_identity(t)["pass"])
        t["right"][0]["coefficient"]=2
        self.assertFalse(polynomial_identity(t)["pass"])
        t={"variables":["x","y"],"left":[{"powers":[2,1],"coefficient":"1/3"},{"powers":[2,1],"coefficient":"2/3"},{"powers":[0,0],"coefficient":"0"}],"right":[{"powers":[2,1],"coefficient":1}]}
        self.assertTrue(polynomial_identity(t)["pass"])
    def test_lean_permission(self):
        with self.assertRaises(ValueError):lean_check("x.lean")
