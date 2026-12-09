import hashlib
import tempfile
import unittest
from pathlib import Path
from scripts.semantic_index import build,query_index,catalog
from scripts.claim_review import candidates,audit
from scripts.formal_math import polynomial_identity,lean_check

class QualityTests(unittest.TestCase):
    def test_embeddings(self):
        docs=catalog()
        encode=lambda texts:[[1,0] if "cbf" in t.lower() else [0,1] for t in texts]
        idx=build(docs,encode,"fixture")
        self.assertEqual(query_index("cbf",idx,docs,encode,"fixture")["mode"],"hybrid")
        with self.assertRaises(ValueError):
            query_index("cbf",idx,dict(docs,extra="new"),encode,"fixture")
    def test_claims(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"paper.txt";p.write_text("We prove a bound.\nAccuracy improved by 5%.")
            self.assertEqual(len(candidates(p)["claims"]),2)
            e={"path":"paper.txt","sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"quote":"5%"}
            ledger=[{"claim_id":"c","claim":"accuracy","evidence":[e]}]
            self.assertEqual(audit(d,ledger)[0]["status"],"location_verified")
            p.write_text("changed")
            self.assertEqual(audit(d,ledger)[0]["status"],"binding_failed")
            e["path"]="../other.txt"
            with self.assertRaises(ValueError):audit(d,ledger)
    def test_math(self):
        try: import sympy
        except ImportError: self.skipTest("optional SymPy unavailable")
        t={"variables":["x"],"left":[{"powers":[1],"coefficient":"1/2"},{"powers":[1],"coefficient":"1/2"}],"right":[{"powers":[1],"coefficient":1}]}
        self.assertTrue(polynomial_identity(t)["pass"])
        t["right"][0]["coefficient"]=2
        self.assertFalse(polynomial_identity(t)["pass"])
    def test_lean_permission(self):
        with self.assertRaises(ValueError):lean_check("x.lean")
