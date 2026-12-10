import tempfile
import unittest
from pathlib import Path
from scripts.evaluation.real_paper_eval import plan, digest
from scripts.evaluation.writing_benchmark import freeze_pair, score, DIMENSIONS

class WritingBenchmarkTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.schedule=plan(["paper-A"])
        self.blind=self.root/"blind"; self.blind.mkdir()
        self.execution={"rows":[]}
        self.grades={"graders":["g1","g2"],"grades":[]}
        for row in self.schedule:
            k=row["blind_id"]
            p=self.blind/(k+".txt"); p.write_text("draft "+k)
            self.execution["rows"].append({"blind_id":k,"status":"AWAITING_GRADING","sha256":digest(p)})
            for g in self.grades["graders"]:
                self.grades["grades"].append({"blind_id":k,"grader":g,"fatal":False,"dimensions":dict.fromkeys(DIMENSIONS,2),"rationale":"test reason","locator":"paragraph 1"})

    def result(self):
        return score(self.schedule,self.execution,self.grades,self.blind)

    def test_complete(self):
        self.assertEqual(self.result()["summary"]["skill"]["mean_score"],14)
    def test_single_fatal_veto_and_disagreement(self):
        self.grades["grades"][0]["fatal"]=True
        c=self.schedule[0]["condition"]
        s=self.result()["summary"][c]
        self.assertEqual((s["mean_score"],s["fatal_disagreements"]),(0,1))
    def test_missing_grade(self):
        self.grades["grades"].pop()
        with self.assertRaises(ValueError): self.result()
    def test_changed_output(self):
        (self.blind/(self.schedule[0]["blind_id"]+".txt")).write_text("edited")
        with self.assertRaises(ValueError): self.result()
    def test_failed_in_denominator(self):
        k=self.schedule[0]["blind_id"]
        self.execution["rows"][0]["status"]="FAILED"
        self.grades["grades"]=[g for g in self.grades["grades"] if g["blind_id"]!=k]
        s=self.result()["summary"][self.schedule[0]["condition"]]
        self.assertEqual((s["mean_score"],s["failed"]),(0,1))
    def test_duplicate_grade(self):
        self.grades["grades"].append(self.grades["grades"][0])
        with self.assertRaises(ValueError): self.result()
    def test_one_grader_rejected(self):
        self.grades["graders"]=["g1"]
        with self.assertRaises(ValueError): self.result()
    def test_reference_separation(self):
        w,r=self.root/"writer",self.root/"reference"
        for root,names in ((w,("task.md","facts.md")),(r,("reference.md","rubric.md","provenance.md"))):
            (root/"anon").mkdir(parents=True)
            for name in names: (root/"anon"/name).write_text(name)
        self.assertEqual(set(freeze_pair(w,r)["writer"]),{"anon"})
        (w/"anon"/"reference.md").write_text("leak")
        with self.assertRaises(ValueError): freeze_pair(w,r)
