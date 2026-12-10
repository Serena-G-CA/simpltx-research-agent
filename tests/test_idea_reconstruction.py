import json
import tempfile
import unittest
from pathlib import Path
from scripts.research.idea_reconstruction import freeze, compare, DIMENSIONS


class ReconstructionTests(unittest.TestCase):
    def test_freeze_reveal_and_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def put(name,obj):
                p=root/name
                p.write_text(json.dumps(obj))
                return p
            problem=put("problem.json",dict(case_id="case",problem="q",
                known_constraints="constraints",information_cutoff="prior"))
            prediction=put("prediction.json",dict(case_id="case",obstacle="gap",
                candidates=[dict(id="a",mechanism="m",assumptions="assumptions",
                    falsifier="f",decisive_test="test",resources="CPU")],
                selected="a",selection_reason="why"))
            receipt=root/"receipt.json"
            freeze(problem,prediction,receipt)
            reference=put("ref.json",dict(case_id="case",title="Fixture",source_url="https://example.org",
                actual_contribution="m2",evidence_locator="abstract",scope="fixture"))
            review=put("review.json",dict(case_id="case",
                dimensions={d:dict(verdict="not_assessed",reason="fixture",evidence="fixture") for d in DIMENSIONS},
                strongest_missed_insight="gap",transferable_lesson="lesson",alternative_assessment="unknown",
                policy_change="change",new_holdout_test="test",leakage_note="synthetic"))
            result=compare(problem,prediction,receipt,reference,review,root/"result.json")
            self.assertIn("not_assessed",str(result["review"]))
            prediction.write_text(prediction.read_text()+" ")
            with self.assertRaisesRegex(ValueError,"changed"):
                compare(problem,prediction,receipt,reference,review,root/"second.json")
    def test_reject_solution_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); p=root/"p"; i=root/"i"
            p.write_text(json.dumps(dict(case_id="x",problem="q",known_constraints="c",
                                         information_cutoff="prior",title="revealed")))
            i.write_text("{}")
            with self.assertRaisesRegex(ValueError,"exclude"):
                freeze(p,i,root/"receipt")
