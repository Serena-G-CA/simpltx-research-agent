import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BenchmarkLearningTests(unittest.TestCase):
    def test_development_cards_are_explicitly_unexecuted(self):
        path = ROOT / "evals/benchmark-innovation/mechanism-notes.json"
        entries = json.loads(path.read_text(encoding="utf-8"))["entries"]
        expected = {"swe-bench", "helm", "agentbench", "big-bench", "gift-eval",
                    "gpqa", "mmlu-pro", "livebench", "fire-bench", "tau2-bench",
                    "scienceagentbench", "tau-bench", "helmet", "nolima", "wilds", "checklist"}
        self.assertEqual(len(entries), len(expected))
        self.assertEqual({e["id"] for e in entries}, expected)
        for e in entries:
            with self.subTest(paper=e["id"]):
                self.assertEqual(e["split"], "development")
                self.assertEqual(e["status"], "source_reviewed")
                self.assertEqual(e["fresh_test_status"], "NOT_RUN")
                self.assertTrue(e["source"].startswith("https://"))
                for key in ("locator", "problem", "mechanism", "limitation", "policy",
                            "fresh_test", "falsifier"):
                    self.assertTrue(e[key].strip())
