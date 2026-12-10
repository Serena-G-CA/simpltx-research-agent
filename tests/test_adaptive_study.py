import tempfile
import json
import unittest
from pathlib import Path
from scripts.experiments.adaptive_study import run, portfolio
from scripts.mathematics.proof_search import solve

class AdaptiveTest(unittest.TestCase):
    def test_confirmation_once(self):
        calls=[]
        def evaluate(split,b,c):
            calls.append(split)
            return [{"unit":split+"-1","baseline":b*b,"candidate":(c-1)**2 if b!=c else b*b}]
        with tempfile.TemporaryDirectory() as d:
            s=run({"candidates":[2,1,3],"trials":3,"direction":"min"},Path(d)/"run",evaluate)
            self.assertEqual(s["selected"],1)
            self.assertEqual(calls,["validation"]*3+["confirmation"])
            self.assertEqual(s["status"],"CONFIRMATION_OBSERVED")
    def test_auto_quadratic(self):
        p={"variables":["x","y"],"goal":[{"powers":[2,0],"coefficient":1},{"powers":[1,1],"coefficient":-2},{"powers":[0,2],"coefficient":1}]}
        s=solve(p)
        self.assertEqual(s["method"],"automatic quadratic SOS")
        self.assertEqual(solve(dict(p,certificate=s["certificate"]))["status"],"PROVED")

    def test_portfolio_reflects_and_stops(self):
        calls=[]; requests=[]
        def evaluate(split,b,c):
            calls.append((split,c))
            if c==1: raise RuntimeError("fixture failure")
            return [{"unit":split+"-"+str(i),"baseline":10,"candidate":{0:10,2:10,3:7,4:9}[c]} for i in range(3)]
        def propose(req):
            requests.append(req)
            if len(requests)==1: choices=[1,2]
            else:
                self.assertEqual(req["feedback"][1]["diagnosis"],"RuntimeError")
                self.assertEqual(req["feedback"][2]["median_gain"],"0")
                self.assertNotIn(1,req["available"])
                choices=[3]
            return json.dumps([{"candidate":x,"hypothesis":"mechanism "+str(x),"falsifier":"no gain"} for x in choices])
        cfg={"question":"Which candidate changes loss?","candidates":[0,1,2,3,4],"trials":5,"direction":"min",
             "model_calls":4,"batch_size":2,"target_gain":2,"patience":4}
        with tempfile.TemporaryDirectory() as d:
            s=portfolio(cfg,Path(d)/"run",evaluate,propose)
            self.assertEqual(s["status"],"CONFIRMATION_OBSERVED")
            self.assertEqual(s["stop_reason"],"target_gain_reached")
            self.assertEqual(s["selected"],3)
            self.assertEqual(s["model_calls"],2)
            self.assertEqual(s["evaluator_calls"],5)
            self.assertEqual(calls,[("validation",0),("validation",1),("validation",2),("validation",3),("confirmation",3)])
            self.assertEqual(s["validation_gain_per_model_call"],"3/2")
    def test_portfolio_rejects_unmatched_and_duplicate(self):
        calls=[]
        def evaluate(split,b,c):
            calls.append((split,c))
            return [{"unit":"u","baseline":10 if c==0 else 9,"candidate":10 if c==0 else 1}]
        def proposal(req):
            x=99 if len(req["previous_batch_failures"])==0 else 1
            return json.dumps([{"candidate":x,"hypothesis":"h","falsifier":"f"}])
        cfg={"question":"q","candidates":[0,1,2],"trials":3,"direction":"min","model_calls":2}
        with tempfile.TemporaryDirectory() as d:
            s=portfolio(cfg,Path(d)/"run",evaluate,proposal)
            self.assertEqual(s["proposals"][0]["diagnosis"],"duplicate_or_unapproved_candidate")
            self.assertEqual(s["trials"][1]["diagnosis"],"validation_units_or_baseline_mismatch")
            self.assertEqual(s["status"],"NO_VALIDATION_GAIN")
            self.assertEqual(calls,[("validation",0),("validation",1)])
    def test_portfolio_rejects_confirmation_overlap(self):
        cfg={"question":"q","candidates":[0,1],"trials":2,"direction":"min","model_calls":1}
        with tempfile.TemporaryDirectory() as d:
            s=portfolio(cfg,Path(d)/"run",lambda split,b,c:[{"unit":"same","baseline":2,"candidate":2-c}],
                        lambda req:json.dumps([{"candidate":1,"hypothesis":"h","falsifier":"f"}]))
            self.assertEqual(s["status"],"CONFIRMATION_FAILED")
            self.assertIsNone(s["confirmation"])
