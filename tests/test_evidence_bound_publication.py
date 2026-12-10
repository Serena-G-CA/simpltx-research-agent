import hashlib
import tempfile
import unittest
from pathlib import Path

from scripts.core.checkpoint_workflow import run
from scripts.publication.publication_assets import observed_table


class EvidenceTableTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.raw = b"method,loss,accuracy\nA,0.125,0.8\nB,0.25,0.9\nC,,0.9\n"
        (self.root / "results.csv").write_bytes(self.raw)
        self.spec = {
            "source": {"path": "results.csv", "sha256": hashlib.sha256(self.raw).hexdigest()},
            "metrics": [{"name": "loss", "direction": "min"},
                        {"name": "accuracy", "direction": "max"}]}

    def test_exact_lineage_and_ties(self):
        tex, data, provenance = observed_table(self.spec, self.root)
        self.assertIn(r"\textbf{0.125}", tex)
        self.assertEqual(tex.count(r"\textbf{0.900}"), 2)
        self.assertIn("--", tex)
        self.assertEqual(data, self.raw)
        self.assertEqual(provenance["sha256"], self.spec["source"]["sha256"])
        self.assertEqual(provenance["rows"], 3)

    def test_changed_bytes_and_inline_rows(self):
        with self.assertRaises(ValueError):
            observed_table(dict(self.spec, rows=[]), self.root)
        (self.root / "results.csv").write_bytes(self.raw + b"D,0.1,0.99\n")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            observed_table(self.spec, self.root)

    def test_path_escape_and_symlink(self):
        for path in ("../results.csv", str(self.root / "results.csv")):
            with self.subTest(path=path), self.assertRaises(ValueError):
                observed_table(dict(self.spec, source=dict(self.spec["source"], path=path)), self.root)
        (self.root / "link.csv").symlink_to(self.root / "results.csv")
        with self.assertRaisesRegex(ValueError, "symlink"):
            observed_table(dict(self.spec, source=dict(self.spec["source"], path="link.csv")), self.root)

    def test_malformed_and_duplicate_rows(self):
        for raw in (b"method,loss,accuracy\nA,0.2\n",
                    b"method,loss,accuracy\nA,0.2,0.8\nA,0.1,0.9\n",
                    b"method,accuracy,loss\nA,0.8,0.2\n",
                    b"method,loss,accuracy\nA,nan,0.8\n"):
            with self.subTest(raw=raw):
                (self.root / "results.csv").write_bytes(raw)
                spec = dict(self.spec, source=dict(self.spec["source"], sha256=hashlib.sha256(raw).hexdigest()))
                with self.assertRaises(ValueError):
                    observed_table(spec, self.root)


class StageIntegrityTests(unittest.TestCase):
    def test_mutation_blocks_later_stages_and_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "run"
            def first(work, previous):
                (work / "data").write_text("frozen")
                return {"ok": True}
            def mutate(work, previous):
                (previous["first"] / "data").write_text("modified")
                return {"ok": True}
            def never(work, previous):
                self.fail("must not run after evidence mutation")
            stages = {"first": first, "mutate": mutate, "never": never}
            state = run(root, "test", stages)
            self.assertEqual(state["status"], "BLOCKED")
            self.assertEqual(state["stages"]["mutate"]["status"], "FAILED")
            self.assertNotIn("never", state["stages"])
            with self.assertRaises(ValueError):
                run(root, "test", stages, resume=True)
