import datetime as dt
import json
import unittest
from scripts.research.literature_engine import recent_search as search
from scripts.publication.publication_assets import metric_cells, bibliography, evidence_matches, table

class AssetsTests(unittest.TestCase):
    def test_best(self):
        self.assertEqual(metric_cells([1,2,1,None],"min",2),
                         [r"\textbf{1.00}","2.00",r"\textbf{1.00}","--"])
        self.assertEqual(metric_cells([1.001,1.002],"max",2),["1.00",r"\textbf{1.00}"])
        self.assertIn(r"\textbf{0.500}",table([{"method":"A","values":{"loss":0.5}}],[{"name":"loss","direction":"min"}]))
        with self.assertRaises(ValueError): metric_cells([float("nan")],"max")
    def test_bib(self):
        now=dt.date(2026,12,9)
        row=dict(key="a",kind="inproceedings",title="An AI Method",authors=["Doe, Jane"],year=2026,venue="ICML",url="https://example.org/paper",evidence="section 2",checked_on=str(now),top_venue=True)
        self.assertIn("title = {{An AI Method}}",bibliography([row],["a"],now))
        with self.assertRaises(ValueError): bibliography([row],["unknown"],now)
        with self.assertRaises(ValueError): bibliography([dict(row,kind="preprint")],["a"],now)
        with self.assertRaises(ValueError): bibliography([dict(row,checked_on="2025-01-01")],["a"],now)
    def test_search(self):
        def fake(url):
            return json.dumps({"result":{"hits":{"hit":[{"info":{"key":"conf/icml/X","year":"2026","venue":"ICML","type":"Conference and Workshop Papers"}},{"info":{"key":"journals/corr/X","year":"2026","venue":"CoRR","type":"Informal or Other Publication"}}]}}}).encode()
        result=search("risk",["ICML"],1,transport=fake,today=dt.date(2026,12,9))
        self.assertEqual(len(result["candidates"]),1)
        self.assertEqual(len(result["queries"]),2)
    def test_evidence(self):
        spec={"nodes":[{"evidence":"L1: real input"}],"edges":[]}
        self.assertTrue(evidence_matches(spec,"real input\noutput"))
        self.assertFalse(evidence_matches(spec,"other"))
