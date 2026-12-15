import tempfile
import json
import unittest
from pathlib import Path
from scripts.experiments.adaptive_study import run, portfolio, command_adapters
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

    def test_tree_cost_and_reused_ablation(self):
        calls=[];requests=[]
        cfg={"question":"risk control","candidates":[0,1,2,3],"trials":4,"direction":"min","model_calls":3,
             "validation_cost_budget":5,"ablation_cost_budget":0,
             "branches":[{"candidate":0,"parent":None,"cost":1,"components":[]},
                         {"candidate":1,"parent":0,"cost":1,"components":["A"]},
                         {"candidate":2,"parent":0,"cost":3,"components":["B"]},
                         {"candidate":3,"parent":1,"cost":3,"components":["A","B"]}]}
        def evaluate(split,b,c):
            calls.append((split,c))
            return [{"unit":split+"-"+str(i),"baseline":10,"candidate":{0:10,1:9,2:8,3:5}[c]} for i in range(3)]
        def propose(req):
            requests.append(req)
            self.assertEqual(req["available"],[1,2] if len(requests)==1 else [3,2])
            x=1 if len(requests)==1 else 3
            return json.dumps([{"candidate":x,"hypothesis":"h","falsifier":"f"}])
        with tempfile.TemporaryDirectory() as d:
            s=portfolio(cfg,Path(d)/"run",evaluate,propose)
            self.assertEqual(s["selected"],3)
            self.assertEqual(s["validation_cost"],5)
            self.assertEqual(s["stop_reason"],"validation_cost_budget")
            self.assertEqual(s["ablations"][0]["diagnosis"],"ablation_cost_budget")
            self.assertEqual(s["ablations"][1]["analysis"]["median_gain"],"4")
            self.assertEqual(calls,[("validation",0),("validation",1),("validation",3),("confirmation",3)])

    def test_tree_rejects_cycle_and_aggregate_cost(self):
        from scripts.experiments.adaptive_study import tree_settings
        cfg={"question":"q","candidates":[0,1,2],"trials":3,"direction":"min","model_calls":1,
             "validation_cost_budget":3,"branches":[{"candidate":0,"parent":None,"cost":1,"components":[]},
               {"candidate":1,"parent":2,"cost":2,"components":["a"]},{"candidate":2,"parent":1,"cost":2,"components":["b"]}]}
        with self.assertRaisesRegex(ValueError,"cyclic"):tree_settings(cfg,cfg["candidates"])
        cfg["branches"][1]["parent"]=cfg["branches"][2]["parent"]=0
        with tempfile.TemporaryDirectory() as d:
            s=portfolio(cfg,Path(d)/"run",lambda split,b,c:[{"unit":"u","baseline":1,"candidate":1}],
                        lambda req:json.dumps([{"candidate":x,"hypothesis":"h","falsifier":"f"} for x in (1,2)]))
            self.assertEqual(s["proposals"][0]["diagnosis"],"batch_cost_exceeds_budget")
            self.assertEqual(s["evaluator_calls"],1)

    def test_flat_mode_rejects_unmatched_baseline(self):
        calls=[]
        def evaluate(split,b,c):
            calls.append(split)
            return [{"unit":"u","baseline":10 if b==c else 9,"candidate":10 if b==c else 1}]
        with tempfile.TemporaryDirectory() as d:
            state=run({"candidates":[0,1],"trials":2,"direction":"min"},Path(d)/"run",evaluate)
            self.assertEqual(state["status"],"NO_VALIDATION_GAIN")
            self.assertEqual(calls,["validation","validation"])

    def test_shared_adapter_rejects_evaluator_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            ev=Path(d)/"eval.py";ev.write_text("original")
            def invoke(argv,payload,timeout,kind,stage):
                ev.write_text("changed")
                return 0,"[]"
            evaluate,_=command_adapters({"argv":["python",str(ev)],"evaluator_file":str(ev)},invoke)
            with self.assertRaisesRegex(ValueError,"evaluator changed"):evaluate("validation",0,1)
