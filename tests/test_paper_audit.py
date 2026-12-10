import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from scripts.writing.paper_audit import audit
EXAMPLE=Path(__file__).resolve().parents[1]/"examples/paper-audit"

class PaperAuditTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/"example"
        shutil.copytree(EXAMPLE,self.root)
        self.mapping=self.root/"audit.json"
        self.doc=json.loads(self.mapping.read_text())
    def save(self):
        self.mapping.write_text(json.dumps(self.doc))
    def test_example(self):
        self.assertEqual(audit(self.mapping)["passed"],1)
    def test_changed_data(self):
        (self.root/"results.csv").write_text("method,accuracy\nbaseline,0.52\nnew,0.99\n")
        self.assertEqual(audit(self.mapping)["passed"],0)
    def test_wrong_claim(self):
        p=self.root/"manuscript.md"
        p.write_text(p.read_text().replace("5 percentage","15 percentage"))
        c=self.doc["claims"][0]
        c["manuscript"]["sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
        c["manuscript"]["quote"]=c["manuscript"]["quote"].replace("5 percentage","15 percentage")
        c["literal"]="15"
        self.save()
        self.assertEqual(audit(self.mapping)["passed"],0)
    def test_locator(self):
        self.doc["claims"][0]["manuscript"].update(line_start=1,line_end=1)
        self.save()
        self.assertEqual(audit(self.mapping)["passed"],0)
    def test_duplicate_csv_key(self):
        p=self.root/"results.csv"
        p.write_text(p.read_text()+"new,0.57\n")
        for s in self.doc["claims"][0]["inputs"]:
            s["sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
        self.save()
        self.assertEqual(audit(self.mapping)["passed"],0)
    def test_escape(self):
        self.doc["claims"][0]["inputs"][0]["path"]="../outside.csv"
        self.save()
        self.assertEqual(audit(self.mapping)["passed"],0)
    def test_relative_percent(self):
        self.doc["claims"][0].update(operation="relative_percent",unit="percent")
        self.save()
        self.assertEqual(audit(self.mapping)["passed"],0)
