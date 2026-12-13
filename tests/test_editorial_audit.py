import tempfile
import unittest
from pathlib import Path
from scripts.writing.editorial_audit import audit, digest

class EditorialAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.before = self.root / "baseline.tex"
        self.after = self.root / "revised.tex"
        self.evidence = self.root / "results.csv"
        self.before.write_bytes(b"Accuracy was 80% on dataset A.\nExtra background claim.")
        self.after.write_bytes(b"On dataset A, accuracy was 80%.")
        self.evidence.write_bytes(b"dataset,accuracy\nA,0.80\n")
        e = {"path": "results.csv", "sha256": digest(self.evidence.read_bytes()), "quote": "A,0.80"}
        self.inventory = {"baseline_sha256": digest(self.before.read_bytes()), "claims": [
            {"id": "C1", "quote": "Accuracy was 80% on dataset A.", "required": True, "evidence": [e]},
            {"id": "C2", "quote": "Extra background claim.", "required": False, "evidence": [e]}]}
        self.mapping = {"revised_sha256": digest(self.after.read_bytes()), "claims": [
            {"id": "C1", "disposition": "retained", "quote": "On dataset A, accuracy was 80%.", "reason": "Move setting first"},
            {"id": "C2", "disposition": "removed", "quote": "", "reason": "Nonessential"}]}

    def run_audit(self):
        return audit(self.before, self.after, self.inventory, self.mapping, self.root)

    def test_valid_accounting_still_requires_semantic_review(self):
        result = self.run_audit()
        self.assertEqual(result["status"], "STRUCTURAL_PASS")
        self.assertEqual(result["changed_claims_for_semantic_review"], ["C1", "C2"])

    def test_missing_claim(self):
        self.mapping["claims"].pop()
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_required_removal(self):
        self.inventory["claims"][1]["required"] = True
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_stale_evidence(self):
        self.evidence.write_bytes(b"dataset,accuracy\nA,0.90\n")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_stale_revision(self):
        self.after.write_bytes(b"On dataset A, accuracy was 90%.")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_ambiguous_revision_passage(self):
        self.after.write_bytes(self.after.read_bytes() * 2)
        self.mapping["revised_sha256"] = digest(self.after.read_bytes())
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_invalid_evidence_path(self):
        self.inventory["claims"][0]["evidence"][0]["path"] = "../results.csv"
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_missing_reason(self):
        self.mapping["claims"][0]["reason"] = ""
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_duplicate_claim_id(self):
        self.mapping["claims"].append(self.mapping["claims"][0])
        with self.assertRaises(ValueError):
            self.run_audit()

    def test_removed_claim_still_present(self):
        self.after.write_bytes(self.after.read_bytes() + b"\nExtra background claim.")
        self.mapping["revised_sha256"] = digest(self.after.read_bytes())
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_literal_pass_is_not_entailment(self):
        self.after.write_bytes(b"On dataset A, accuracy was 99%.")
        self.mapping["revised_sha256"] = digest(self.after.read_bytes())
        self.mapping["claims"][0]["quote"] = "On dataset A, accuracy was 99%."
        result = self.run_audit()
        self.assertEqual(result["status"], "STRUCTURAL_PASS")
        self.assertIn("C1", result["changed_claims_for_semantic_review"])

    def add_new_claim(self):
        quote = "Latency was 10 ms."
        self.after.write_bytes(self.after.read_bytes() + b"\n" + quote.encode())
        self.mapping["revised_sha256"] = digest(self.after.read_bytes())
        entry = {"id": "N1", "quote": quote, "reason": "Report measured latency",
                 "evidence": [{"path": "latency.csv", "quote": "A,10",
                               "sha256": digest(b"A,10\n")}]}
        (self.root / "latency.csv").write_bytes(b"A,10\n")
        self.mapping["new_claims"] = [entry]
        return entry

    def test_new_claim_is_reported_for_review(self):
        self.add_new_claim()
        result = self.run_audit()
        self.assertEqual(result["status"], "STRUCTURAL_PASS")
        self.assertTrue(result["new_claim_inventory_declared"])
        self.assertEqual(result["new_claims_for_semantic_review"], ["N1"])

    def test_legacy_mapping_does_not_assert_no_new_claims(self):
        self.assertFalse(self.run_audit()["new_claim_inventory_declared"])
        self.mapping["new_claims"] = []
        self.assertTrue(self.run_audit()["new_claim_inventory_declared"])

    def test_new_claim_missing_evidence(self):
        self.add_new_claim().pop("evidence")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_new_claim_stale_evidence(self):
        self.add_new_claim()
        (self.root / "latency.csv").write_bytes(b"A,20\n")
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_new_claim_conflicting_id(self):
        self.add_new_claim()["id"] = "C1"
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_new_claim_duplicate_passage(self):
        self.add_new_claim()["quote"] = self.mapping["claims"][0]["quote"]
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_new_claim_nested_passage(self):
        self.add_new_claim()["quote"] = "accuracy was 80%"
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_new_claim_requires_reason(self):
        self.add_new_claim()["reason"] = " "
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_overlapping_occurrences_are_ambiguous(self):
        from scripts.writing.editorial_audit import unique
        self.assertFalse(unique("aaa", "aa"))

    def test_new_claim_already_in_baseline(self):
        entry = self.add_new_claim()
        self.before.write_bytes(self.before.read_bytes() + b"\n" + entry["quote"].encode())
        self.inventory["baseline_sha256"] = digest(self.before.read_bytes())
        self.assertEqual(self.run_audit()["status"], "BLOCKED")

    def test_new_claim_partially_overlaps_mapped_passage(self):
        entry = self.add_new_claim()
        entry["quote"] = "80%.\nLatency"
        self.assertEqual(self.run_audit()["status"], "BLOCKED")
