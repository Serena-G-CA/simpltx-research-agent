import json
import sys
import subprocess
import tempfile
import unittest
from pathlib import Path
from scripts.research.research_knowledge import retrieve_orientation as retrieve
from scripts.writing.debate import debate, command_adapter, ORDER
from scripts.evaluation.benchmark import reference, grade, prompts, ROOT
import xml.etree.ElementTree as ET
from scripts.mathematics.verify_math import verify, adjusted_rejections, conformal_rank
from scripts.writing.debate import verify as verify_transcript
from scripts.evaluation.compare_models import summarize_pairs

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

class MathematicalAndComparisonTests(unittest.TestCase):
    def test_exact_polynomial(self):
        self.assertTrue(verify({"kind":"polynomial_product","factors":[["1/3",1],[3,-1]],"expected":[1,"8/3",-1]})["pass"])
        self.assertFalse(verify({"kind":"polynomial_product","factors":[[1,1],[1,-1]],"expected":[1,0,1]})["pass"])

    def test_bh_step_up(self):
        self.assertEqual(adjusted_rejections(["0.02","0.03","0.04"],"0.05","BH"),[0,1,2])
        self.assertEqual(adjusted_rejections(["0.02","0.03","0.04"],"0.05","Holm"),[])

    def test_conformal_boundary(self):
        self.assertEqual(conformal_rank(9,"1/10"),{"rank":9,"infinite_threshold":False})
        self.assertEqual(conformal_rank(9,"1/20"),{"rank":10,"infinite_threshold":True})

    def test_invalid_numbers(self):
        for p in ([0.1],[True],["1.1"]):
            with self.assertRaises(ValueError):
                adjusted_rejections(p,"0.05","BH")

    def test_transcript_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"run"
            debate("task",lambda role,s,u:role,root,dict.fromkeys(ORDER,"mock"))
            self.assertEqual(verify_transcript(root)["verified_roles"],5)
            receipt=subprocess.run([sys.executable,"-m","scripts.writing.debate","--verify",str(root)],cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True,timeout=20)
            self.assertEqual(receipt.returncode,0,receipt.stderr)
            self.assertEqual(json.loads(receipt.stdout)["verified_roles"],5)
            (root/"blind.txt").write_text("changed")
            with self.assertRaises(ValueError):
                verify_transcript(root)

    def test_pairing(self):
        rows=[dict(model="m",task=t,trial=1,mode=mode,passed=ok)
              for t in ("a","b") for mode,ok in (("base",False),("skill",True))]
        self.assertEqual(summarize_pairs(rows,{"a":"x","b":"y"})["m"]["family_macro_delta"],1)
        with self.assertRaises(ValueError):
            summarize_pairs(rows[:-1],{"a":"x","b":"y"})

    def test_svg_assets(self):
        root=Path(__file__).resolve().parents[1]/"docs/figures"
        for name in ("architecture.svg","adversarial-review.svg"):
            svg=ET.parse(root/name).getroot()
            self.assertEqual(svg.tag,"{http://www.w3.org/2000/svg}svg")
            self.assertTrue(svg.get("viewBox"))
            self.assertFalse(any(x.tag.endswith("script") for x in svg.iter()))
