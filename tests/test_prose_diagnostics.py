import unittest

from scripts.writing.prose_diagnostics import diagnose


class ProseDiagnosticsTests(unittest.TestCase):
    def test_flags_three_consecutive_short_sentences(self):
        findings = diagnose("Results improved. Costs fell. Latency dropped.")
        self.assertIn("short-sentence-run", {item["rule"] for item in findings})

    def test_flags_repeated_sentence_opening(self):
        text = (
            "The method improves calibration. The method reduces variance. "
            "The method also stabilizes selection."
        )
        findings = diagnose(text)
        self.assertIn("repeated-opening", {item["rule"] for item in findings})

    def test_flags_repeated_contrast_templates(self):
        text = (
            "The method is not a classifier but a filter. "
            "It is not a planner but a monitor. "
            "The result is not a proof but an observation."
        )
        findings = diagnose(text)
        self.assertIn("contrast-cluster", {item["rule"] for item in findings})

    def test_flags_stock_phrase_for_review(self):
        findings = diagnose("It is worth noting that the sample is small.")
        self.assertIn("stock-phrase", {item["rule"] for item in findings})

    def test_ignores_headings_tables_and_fenced_code(self):
        fence = chr(96) * 3
        text = (
            "# It is worth noting that this heading is metadata.\n\n"
            "| It is worth noting that this is a table. |\n\n"
            + fence + "text\nIt is worth noting that this is code.\n"
            + fence + "\n\n"
            + "The paired estimator uses matched observations. "
            "Its uncertainty is reported with a bootstrap interval."
        )
        self.assertEqual(diagnose(text), [])

    def test_single_em_dash_is_not_flagged(self):
        findings = diagnose(
            "The estimate is stable—within the prespecified tolerance—and the interval is narrow."
        )
        self.assertEqual(findings, [])

    def test_clear_academic_paragraph_is_not_flagged(self):
        text = (
            "A paired design estimates the difference under matched experimental conditions. "
            "We report the median effect together with its bootstrap confidence interval. "
            "The resulting interval excludes zero under the prespecified evaluation protocol."
        )
        self.assertEqual(diagnose(text), [])

    def test_non_text_input_is_rejected(self):
        with self.assertRaises(TypeError):
            diagnose(None)


if __name__ == "__main__":
    unittest.main()
