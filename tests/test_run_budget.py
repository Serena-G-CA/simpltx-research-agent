import tempfile
import unittest
from pathlib import Path
from scripts.core.run_budget import RunBudget, BudgetExceeded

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
    def test_invalid_limits(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                RunBudget(Path(d)/"ledger.json",{"model":True},"x")
