import shutil
import tempfile
import unittest
from pathlib import Path
from scripts.publication.latex_check import check
from scripts.evaluation.paper_tasks import grade,verify,ROOT
import copy
import hashlib
from scripts.writing.context_pack import build, verify as verify_context
from scripts.writing.revision_check import check as check_revision

class RevisionTests(unittest.TestCase):
    def test_fixture_reference_and_input(self):
        self.assertTrue(verify())

    def test_data_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"candidate"
            shutil.copytree(ROOT/"numbers/reference",p)
            (p/"results.csv").write_text("method,accuracy\nbaseline,0.52\nnew,0.99\n")
            self.assertFalse(grade("numbers",p)["pass"])

    def test_stale_abstract(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"candidate"
            shutil.copytree(ROOT/"numbers/reference",p)
            source=p/"main.tex"
            source.write_text(source.read_text().replace("5 percentage points. % AUDIT:abstract","15 percentage points. % AUDIT:abstract"))
            self.assertFalse(grade("numbers",p)["checks"]["abstract"])

    def test_missing_graphics_and_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"main.tex"
            p.write_text(r"\includegraphics{missing.pdf}"+"\n"+r"\input{../outside}")
            self.assertEqual({e["code"] for e in check(p)["errors"]},{"missing_file","path_escape"})

    def test_duplicate_labels_and_cycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"main.tex"
            p.write_text(r"\label{x}\label{x}\input{main}")
            self.assertEqual({e["code"] for e in check(p)["errors"]},{"duplicate_label","include_cycle"})

    def test_comments_not_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"main.tex"
            p.write_text("% "+r"\ref{missing}"+"\n"+r"\label{ok}\ref{ok}")
            self.assertTrue(check(p)["pass"])

class ContinuityTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.paper=self.root/"paper.tex"
        self.paper.write_text("Intro\nNew theorem assumes exchangeability.\nResults\n",encoding="utf-8")
        self.selection={"ranges":[{"path":"paper.tex","start":2,"end":2}]}
        self.old={"version":"v1","issues":[{"id":"R1","severity":"BLOCKER","status":"OPEN",
                   "finding":"Assumption missing","disposition":"Investigate","evidence":[]}]}
        self.new=copy.deepcopy(self.old)
        self.new["version"]="v2"

    def resolved(self):
        item=self.new["issues"][0]
        item.update(status="RESOLVED",disposition="Added assumption",evidence=[{
            "path":"paper.tex","start":2,"end":2,
            "sha256":hashlib.sha256(self.paper.read_bytes()).hexdigest(),
            "quote":"New theorem assumes exchangeability."}])
        return item

    def test_context(self):
        pack=build(self.root,self.selection)
        self.assertEqual(pack["ranges"][0]["text"],"New theorem assumes exchangeability.")
        self.assertTrue(verify_context(self.root,pack)["pass"])
        self.paper.write_text("Changed\nNew theorem assumes exchangeability.\nResults\n")
        with self.assertRaises(ValueError):
            verify_context(self.root,pack)

    def test_context_tamper(self):
        pack=build(self.root,self.selection)
        pack["ranges"][0]["text"]="fabricated"
        with self.assertRaises(ValueError):
            verify_context(self.root,pack)

    def test_disallowed_paths(self):
        for path in ("../paper.tex",".env.txt","api-key.json","image.png"):
            with self.assertRaises(ValueError):
                build(self.root,{"ranges":[{"path":path,"start":1,"end":1}]})

    def test_duplicate_ranges(self):
        with self.assertRaises(ValueError):
            build(self.root,{"ranges":self.selection["ranges"]*2})

    def test_symlink(self):
        (self.root/"alias.tex").symlink_to(self.paper)
        with self.assertRaises(ValueError):
            build(self.root,{"ranges":[{"path":"alias.tex","start":1,"end":1}]})

    def test_valid_closure(self):
        self.resolved()
        self.assertTrue(check_revision(self.root,self.old,self.new)["pass"])

    def test_stale_evidence(self):
        self.resolved()
        self.paper.write_text("changed\n")
        self.assertFalse(check_revision(self.root,self.old,self.new)["pass"])

    def test_dropped_issue(self):
        self.new["issues"]=[]
        self.assertFalse(check_revision(self.root,self.old,self.new)["pass"])

    def test_unchanged_evidence_not_closure(self):
        self.old["issues"][0]["evidence"]=copy.deepcopy(self.resolved()["evidence"])
        self.assertFalse(check_revision(self.root,self.old,self.new)["pass"])

    def test_reopen(self):
        self.resolved()
        prior=copy.deepcopy(self.new)
        self.new["version"]="v3"
        self.new["issues"][0].update(status="OPEN",disposition="Proof remains incomplete")
        self.assertEqual(check_revision(self.root,prior,self.new)["reopened"],["R1"])

    def test_changed_finding(self):
        self.new["issues"][0]["finding"]="Different problem"
        self.assertFalse(check_revision(self.root,self.old,self.new)["pass"])
