import unittest
from scripts.evaluation.benchmark_diagnostics import (
    demo, group_summary, invariance, proxy_reversals, reliability,
)


class BenchmarkDiagnosticTests(unittest.TestCase):
    def test_equal_accuracy_distinct_reliability(self):
        out = demo()["reliability"]
        self.assertEqual(out["concentrated"]["mean_success"], out["mixed"]["mean_success"])
        self.assertEqual(out["concentrated"]["pass_all_k"], .5)
        self.assertAlmostEqual(out["mixed"]["pass_all_k"], 1/6)

    def test_group_masking(self):
        result = demo()["group_masking"]
        self.assertEqual(result["aggregate"], .9)
        self.assertEqual(result["worst_group"], 0)
        self.assertEqual(result["groups"]["minority"]["n"], 10)

    def test_invariance(self):
        self.assertEqual(invariance([1,1,1,1], [1,0,1,0]),
                         {"pairs": 4, "changed": 2, "degraded": 2, "both_correct": 2})

    def test_proxy_reversal_and_ties(self):
        self.assertEqual(demo()["proxy"]["reversed"], 1)
        self.assertEqual(proxy_reversals({"a":1,"b":1},{"a":1,"b":0})["tied"], 1)

    def test_reject_invalid_inputs(self):
        for action in (lambda: reliability([[1],[1,0]], 1),
                       lambda: reliability([[1]], 2),
                       lambda: reliability([[True]], 1),
                       lambda: group_summary({"a":[]}),
                       lambda: invariance([1], [1,0]),
                       lambda: proxy_reversals({"a":1,"b":2},{"a":1,"c":2})):
            with self.assertRaises(ValueError):
                action()
