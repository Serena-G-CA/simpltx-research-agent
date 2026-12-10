import json
import unittest
from collections import Counter

from scripts.publication.official_template import CCF_PATH, ccf_matches, discovery

class CCFRegistryTests(unittest.TestCase):
    def test_coverage(self):
        data = json.loads(CCF_PATH.read_text())
        self.assertEqual(data["edition"], 2026)
        self.assertEqual(len(data["groups"]), 10)
        counts = Counter()
        for area, ranks in data["groups"].items():
            self.assertEqual(set(ranks), set("ABC"))
            for rank, names in ranks.items():
                entries = names.split(",")
                self.assertEqual(len(entries), len(set(entries)))
                for name in entries:
                    counts[rank] += 1
                    self.assertEqual(ccf_matches(name, area)[0]["rank"], rank)
                    self.assertEqual(discovery(name, 2027, area=area)["status"], "DISCOVER")
        self.assertEqual(counts, {"A": 58, "B": 132, "C": 196})

    def test_aliases_and_current_rank(self):
        for name, canonical, rank in [("KDD", "SIGKDD", "A"), ("NIPS", "NeurIPS", "A"),
                                     ("IJCAI", "IJCAI", "B"), ("AISTATS", "AISTATS", "C"),
                                     ("USENIX ATC", "ACM SIGOPS ATC", "A")]:
            row = discovery(name, 2027)["ccf"]
            self.assertEqual((row["name"], row["rank"]), (canonical, rank))
        self.assertIn("2027", discovery("KDD", 2027)["query"])
        self.assertIsNone(discovery("KDD", 2027)["guide_hint"])

    def test_ambiguity_and_year(self):
        for name in ("FSE", "SEC"):
            self.assertEqual(discovery(name, 2027)["status"], "AMBIGUOUS")
        self.assertIn("Fast Software Encryption", discovery("FSE", 2027, area="security")["query"])
        with self.assertRaises(ValueError):
            discovery("WSDM")
        self.assertEqual(discovery("JMLR")["status"], "DISCOVER")
