import tempfile
import unittest
from pathlib import Path
from scripts.experiments.algorithm_loop import run
from scripts.writing.arbitration import arbitrate

class AlgorithmLoop(unittest.TestCase):
    def test_repair_and_confirm(self):
        responses=iter(["def broken(", "x=2", "x=1"])
        calls=[]
        def evaluate(path,split):
            calls.append(split)
            return {"split":split,"score":int(path.read_text()[-1])}
        with tempfile.TemporaryDirectory() as d:
            s=run("test",Path(d)/"run",lambda req:next(responses),evaluate,3)
            self.assertEqual(s["selected"],2)
            self.assertEqual(calls,["validation","validation","confirmation"])
            self.assertEqual(s["attempts"][0]["status"],"FAILED")
    def test_arbitration_fails_closed(self):
        import json
        def call(label,system,user):
            if label=="judge":
                return json.dumps([{"id":f"R{i}-0","verdict":"disputed","evidence_id":"data","quote":"invented quote","rationale":"test"} for i in range(2)])
            return json.dumps([{"claim":"claim","objection":"objection","fatal":True,"evidence_ids":["data"]}])
        with tempfile.TemporaryDirectory() as d:
            s=arbitrate("draft",{"data":"actual evidence"},["a","b"],"judge",call,Path(d)/"run")
            self.assertTrue(all(x["verdict"]=="unresolved" for x in s["decisions"]))
