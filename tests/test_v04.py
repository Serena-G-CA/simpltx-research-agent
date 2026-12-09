import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from scripts.verify_math import verify, adjusted_rejections, conformal_rank
from scripts.debate import debate, ORDER
from scripts.verify_debate import verify as verify_transcript
from scripts.paired_report import summarize_pairs

class V04Tests(unittest.TestCase):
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
