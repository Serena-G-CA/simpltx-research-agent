import json
import tempfile
import unittest
from pathlib import Path
from scripts.evaluation.compare_models import run, paired_report
from scripts.evaluation.benchmark import prompts, reference

class CompareTests(unittest.TestCase):
    def test_matched_and_raw_outputs(self):
        seen=[]
        answers=reference()
        lookup={p:k for k,p in prompts().items()}
        def factory(spec):
            def call(role,system,prompt):
                seen.append(prompt)
                return json.dumps(answers[lookup[prompt]])
            return call
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"run"
            result=run({"fixture":{}},out,1,call_factory=factory)
            self.assertEqual(result["fixture"]["base"]["passed"],4)
            self.assertEqual(result["fixture"]["skill"]["passed"],4)
            self.assertEqual(len(seen),8)
            self.assertEqual(len(list(out.glob("response-*.txt"))),8)
            self.assertEqual(json.loads((out/"results.json").read_text())["status"],"COMPLETE")
            report=paired_report(out/"results.json")
            self.assertEqual(report["fixture"]["family_macro_delta"],0)
            self.assertEqual(report["fixture"]["n_families"],2)

    def test_invalid_output_is_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            result=run({"fixture":{}},Path(tmp)/"run",1,call_factory=lambda spec:lambda *args:"not json")
            self.assertEqual(result["fixture"]["base"]["errors"],4)
            self.assertEqual(result["fixture"]["skill"]["passed"],0)
