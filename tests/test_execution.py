import json
import tempfile
import unittest
from pathlib import Path
from scripts.core.checkpoint_workflow import run
from scripts.publication.paper_build import gate
from scripts.experiments.supplements import supplemental_requests
from scripts.experiments.sandbox_candidate import check_source
from types import SimpleNamespace
from scripts.evaluation.paper_eval_runner import run as run_evaluation
from scripts.core.budget import account
from scripts.publication.publication_bridge import assemble
from scripts.experiments.sandbox_candidate import diagnose_failure

class CheckpointExecutionTests(unittest.TestCase):
    def test_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"run";calls=[]
            def a(work,previous):
                calls.append("a");(work/"data").write_text("evidence");return {"ok":True}
            def b(work,previous):
                calls.append("b");return {"ok":calls.count("b")>1}
            self.assertEqual(run(root,"fixed",{"a":a,"b":b})["status"],"BLOCKED")
            self.assertEqual(run(root,"fixed",{"a":a,"b":b},True)["status"],"COMPLETE")
            self.assertEqual(calls,["a","b","b"])
            (root/"a-attempt-001/data").write_text("changed")
            with self.assertRaises(ValueError):run(root,"fixed",{"a":a,"b":b},True)
    def test_gate(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(gate(d,{"status":"UNRESOLVED"},{"status":"SOURCE_READY"})["status"],"BLOCKED")
        self.assertEqual(supplemental_requests([{"experiment_requests":["allowed","unknown","allowed"]}],{"allowed":{} }),["allowed"])
    def test_source(self):
        self.assertEqual(len(check_source("print(1)")),64)
        with self.assertRaises(SyntaxError):check_source("if")

class ProviderExecutionTests(unittest.TestCase):
    def test_blinded_runner(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); package=root/"papers"/"p"; package.mkdir(parents=True)
            (package/"task.md").write_text("review")
            (package/"facts.md").write_text("frozen")
            cfg={"papers":["p"],"mode":"writing","timeout":5,"commands":{
                "base":["same"],"skill":["same"],"alternative":["alternative"]}}
            payloads=[]
            def fake(argv,**kwargs):
                payloads.append(json.loads(kwargs["input"]))
                return SimpleNamespace(returncode=int(argv[0]=="alternative"),stdout="review")
            with self.assertRaises(ValueError):
                run_evaluation(cfg,root/"papers",root/"out",runner=fake)
            rows=run_evaluation(cfg,root/"papers",root/"out",True,fake)
            self.assertEqual(sum(row["status"]=="AWAITING_GRADING" for row in rows),2)
            self.assertEqual(len({p["user"] for p in payloads}),1)
            self.assertEqual(sum("## Abstract" in p["system"] for p in payloads),1)
            self.assertTrue((root/"out/private-schedule.json").is_file())
            self.assertEqual(len(list((root/"out/blind").glob("*.txt"))),2)
            with self.assertRaises(ValueError):
                run_evaluation(dict(cfg,commands=dict(cfg["commands"],skill=["other"])),root/"papers",root/"mismatch",True,fake)
            (package/"reference.md").write_text("leak")
            with self.assertRaises(ValueError):
                run_evaluation(cfg,root/"papers",root/"leak",True,fake)

    def test_provider_cannot_mutate_frozen_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); package=root/"papers"/"p"; package.mkdir(parents=True)
            (package/"task.md").write_text("review")
            cfg={"papers":["p"],"commands":dict.fromkeys(("base","skill","alternative"),["same"])}
            def fake(argv,**kwargs):
                (package/"task.md").write_text("changed")
                return SimpleNamespace(returncode=0,stdout="draft")
            rows=run_evaluation(cfg,root/"papers",root/"out",True,fake)
            self.assertTrue(all(row["status"]=="FAILED" for row in rows))
            self.assertFalse(list((root/"out/blind").glob("*.txt")))

    def test_reported_usage(self):
        self.assertEqual(account({"prompt_tokens":1000,"completion_tokens":500},2,4)["cost_usd"],"0.004")
        self.assertIsNone(account({},2,4)["cost_usd"])
        with self.assertRaises(ValueError):
            account({"prompt_tokens":1,"completion_tokens":1},-1,2)
    def test_template(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); t=root/"template";t.mkdir()
            (t/"main.tex").write_text("% SIMPLTX_BODY")
            body=root/"body.tex";body.write_text("Research")
            self.assertEqual(assemble(t,body,root/"out","ICML")["status"],"SOURCE_READY")
            self.assertIn("simpltx-body.tex",(root/"out/main.tex").read_text())
            self.assertEqual((root/"out/simpltx-body.tex").read_text(),"Research")
    def test_diagnostic(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"stderr.log").write_text("x"*5000)
            result=diagnose_failure(SyntaxError("bad"),p)
            self.assertEqual(result["kind"],"SYNTAX")
            self.assertEqual(len(result["stderr_tail"]),4096)
