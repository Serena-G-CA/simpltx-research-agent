import datetime as dt
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from scripts.research.idea_engine import sources, validate_ideas, run


class IdeaTests(unittest.TestCase):
    def test_evidence_and_challenge(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); src=root/"sources"; src.mkdir()
            today=dt.date(2026,12,9)
            papers=[]
            for i in range(2):
                f=src/f"p{i}.txt"; quote=f"Fixture assumption {i}"; f.write_text(quote)
                papers.append(dict(id=f"p{i}",title=f"Fixture {i}",venue="ICML",year=2026,
                    url=f"https://example.org/{i}",identity=f"fixture-{i}",status="main_track",
                    top_venue=True,checked_on=str(today),verification_note="synthetic fixture",
                    path=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                    passages=[dict(kind="assumption",quote=quote)]))
            packet=dict(topic="fixture",target_venue="ICML",budget="CPU",searched_on=str(today),
                        queries=["fixture"],papers=papers)
            idea=dict(id="i",question="q",gap="g",gap_type="assumption",gap_evidence=["p0:1"],
                      closest_evidence=["p1:1"],breakthrough="mechanism",hypothesis="h",
                      closest_difference="d",decisive_test="t",falsifier="f",resources="CPU",
                      failure_mode="risk",countersearch_query="public terms")
            _, refs, recent=sources(packet,src,today)
            for override in ({"gap_evidence":["fake:1"]},{"closest_evidence":["p0:1"]},{"falsifier":""}):
                with self.assertRaises(ValueError):
                    validate_ideas([dict(idea,**override)],refs,recent)
            p=root/"packet.json"; p.write_text(json.dumps(packet))
            calls=[]
            def fake(argv,**kwargs):
                calls.append(argv)
                if argv==["author"]:
                    self.assertIn("limiting assumption or invariant",json.loads(kwargs["input"])["system"])
                response=[idea] if argv==["author"] else [
                    dict(id="i",verdict="unresolved",strongest_objection="alternative",
                         novelty_risk="unknown",feasibility="CPU",next_check="search",evidence=["p1:1"])]
                return SimpleNamespace(returncode=0,stdout=json.dumps(response),stderr="")
            out=root/"out"
            with self.assertRaises(ValueError):
                run(p,src,out,["author"],["reviewer"],runner=fake,today=today)
            result=run(p,src,out,["author"],["reviewer"],True,fake,today)
            self.assertEqual(calls,[["author"],["reviewer"]])
            self.assertEqual(result["reviews"][0]["verdict"],"unresolved")
            self.assertTrue((out/"ideas.json").is_file())
            papers[1]["status"]="preprint"
            with self.assertRaises(ValueError):
                sources(packet,src,today)
            papers[1]["status"]="main_track"
            (src/"p0.txt").write_text("changed")
            with self.assertRaises(ValueError):
                sources(packet,src,today)
