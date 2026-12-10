import csv
import json
import tempfile
import unittest
from pathlib import Path
from scripts.core.audit import locate, audit_claims, audit_run, audit_skill, sha256

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def manifest(self, **changes):
        output = self.root / "result.txt"
        output.write_text("observed")
        data = dict(run_id="r1", status="PASS", command=["python", "run.py"],
                    exit_code=0, environment={"python": "3.11"}, seeds=[1],
                    inputs=[], outputs=[{"path": "result.txt", "sha256": sha256(output)}])
        data.update(changes)
        path = self.root / "manifest.json"
        path.write_text(json.dumps(data))
        return path

    def test_valid_run(self):
        self.assertEqual(audit_run(self.manifest()), [])

    def test_not_run(self):
        self.assertTrue(audit_run(self.manifest(status="NOT_RUN", exit_code=None)))

    def test_false_success(self):
        self.assertTrue(audit_run(self.manifest(exit_code=1)))

    def test_hash_mismatch(self):
        path = self.manifest()
        (self.root / "result.txt").write_text("tampered")
        self.assertTrue(any("hash mismatch" in e for e in audit_run(path)))

    def test_traversal(self):
        self.assertTrue(any("escapes" in e for e in audit_run(self.manifest(outputs=[{"path": "../secret", "sha256": "0"}]))))

    def test_unsupported_claim(self):
        p = self.root / "claims.csv"
        p.write_text("claim_id,claim,status,source,locator,limitations\nC1,Improved,observed,,,\n")
        self.assertTrue(audit_claims(p))

    def test_valid_claim(self):
        p = self.root / "claims.csv"
        p.write_text("claim_id,claim,status,source,locator,limitations\nC1,Improved,observed,table.csv,row 2,small sample\n")
        self.assertEqual(audit_claims(p), [])

    def test_duplicate_artifact(self):
        path = self.manifest()
        data = json.loads(path.read_text())
        data["outputs"].append(data["outputs"][0])
        path.write_text(json.dumps(data))
        self.assertTrue(any("duplicate artifact" in e for e in audit_run(path)))

    def test_sentence_punctuation(self):
        self.assertEqual(audit_skill(Path(__file__).resolve().parents[1]), [])

    def test_repository_structure(self):
        self.assertEqual(audit_skill(Path(__file__).resolve().parents[1]), [])


    def test_locate_and_hash_mismatch(self):
        path = self.root / "source.txt"
        path.write_text("first\nsecond line\nsecond line", encoding="utf-8")
        result = locate(path, "second line", sha256(path))
        self.assertEqual(result["status"], "exact_match")
        self.assertEqual([m["start_line"] for m in result["matches"]], [2, 3])
        self.assertEqual(locate(path, "second line", "0"*64)["status"], "hash_mismatch")

    def test_locate_bounded_source(self):
        path = self.root / "oversize.txt"
        with path.open("wb") as stream:
            stream.truncate(20_000_001)
        with self.assertRaisesRegex(ValueError, "size limit"):
            locate(path, "x")

if __name__ == "__main__":
    unittest.main()
