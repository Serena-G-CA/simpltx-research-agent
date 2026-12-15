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
        self.assertGreaterEqual(s["development_registered"],35)
        self.assertGreaterEqual(s["retrospective_analyses"],3)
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
        for status in ("exploratory_comparison","retrospective_analysis"):
            row["status"]=status
            with self.assertRaisesRegex(ValueError,"exposed"):
                validate(self.catalog,[row])

    def test_retrospective_notes_have_matching_records(self):
        notes=json.loads(CATALOG.with_name("mechanism-notes.json").read_text())
        rows={r["id"]:r for r in self.catalog["development"]}
        self.assertEqual(len({r["case_id"] for r in notes}),len(notes))
        for n in notes:
            r=rows[n["case_id"]]
            self.assertEqual(r["status"],"retrospective_analysis")
            self.assertEqual(n["source_url"],r["url"])
            for field in ("illustrative_alternative","published_mechanism","difference","lesson","fresh_test","scope"):
                self.assertTrue(n[field].strip())
