import json
import tempfile
import unittest
from pathlib import Path
from scripts.research_orchestrator import run,STAGES
from scripts.retrieval_benchmark import metrics,evaluate
from scripts.citation_graph import graph
from scripts.reasoning_engine import obligations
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
                    system=json.loads(payload)["system"]
                    if stage in ("draft","review","revision"):
                        self.assertIn("## Abstract",system)
                        self.assertIn("## Introduction",system)
                        self.assertIn("## Method",system)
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
