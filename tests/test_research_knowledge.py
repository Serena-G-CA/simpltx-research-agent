import unittest
from scripts.research.research_knowledge import load_cards, search
from scripts.research.research_knowledge import retrieve_orientation as retrieve

class MethodCatalogTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(len(load_cards()), 24)
    def test_specific_queries(self):
        for query, expected in [
            ("learn then test risk control","risk-control"),
            ("optional stopping confidence sequence","sequential"),
            ("block bootstrap overlapping windows","dependence"),
            ("graph neural network spatial utility","graph"),
            ("控制屏障 安全滤波 死锁","cbf"),
            ("agent evaluation long horizon","agent-evaluation"),
            ("off-policy importance sampling","off-policy"),
            ("causal inference cross fitting","causal"),
            ("rolling origin seasonal naive","forecast-protocol"),
            ("convex optimization KKT","optimization"),
            ("test set reuse benchmark contamination","adaptive-holdout"),
            ("random seed compute budget","reproducibility")]:
            with self.subTest(query=query):
                self.assertEqual(search(query)["results"][0]["id"],expected)
    def test_empty_and_filter(self):
        self.assertEqual(search("astronomy")["results"],[])
        self.assertEqual(search("cbf",domain="statistics")["results"],[])
        self.assertEqual(search("cbfx")["results"],[])
    def test_budget_and_stability(self):
        q="risk control optional stopping block bootstrap"
        self.assertEqual(search(q),search(q))
        self.assertLessEqual(search(q,budget=1000)["card_chars"],1000)
        self.assertEqual(search(q,budget=256)["results"],[])
        self.assertGreater(search(q,limit=1)["omitted"],0)
    def test_legacy(self):
        self.assertEqual(retrieve("conformal FDR")[0]["id"],"statistics")
