import unittest
from scripts.mathematics.paired_inference import paired, holm, evaluate
from scripts.mathematics.scientific_loop import decide

class PairedInferenceTests(unittest.TestCase):
    def test_all_wins(self):
        rows=[{"unit":str(i),"baseline":0,"candidate":1} for i in range(5)]
        self.assertEqual(paired(rows)["p_one_sided"],"1/32")
        self.assertEqual(paired(rows,margin=1)["ties"],5)
        self.assertEqual(paired(rows,direction="min")["p_one_sided"],"1")

    def test_duplicate_units(self):
        row={"unit":"a","baseline":0,"candidate":1}
        with self.assertRaises(ValueError):
            paired([row,row])

    def test_holm(self):
        self.assertEqual(holm({"a":"1/100","b":"1/25","c":"1/20"}),{"a":"3/100","b":"2/25","c":"2/25"})

    def test_confirmation_only(self):
        with self.assertRaises(ValueError):
            evaluate({"split":"validation"})

    def test_no_gain_and_budget(self):
        ledger={"split":"validation","trials":[{"status":"KEEP","value":1},{"status":"KEEP","value":1}]}
        self.assertEqual(decide(ledger,"min",0,2)["action"],"STOP_NO_DECISIVE_GAIN")
        ledger["trials"][0]["status"]="CRASH"
        self.assertEqual(decide(ledger,"min",0,2)["action"],"STOP_NO_VALID_BASELINE")
