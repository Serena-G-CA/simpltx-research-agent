import copy
import unittest
from scripts.mathematics.confirmation import freeze, confirm


class ConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.design = {"candidate_sha256": "a"*64, "dataset_sha256": "b"*64, "alpha": 0.05,
                       "comparisons": {"primary": {"units": list("abcdef"), "direction": "max", "margin": 0}}}
        self.frozen = freeze(self.design)
        self.sha = self.frozen["design_sha256"]
        self.observed = {"candidate_sha256": "a"*64, "dataset_sha256": "b"*64,
                         "comparisons": {"primary": [{"unit": u, "baseline": 0, "candidate": 1} for u in "abcdef"]}}

    def test_exact_result(self):
        result = confirm(self.frozen, self.observed, self.sha)["results"]["primary"]
        self.assertEqual(result["p_holm"], "1/64")
        self.assertTrue(result["reject_null"])

    def test_missing_duplicate_extra_units(self):
        for rows in (self.observed["comparisons"]["primary"][:-1],
                     self.observed["comparisons"]["primary"] + [self.observed["comparisons"]["primary"][0]]):
            observed = copy.deepcopy(self.observed)
            observed["comparisons"]["primary"] = rows
            with self.assertRaises(ValueError):
                confirm(self.frozen, observed, self.sha)

    def test_design_tampering(self):
        changed = copy.deepcopy(self.design)
        changed["alpha"] = 0.9
        with self.assertRaises(ValueError):
            confirm(freeze(changed), self.observed, self.sha)

    def test_artifact_mismatch(self):
        self.observed["dataset_sha256"] = "c"*64
        with self.assertRaises(ValueError):
            confirm(self.frozen, self.observed, self.sha)

    def test_family_mismatch(self):
        self.observed["comparisons"]["extra"] = []
        with self.assertRaises(ValueError):
            confirm(self.frozen, self.observed, self.sha)

    def test_duplicate_design_units(self):
        self.design["comparisons"]["primary"]["units"] = ["a", "a"]
        with self.assertRaises(ValueError):
            freeze(self.design)
