import tempfile
import unittest
from pathlib import Path
from scripts.experiments.adaptive_study import run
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
