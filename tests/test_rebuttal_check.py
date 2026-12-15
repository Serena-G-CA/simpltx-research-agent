import unittest

from scripts.writing.rebuttal_check import validate


def ledger():
    return {"concern_ids": ["R1.1"], "responses": [{
        "id": "R1.1", "concern": "External validity",
        "answer": "Simulation only.", "limitation": "No hardware evaluation",
        "position": "narrow", "evidence_status": "existing",
        "evidence_locator": "Table 2", "claims_completed_evidence": True,
        "edit_status": "planned", "edit_locator": "Discussion"
    }]}


class RebuttalCheckTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(ledger()), [])

    def test_missing_concern(self):
        data = ledger()
        data["concern_ids"].append("R2.1")
        self.assertIn("R2.1: missing response", validate(data))

    def test_unrun_evidence(self):
        data = ledger()
        data["responses"][0]["evidence_status"] = "planned"
        self.assertIn("R1.1: completed evidence requires verified status", validate(data))

    def test_missing_locator(self):
        data = ledger()
        del data["responses"][0]["evidence_locator"]
        self.assertIn("R1.1: missing evidence locator", validate(data))

    def test_duplicate(self):
        data = ledger()
        data["responses"].append(data["responses"][0])
        self.assertIn("R1.1: duplicate response", validate(data))

    def test_malformed(self):
        self.assertTrue(validate(None))
        self.assertTrue(validate({"concern_ids": ["R1"], "responses": [None]}))
