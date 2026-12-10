import json
import collections
import math
import random
import tempfile
import unittest
from pathlib import Path
from scripts.research.literature_engine import discover
from scripts.research.hybrid_rag import bm25, vector_rank, retrieve, tokens
from scripts.core.audit import locate
from scripts.research.reasoning_engine import propose
from scripts.research.research_knowledge import load_registry as load, lookup_registry as lookup
from scripts.research.research_knowledge import load_cards

class ResearchStackTests(unittest.TestCase):
    def test_providers(self):
        atom=b'<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom"><entry><id>https://arxiv.org/abs/1234.5678</id><title>Example</title><published>2024-01-01</published><summary>abstract</summary><arxiv:doi>10.1/x</arxiv:doi></entry></feed>'
        def fake(url):
            if "arxiv.org" in url:return atom
            if "openalex.org" in url:return json.dumps({"results":[{"id":"W1","display_name":"Example","doi":"https://doi.org/10.1/x","abstract_inverted_index":{"second":[1],"first":[0]}}]}).encode()
            return json.dumps({"message":{"items":[{"DOI":"10.1/x","title":["Example"],"URL":"https://doi.org/10.1/x"}]}}).encode()
        r=discover("public query",transport=fake)
        self.assertEqual(r["status"],"complete")
        self.assertEqual(len(r["groups"]),1)
        self.assertEqual(len(r["groups"][0]),3)
        self.assertEqual(r["groups"][0][1]["abstract"],"first second")
    def test_failure(self):
        def fail(url):raise OSError("fixture")
        self.assertEqual(discover("query",transport=fail)["status"],"failed")
    def test_rag(self):
        self.assertEqual(bm25("risk",{"a":"risk risk","b":"control"}),["a"])
        self.assertEqual(bm25("risk control",{"b":"risk control","a":"risk control","c":"irrelevant"}),["a","b"])
        self.assertEqual(bm25("risk",{}),[])
        self.assertEqual(vector_rank([1,0],{"a":[1,0],"b":[0,1]}),["a"])
        self.assertEqual(retrieve("control barrier function")["mode"],"bm25")
        e={"model":"fixture","query_text":"cbf","query":[1,0],"documents":{c["id"]:([1,0] if c["id"]=="cbf" else [0,1]) for c in load_cards()}}
        self.assertEqual(retrieve("cbf",e)["results"][0]["id"],"cbf")
        with self.assertRaises(ValueError):retrieve("different",e)
    def test_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"source.txt";p.write_text("first\nclaim\nlast",encoding="utf-8")
            r=locate(p,"claim")
            self.assertEqual(r["matches"][0]["start_line"],2)
            self.assertEqual(locate(p,"absent")["status"],"not_found")
            self.assertEqual(locate(p,"claim","bad")["status"],"hash_mismatch")
            self.assertEqual(r["entailment"],"not assessed")
    def test_registries(self):
        self.assertEqual(len(load("theorems")),100)
        self.assertEqual(len(load("benchmarks")),7)
        self.assertEqual(lookup("benchmarks","METR-LA")[0]["id"],"METR-LA")
    def test_gap(self):
        r=propose("learn then test risk control")
        self.assertTrue(r["hypotheses"])
        self.assertTrue(all("novelty not established" in h["status"] for h in r["hypotheses"]))
        self.assertFalse(propose("astronomy")["hypotheses"])

    def test_sparse_bm25_matches_dense_reference(self):
        rng=random.Random(17)
        vocabulary=["risk","control","theory","test","统计","安全","a1","b2"]
        docs={str(i):" ".join(rng.choices(vocabulary,k=rng.randrange(0,40))) for i in range(80)}
        counts={k:collections.Counter(tokens(v)) for k,v in docs.items()}
        lengths={k:sum(c.values()) for k,c in counts.items()}
        avg=max(1,sum(lengths.values())/max(1,len(counts)))
        for query in ["", "notfound", *(" ".join(rng.choices(vocabulary,k=5)) for _ in range(20))]:
            scores={}
            for term in sorted(set(tokens(query))):
                df=sum(term in c for c in counts.values())
                idf=math.log(1+(len(counts)-df+.5)/(df+.5))
                for k,c in counts.items():
                    f=c[term]
                    if f:
                        scores[k]=scores.get(k,0)+idf*f*2.2/(f+1.2*(.25+.75*lengths[k]/avg))
            self.assertEqual(bm25(query,docs),sorted(scores,key=lambda k:(-scores[k],k)))
