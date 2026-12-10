import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from scripts.research.knowledge_graph import investigate, load_edges
from scripts.research.research_knowledge import load_cards, ROOT

class KnowledgeGraphTests(unittest.TestCase):
    def test_integrity(self):
        self.assertEqual(len(load_cards()),24)
        self.assertEqual(len(load_edges()),34)
    def test_risk(self):
        p=investigate("learn then test risk control",budget=16000)
        self.assertEqual(p["direct"][0]["id"],"risk-control")
        self.assertIn("multiplicity",{x["id"] for x in p["related"]})
        self.assertIn("conformal",{x["id"] for x in p["related"]})
    def test_control(self):
        p=investigate("control barrier function",budget=16000)
        self.assertIn("lyapunov",{x["id"] for x in p["related"]})
        self.assertIn("optimization",{x["id"] for x in p["related"]})
    def test_new_methods(self):
        for q,id in [("split conformal","conformal"),("optional stopping","sequential"),("delayed feedback","online-learning"),("position bias","llm-judge"),("crps","distribution-forecast"),("递归可行","robust-control")]:
            self.assertEqual(investigate(q)["direct"][0]["id"],id)
    def test_budget_and_endpoints(self):
        for budget in (256,1000,3000,10000):
            p=investigate("risk control",budget=budget)
            self.assertLessEqual(p["payload_chars"],budget)
            ids={c["id"] for c in p["direct"]+p["related"]}
            for e in p["relations"]:
                self.assertIn(e["source"],ids)
                self.assertIn(e["target"],ids)
        self.assertEqual(investigate("astronomy")["direct"],[])
    def test_invalid_edge(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"knowledge").mkdir()
            (root/"knowledge/methods.json").write_bytes((ROOT/"knowledge/methods.json").read_bytes())
            edges=load_edges()
            edges[0]["target"]="missing"
            (root/"knowledge/relations.json").write_text(json.dumps(edges),encoding="utf-8")
            with self.assertRaises(ValueError):
                load_edges(root)

    def test_one_catalog_read(self):
        with patch('scripts.research.knowledge_graph.load_cards', wraps=load_cards) as read:
            result=investigate('risk control',budget=16000)
        self.assertTrue(result['direct'])
        self.assertEqual(read.call_count,1)
