import json
import tempfile
import unittest
from pathlib import Path
from scripts.experiments.experiment_search import run, unseen_neighbors
from scripts.publication.paper_build import report
from scripts.writing.review_loop import review_loop

class ClosedLoopTests(unittest.TestCase):
    def test_search_and_build(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);inputs=root/"inputs";inputs.mkdir();(inputs/"data").write_text("fixed")
            ev=root/"eval.py";ev.write_text("fixture")
            cfg={"argv":["python",str(ev)],"evaluator_file":str(ev),"space":{"x":[0,1,2]},"baseline":{"x":0},"metric":"loss","direction":"min","split":"validation","trials":3,"timeout":1,"wall_seconds":30}
            def runner(argv,work,request,timeout):
                (work/"metrics.json").write_text(json.dumps({"split":"validation","loss":2-request["parameters"]["x"]}))
                return 0
            s=run(cfg,inputs,root/"run",runner)
            self.assertEqual(s["status"],"COMPLETE")
            self.assertEqual(s["best"]["value"],0)
            b=report(r"\input{secret} 50%",s,root/"paper")
            self.assertEqual(b["status"],"SOURCE_READY")
            self.assertNotIn(r"\input{secret}",(root/"paper/paper.tex").read_text())
            self.assertTrue((root/"paper/validation.svg").is_file())
    def test_review(self):
        with tempfile.TemporaryDirectory() as d:
            calls=[]
            def call(label,system,user):
                calls.append(label)
                self.assertIn("## Abstract",system)
                self.assertIn("## Introduction",system)
                self.assertIn("## Experiments and results",system)
                if label=="author":return "revised"
                return json.dumps({"fatal":False,"objections":["issue"] if len(calls)<3 else [],"rationale":"fixture"})
            result,draft=review_loop("draft","evidence","author",["r1","r2"],call,Path(d)/"r",2)
            self.assertEqual(result["status"],"NO_REPORTED_OBJECTIONS")
            self.assertEqual(draft,"revised")
            self.assertEqual(calls,["r1","r2","author","r1","r2"])

    def test_requests_keep_review_unresolved(self):
        with tempfile.TemporaryDirectory() as d:
            def call(label,system,user):
                return json.dumps({"fatal":False,"objections":[],"rationale":"need more data","experiment_requests":["extra"]})
            result,_=review_loop("draft","evidence","author",["r1","r2"],call,Path(d)/"r",1)
            self.assertEqual(result["status"],"UNRESOLVED")

    def test_unique_unseen_neighborhood(self):
        center={"x":0,"y":1}
        space={"x":[0,1,1,2],"y":[1,2]}
        seen={json.dumps(center,sort_keys=True),json.dumps({"x":1,"y":1},sort_keys=True)}
        choices=unseen_neighbors(center,space,seen)
        self.assertEqual(choices,[{"x":2,"y":1},{"x":0,"y":2}])
        seen.update(json.dumps(c,sort_keys=True) for c in choices)
        self.assertEqual(unseen_neighbors(center,space,seen),[])
