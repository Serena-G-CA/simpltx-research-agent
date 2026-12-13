import copy
import json
import unittest
from pathlib import Path

from scripts.evaluation.benchmark_design import fingerprint, pilot, validate

ROOT = Path(__file__).resolve().parents[1]


class BenchmarkDesignTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((ROOT / "templates/benchmark-spec.json").read_text())
        self.sha = fingerprint(self.spec)
        self.rows = [
            {"case": case, "model": model, "status": "ok", "artifact_sha256": "d" * 64,
             "values": {"correct": int(model == "strong" or case == "p2")}}
            for case in ("p1", "p2") for model in ("simple", "strong", "shortcut")
        ]

    def test_fingerprint_order_independent(self):
        self.assertEqual(self.sha, fingerprint(dict(reversed(list(self.spec.items())))))

    def test_paired_slice_results(self):
        out = pilot(self.spec, self.rows, self.sha)
        overall = out["results"][0]
        self.assertEqual(out["stage"], "EXPLORATORY_PILOT")
        self.assertEqual(overall["models"]["strong"]["mean_success_only"], 1)
        self.assertEqual(overall["contrasts"][0]["mean_advantage_complete_pairs"], -0.5)
        self.assertEqual(out["results"][1]["slice"], "changed")

    def test_failure_retained(self):
        self.rows[0].update(status="failed", values={}, reason="timeout")
        result = pilot(self.spec, self.rows, self.sha)["results"][0]
        self.assertEqual(result["models"]["simple"]["failed"], 1)
        self.assertEqual(result["contrasts"][0]["complete_pairs"], 1)

    def test_missing_duplicate_and_bad_scores(self):
        for rows in (self.rows[:-1], self.rows + [self.rows[0]]):
            with self.assertRaises(ValueError):
                pilot(self.spec, rows, self.sha)
        for value in (float("nan"), 2, True):
            rows = copy.deepcopy(self.rows)
            rows[0]["values"]["correct"] = value
            with self.assertRaises(ValueError):
                pilot(self.spec, rows, self.sha)

    def test_leakage_controls_and_freeze(self):
        for key in ("family", "input_sha256"):
            spec = copy.deepcopy(self.spec)
            spec["cases"][1][key] = spec["cases"][0][key]
            with self.assertRaises(ValueError):
                validate(spec)
        self.spec["budget"] = "changed"
        with self.assertRaises(ValueError):
            pilot(self.spec, self.rows, self.sha)

    def test_lower_is_better(self):
        self.spec["metrics"][0]["direction"] = "lower"
        result = pilot(self.spec, self.rows, fingerprint(self.spec))["results"][0]
        self.assertEqual(result["contrasts"][0]["mean_advantage_complete_pairs"], 0.5)

    def test_no_shortcut_or_hidden_cases(self):
        spec = copy.deepcopy(self.spec)
        spec["models"].pop()
        with self.assertRaises(ValueError):
            validate(spec)
        self.spec["cases"][1]["split"] = "holdout"
        with self.assertRaises(ValueError):
            validate(self.spec)
