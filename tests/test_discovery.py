import unittest
import json
from pathlib import Path
from scripts.mathematics.discovery import discover

class DiscoveryTest(unittest.TestCase):
    def test_family(self):
        spec=json.loads((Path(__file__).resolve().parents[1]/"examples"/"discovery.json").read_text())
        result=discover(spec)
        self.assertEqual(result["certified"],["-2","-1","0","1","2"])
        self.assertEqual(result["candidates"][0]["result"]["status"],"COUNTEREXAMPLE")
        self.assertEqual(result["candidates"][-1]["result"]["status"],"COUNTEREXAMPLE")
