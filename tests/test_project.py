import json
import tempfile
import unittest
from pathlib import Path
from scripts.core.project import init, load, transition, verify, validate_plan

class ProjectTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "state.json"
        self.plan = {"goal": "check paper", "tasks": [
            {"id": "a", "objective": "inspect", "acceptance": "report", "depends_on": []},
            {"id": "b", "objective": "revise", "acceptance": "diff", "depends_on": ["a"]}]}
        init(self.state, self.plan)
        (self.root / "report.txt").write_text("observed")

    def test_dependencies_and_resume(self):
        with self.assertRaises(ValueError):
            transition(self.state, "b", "RUNNING", "start")
        transition(self.state, "a", "RUNNING", "start")
        transition(self.state, "a", "BLOCKED", "missing source")
        transition(self.state, "a", "RUNNING", "source received")
        transition(self.state, "a", "DONE", "acceptance inspected", ["report.txt"])
        transition(self.state, "b", "RUNNING", "start")
        self.assertEqual(len(load(self.state)["history"]), 5)
        self.assertEqual(verify(self.state), [])

    def test_done_requires_evidence(self):
        transition(self.state, "a", "RUNNING", "start")
        with self.assertRaises(ValueError):
            transition(self.state, "a", "DONE", "claimed done")

    def test_tampered_evidence_blocks_next_step(self):
        transition(self.state, "a", "RUNNING", "start")
        transition(self.state, "a", "DONE", "reviewed", ["report.txt"])
        (self.root / "report.txt").write_text("modified")
        self.assertTrue(verify(self.state))
        with self.assertRaises(ValueError):
            transition(self.state, "b", "RUNNING", "start")

    def test_escape_and_self_reference(self):
        transition(self.state, "a", "RUNNING", "start")
        for path in ("../secret", "state.json"):
            with self.assertRaises(ValueError):
                transition(self.state, "a", "DONE", "reviewed", [path])

    def test_cycle(self):
        self.plan["tasks"][0]["depends_on"] = ["b"]
        with self.assertRaises(ValueError):
            validate_plan(self.plan)

    def test_no_overwrite(self):
        with self.assertRaises(ValueError):
            init(self.state, self.plan)

    def test_unknown_dependency(self):
        self.plan["tasks"][0]["depends_on"] = ["missing"]
        with self.assertRaises(ValueError):
            validate_plan(self.plan)

    def test_done_immutable(self):
        transition(self.state, "a", "RUNNING", "start")
        transition(self.state, "a", "DONE", "reviewed", ["report.txt"])
        with self.assertRaises(ValueError):
            transition(self.state, "a", "RUNNING", "restart")

    def test_long_dependency_chain(self):
        tasks = [{"id": str(i), "objective": "check", "acceptance": "report",
                  "depends_on": [str(i - 1)] if i else []} for i in range(2000)]
        validate_plan({"goal": "chain", "tasks": tasks})
        tasks[0]["depends_on"] = ["1999"]
        with self.assertRaisesRegex(ValueError, "dependency cycle"):
            validate_plan({"goal": "chain", "tasks": tasks})

    def test_self_dependency(self):
        self.plan["tasks"][0]["depends_on"] = ["a"]
        with self.assertRaisesRegex(ValueError, "dependency cycle"):
            validate_plan(self.plan)
