import json
import sys
import tempfile
import unittest
from pathlib import Path
from scripts.knowledge import retrieve
from scripts.debate import debate, command_adapter, ORDER
from scripts.benchmark import reference, grade, prompts, ROOT

class ResearchTests(unittest.TestCase):
    def test_knowledge(self):
        self.assertEqual(retrieve("conformal FDR")[0]["id"], "statistics")
        self.assertEqual(retrieve("机器人安全")[0]["id"], "control")
        self.assertEqual(retrieve("unrelated"), [])

    def test_certified_data(self):
        result = grade(reference(), json.loads((ROOT/"certified.json").read_text()))
        self.assertEqual(result["passed"], 4)
        self.assertEqual(len(prompts()), 4)

    def test_wrong_answers(self):
        ans = reference()
        ans["N01"]["n"] = True
        self.assertEqual(grade(ans, reference())["passed"], 3)
        del ans["M01"]
        with self.assertRaises(ValueError):
            grade(ans, reference())

    def test_blind_and_roles(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"run"
            seen = {}
            def fake(role, system, user):
                seen[role] = json.loads(user)["prior_outputs"]
                return role + " response"
            answer = debate("task", fake, out, dict.fromkeys(ORDER,"mock"))
            self.assertEqual(answer, "judge response")
            self.assertEqual(seen["author"], {})
            self.assertEqual(seen["blind"], {})
            self.assertEqual(set(seen["critic"]), {"author","blind"})
            self.assertEqual(len(json.loads((out/"manifest.json").read_text())["calls"]),5)

    def test_failure_no_final(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"run"
            def fail(role, system, user):
                if role == "critic":
                    raise RuntimeError("fake error")
                return "response"
            with self.assertRaises(RuntimeError):
                debate("task", fail, out, dict.fromkeys(ORDER,"mock"))
            self.assertFalse((out/"judge.txt").exists())
            self.assertEqual(json.loads((out/"manifest.json").read_text())["status"],"FAIL")

    def test_command_adapter(self):
        spec = {"model":"fixture","argv":[sys.executable,"-c","import json,sys; print(json.load(sys.stdin)['user'])"]}
        call = command_adapter(dict.fromkeys(ORDER,spec))
        self.assertEqual(call("author","sys","test"),"test")
