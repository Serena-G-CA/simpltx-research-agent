import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from scripts.evaluation_engine import run
from scripts.usage_accounting import account
from scripts.publication_bridge import assemble
from scripts.sandbox_candidate import diagnose_failure

class ExecutionTests(unittest.TestCase):
    def test_blinded_runner(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); package=root/"papers"/"p"; package.mkdir(parents=True)
            (package/"main.tex").write_text("frozen")
            cfg={"papers":["p"],"task":"review","timeout":5,"conditions":{
                "base":{"model":"gpt","argv":["base"]},
                "skill":{"model":"gpt","argv":["skill"]},
                "alternative":{"model":"claude","argv":["alternative"]}}}
            payloads=[]
            def fake(argv,**kwargs):
                payloads.append(kwargs["input"])
                return SimpleNamespace(returncode=int(argv[0]=="alternative"),stdout="review")
            with self.assertRaises(ValueError):
                run(cfg,root/"papers",root/"out",runner=fake)
            result=run(cfg,root/"papers",root/"out",True,fake)
            self.assertEqual(result["observed"],2)
            self.assertEqual(len(set(payloads)),1)
            self.assertTrue((root/"out/private/schedule.json").is_file())
            self.assertEqual(len(list((root/"out/blind").glob("*/response.md"))),2)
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
