import copy
import json
import unittest
from scripts.evaluation.idea_benchmark import CATALOG, validate


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.catalog=json.loads(CATALOG.read_text())

    def test_registered_and_comparison_counts(self):
        s=validate(self.catalog)
        self.assertEqual(s["target_total"],100)
        self.assertGreaterEqual(s["development_registered"],25)
        self.assertGreaterEqual(s["exploratory_comparisons"],3)
        self.assertIsNone(s["holdout_registered"])

    def test_duplicate(self):
        self.catalog["development"].append(copy.deepcopy(self.catalog["development"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate"):
            validate(self.catalog)

    def test_family_leakage_and_private_report(self):
        row=dict(self.catalog["development"][0],id="private",title="Fixture held-out title",
                 url="https://example.org/private",split="holdout",status="metadata_verified")
        with self.assertRaisesRegex(ValueError,"family crosses"):
            validate(self.catalog,[row])
        row["family"]="fixture-unrelated-family"
        s=validate(self.catalog,[row])
        self.assertEqual(s["holdout_registered"],1)
        self.assertNotIn(row["title"],json.dumps(s))
        row["status"]="exploratory_comparison"
        with self.assertRaisesRegex(ValueError,"exposed"):
            validate(self.catalog,[row])
