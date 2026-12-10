import unittest
from scripts.mathematics.proof_search import solve

def t(c,*p): return {"coefficient":c,"powers":list(p)}

class ProofSearch(unittest.TestCase):
    def test_even(self):
        self.assertEqual(solve({"variables":["x"],"goal":[t(1,4),t(2,0)]})["status"],"PROVED")
    def test_counterexample(self):
        self.assertEqual(solve({"variables":["x"],"goal":[t(1,2),t(-1,0)]})["status"],"COUNTEREXAMPLE")
    def test_sos(self):
        p={"variables":["x","y"],"goal":[t(1,2,0),t(-2,1,1),t(1,0,2)],"certificate":[{"square":[t(1,1,0),t(-1,0,1)]}]}
        self.assertEqual(solve(p)["status"],"PROVED")
    def test_assumption(self):
        self.assertEqual(solve({"variables":["x"],"goal":[t(2,1)],"assumptions":[[t(1,1)]]})["status"],"PROVED")
    def test_unresolved(self):
        self.assertEqual(solve({"variables":["x"],"goal":[t(1,4),t(-2,2),t(1,0)]})["status"],"UNRESOLVED")
    def test_negative_weight(self):
        with self.assertRaises(ValueError):
            solve({"variables":["x"],"goal":[t(1,2)],"certificate":[{"square":[t(1,1)],"weight":-1}]})

    def test_automatic_quadratic_certificate(self):
        problem={"variables":["x","y"],"goal":[t(1,2,0),t(-2,1,1),t(1,0,2),t(1,0,0)]}
        result=solve(problem)
        self.assertEqual(result["method"],"automatic quadratic SOS")
        self.assertEqual(solve(dict(problem,certificate=result["certificate"]))["method"],"exact SOS certificate")
