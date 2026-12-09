import json
import tempfile
import unittest
from pathlib import Path
from scripts.checkpoint_workflow import run
from scripts.quality_gate import gate,supplemental_requests
from scripts.sandbox_candidate import check_source

class ExecutionTests(unittest.TestCase):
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
