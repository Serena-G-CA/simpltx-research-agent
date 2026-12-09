import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.unified_research import run

class UnifiedTests(unittest.TestCase):
    def test_resume_and_gate(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); inp=root/"inputs"; inp.mkdir(); (inp/"data").write_text("frozen")
            cfg=root/"config.json"; cfg.write_text(json.dumps({"search":{"argv":["fixture"]},"model_command":["fixture"],"experiment_command":["fixture"],"review_models":{"a":["fixture"],"r1":["fixture"],"r2":["fixture"]},"model_id":"a","reviewers":["r1","r2"],"review_rounds":1,"timeout":5}))
            ledger={"status":"COMPLETE","metric":"loss","trials":[{"trial":0,"value":1.0,"status":"KEEP"}]}
            def search(c,i,o):
                o.mkdir(); (o/"ledger.json").write_text(json.dumps(ledger)); return ledger
            def draft(c,i,o,*args):
                o.mkdir(); (o/"draft.md").write_text("Draft"); return {"status":"DRAFT_READY","draft":"draft.md"}
            def command(spec,out,request,timeout):
                return 0,json.dumps({"fatal":False,"objections":[],"rationale":"fixture"}),""
            with patch("scripts.unified_research.search",side_effect=search) as s, patch("scripts.unified_research.draft_run",side_effect=draft), patch("scripts.unified_research.command",side_effect=command):
                out=root/"run"
                with self.assertRaises(ValueError): run(cfg,inp,out)
                result=run(cfg,inp,out,True)
                self.assertEqual(result["status"],"COMPLETE")
                self.assertEqual(result["artifact_gate"]["status"],"ARTIFACT_CHECK_PASS")
                run(cfg,inp,out,True,resume=True)
                self.assertEqual(s.call_count,1)
                (inp/"data").write_text("changed")
                with self.assertRaises(ValueError): run(cfg,inp,out,True,resume=True)
