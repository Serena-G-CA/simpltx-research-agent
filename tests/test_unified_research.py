import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.core.unified_research import run

class UnifiedTests(unittest.TestCase):
    def test_resume_and_gate(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); inp=root/"inputs"; inp.mkdir(); (inp/"data").write_text("frozen")
            cfg=root/"config.json"; cfg.write_text(json.dumps({"search":{"argv":["fixture"]},"model_command":["fixture"],"experiment_command":["fixture"],"review_models":{"a":["fixture"],"r1":["fixture"],"r2":["fixture"]},"model_id":"a","reviewers":["r1","r2"],"review_rounds":1,"timeout":5}))
            ledger={"status":"COMPLETE","metric":"loss","trials":[{"trial":0,"value":1.0,"status":"KEEP"}]}
            def search(c,i,o):
                o.mkdir(); (o/"ledger.json").write_text(json.dumps(ledger)); return ledger
            def draft(c,i,o,*args):
                o.mkdir(); (o/"draft.md").write_text("Draft")
                from scripts.core.audit import sha256
                raw=o/"results.csv"; raw.write_text("metric,value\nloss,1.0")
                digest=sha256(raw)
                manifest=o/"result.json"
                manifest.write_text(json.dumps({"outputs":[{"path":"results.csv","sha256":digest}]}))
                return {"status":"DRAFT_READY","draft":"draft.md","stages":{"experiment":{"status":"DONE","result":"result.json","artifacts":{"results.csv":digest,"result.json":sha256(manifest)}}}}
            def command(spec,out,request,timeout):
                payload=json.loads(request)
                evidence=json.loads(json.loads(payload["user"])["evidence"])
                self.assertIn("loss,1.0",evidence["observed_experiment"]["outputs"][0]["text"])
                return 0,json.dumps({"fatal":False,"objections":[],"rationale":"fixture"}),""
            with patch("scripts.core.unified_research.search",side_effect=search) as s, patch("scripts.core.unified_research.draft_run",side_effect=draft), patch("scripts.core.unified_research.command",side_effect=command):
                out=root/"run"
                with self.assertRaises(ValueError): run(cfg,inp,out)
                result=run(cfg,inp,out,True)
                self.assertEqual(result["status"],"COMPLETE")
                self.assertEqual(result["artifact_gate"]["status"],"ARTIFACT_CHECK_PASS")
                run(cfg,inp,out,True,resume=True)
                self.assertEqual(s.call_count,1)
                (inp/"data").write_text("changed")
                with self.assertRaises(ValueError): run(cfg,inp,out,True,resume=True)

    def test_candidate_permission(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); inp=root/"inputs"; inp.mkdir(); (inp/"data").write_text("fixed")
            cfg=root/"config.json"; cfg.write_text(json.dumps({"candidate":{"task":"test","metric_names":["loss"]}}))
            with self.assertRaisesRegex(ValueError,"allow-candidate"):
                run(cfg,inp,root/"run",True)
            self.assertFalse((root/"run").exists())

    def test_candidate_failure_and_resume(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); inp=root/"inputs"; inp.mkdir(); (inp/"data").write_text("fixed")
            cfg=root/"config.json"; cfg.write_text(json.dumps({"candidate":{"task":"test","image":"fixture","metric_names":["loss"]},"search":{"argv":["fixture"]},"model_command":["fixture"],"experiment_command":["fixture"],"review_models":{"a":["fixture"]},"model_id":"a"}))
            def search(c,i,o):
                o.mkdir(); (o/"ledger.json").write_text("{}"); return {"status":"COMPLETE"}
            with patch("scripts.core.unified_research.search",side_effect=search) as s, patch("scripts.core.unified_research.generate_and_test",return_value=[{"status":"FAILED"}]) as g:
                for resume in (False,True):
                    result=run(cfg,inp,root/"run",True,resume=resume,allow_candidate=True)
                    self.assertEqual(result["status"],"BLOCKED")
                    self.assertEqual(result["stages"]["candidate"]["status"],"FAILED")
                self.assertEqual(s.call_count,1)
                self.assertEqual(g.call_count,2)

    def test_portfolio_to_paper_and_resume(self):
        from scripts.core.audit import sha256
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);inp=root/"inputs";inp.mkdir();(inp/"data").write_text("fixed")
            ev=root/"eval.py";ev.write_text("fixture")
            cfg=root/"config.json";cfg.write_text(json.dumps({"search":{"mode":"portfolio","question":"q","argv":["python",str(ev)],"evaluator_file":str(ev),"candidates":[0,1],"trials":2,"direction":"min","model_calls":1},"model_command":["model"],"experiment_command":["fixture"],"review_models":{"a":["fixture"],"r1":["fixture"],"r2":["fixture"]},"model_id":"a","reviewers":["r1","r2"],"review_rounds":1,"timeout":5}))
            calls=[]
            def command(spec,work,request,timeout):
                p=json.loads(request)
                if "split" in p:
                    calls.append(p["split"])
                    return 0,json.dumps([{"unit":p["split"]+"-1","baseline":2,"candidate":2-p["candidate"]}]),""
                if spec==["model"]:
                    return 0,json.dumps([{"candidate":1,"hypothesis":"h","falsifier":"f"}]),""
                evidence=json.loads(json.loads(p["user"])["evidence"])
                self.assertEqual(evidence["validation"]["confirmation"]["median_gain"],"1")
                return 0,json.dumps({"fatal":False,"objections":[],"rationale":"fixture"}),""
            def draft(c,i,o,*args):
                ledger=json.loads((i/"simpltx-validation-ledger.json").read_text())
                self.assertEqual(ledger["selected"],1)
                self.assertEqual(ledger["confirmation"]["median_gain"],"1")
                o.mkdir();(o/"draft.md").write_text("Draft")
                raw=o/"results.csv";raw.write_text("metric,value\\nloss,1")
                manifest=o/"result.json";manifest.write_text(json.dumps({"outputs":[{"path":"results.csv","sha256":sha256(raw)}]}))
                return {"status":"DRAFT_READY","draft":"draft.md","stages":{"experiment":{"status":"DONE","result":"result.json","artifacts":{"results.csv":sha256(raw),"result.json":sha256(manifest)}}}}
            with patch("scripts.core.unified_research.command",side_effect=command),patch("scripts.core.unified_research.draft_run",side_effect=draft):
                out=root/"run";state=run(cfg,inp,out,True)
                self.assertEqual(state["status"],"COMPLETE")
                self.assertEqual(state["artifact_gate"]["status"],"ARTIFACT_CHECK_PASS")
                run(cfg,inp,out,True,resume=True)
                self.assertEqual(calls,["validation","validation","confirmation"])
