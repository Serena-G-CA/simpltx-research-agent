import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.core.budget import RunBudget, BudgetExceeded, account

class BudgetTests(unittest.TestCase):
    def test_reservations_survive_resume(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.json"
            limits={"model":2,"experiment":1,"candidate":1}
            b=RunBudget(p,limits,"identity")
            b.reserve("model","draft")
            b.reserve("experiment","validation")
            b=RunBudget(p,limits,"identity",resume=True)
            self.assertEqual(b.summary()["model"]["remaining"],1)
            with self.assertRaises(BudgetExceeded):
                b.reserve("experiment","retry")
            b.reserve("model","review")
            with self.assertRaises(BudgetExceeded):
                b.reserve("model","retry")
            self.assertEqual(RunBudget(p,limits,"identity",True).used("model"),2)
            with self.assertRaises(ValueError):
                RunBudget(p,limits,"other",True)
    def test_malformed_ledger_shapes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.json"
            limits = dict(model=1, experiment=1, candidate=1)
            base = dict(identity="x", limits=limits)
            for state in ([], base, dict(base, events=[dict(kind=[], sequence=1, stage="draft")])):
                with self.subTest(state=state):
                    path.write_text(json.dumps(state))
                    with self.assertRaisesRegex(ValueError, "invalid budget ledger"):
                        RunBudget(path, limits, "x", resume=True)

    def test_invalid_limits(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                RunBudget(Path(d)/"ledger.json",{"model":True},"x")

    def test_failed_persistence_does_not_mutate_memory(self):
        with tempfile.TemporaryDirectory() as d:
            b = RunBudget(Path(d)/"ledger.json", dict(model=1, experiment=1, candidate=1), "x")
            with patch("scripts.core.budget.write_state", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    b.reserve("model", "draft")
            self.assertEqual(b.used("model"), 0)
            b.reserve("model", "draft")
            self.assertEqual(b.used("model"), 1)

    def test_corrupt_resume_events(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"ledger.json"
            limits = dict(model=1, experiment=1, candidate=1)
            b = RunBudget(p, limits, "x")
            b.reserve("model", "draft")
            original = json.loads(p.read_text())
            for change in ({"sequence": True}, {"stage": " "}, {"stage": None}):
                with self.subTest(change=change):
                    row = {**original["events"][0], **change}
                    p.write_text(json.dumps({**original, "events": [row]}))
                    with self.assertRaises(ValueError):
                        RunBudget(p, limits, "x", True)

    def test_invalid_rate_and_whitespace_stage(self):
        with tempfile.TemporaryDirectory() as d:
            b = RunBudget(Path(d)/"ledger.json", dict(model=1, experiment=1, candidate=1), "x")
            with self.assertRaises(ValueError):
                b.reserve("model", " ")
        for rate in ("bad", "NaN", -1, True):
            with self.subTest(rate=rate), self.assertRaises(ValueError):
                account({"prompt_tokens": 1, "completion_tokens": 2}, rate, 1)
