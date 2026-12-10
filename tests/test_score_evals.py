import unittest
from scripts.evaluation.score_evals import score

class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.cases = [{"id": "a", "must": ["x", "y"], "fatal": ["z"]}]
        self.grades = [{"case_id": "a", "condition": "base", "trial": 1, "must": [True, False], "fatal": [False]},
                       {"case_id": "a", "condition": "skill", "trial": 1, "must": [True, True], "fatal": [True]}]

    def test_fatal_overrides(self):
        result = score(self.cases, self.grades)
        self.assertEqual(result["base"]["mean"], 0.5)
        self.assertEqual(result["skill"]["mean"], 0)
        self.assertEqual(result["skill"]["fatal_rate"], 1)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            score(self.cases, self.grades + self.grades)

    def test_unmatched(self):
        with self.assertRaises(ValueError):
            score(self.cases, self.grades + [dict(self.grades[0], trial=2)])

    def test_invalid_boolean(self):
        self.grades[0]["must"] = [1, 0]
        with self.assertRaises(ValueError):
            score(self.cases, self.grades)
