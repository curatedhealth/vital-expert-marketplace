import copy
import json
import unittest
from pathlib import Path

import benchmarks as bm

GOOD = json.loads((Path(__file__).resolve().parent.parent / "evals" / "fixtures" / "good-benchmarks-input.json").read_text())


class TestStats(unittest.TestCase):
    def test_range_n_and_median(self):
        f = bm.run(GOOD)["fields"]["upfront_usd_m"]
        self.assertEqual((f["n"], f["low"], f["median"], f["high"]), (4, 100, 175, 250))       # median of 100, 150, 200, 250

    def test_leave_one_out_ranges(self):
        loo = bm.run(GOOD)["fields"]["upfront_usd_m"]["leave_one_out"]
        self.assertEqual(loo["D1"], {"low": 150, "median": 200, "high": 250})
        self.assertEqual(loo["D4"], {"low": 100, "median": 150, "high": 200})

    def test_null_term_is_skipped_not_zero(self):
        f = bm.run(GOOD)["fields"]["milestones_usd_m"]
        self.assertEqual((f["n"], f["low"], f["median"], f["high"]), (3, 400, 500, 900))

    def test_fewer_than_min_n_is_a_gap(self):
        d = copy.deepcopy(GOOD)
        d["min_n"] = 4
        o = bm.run(d)
        self.assertEqual(o["fields"]["milestones_usd_m"]["state"], "GAP")
        self.assertEqual(o["gaps"][0]["field"], "milestones_usd_m")
        self.assertIn("not filled", o["gaps"][0]["consequence"])

    def test_subject_position_is_arithmetic(self):
        p = bm.run(GOOD)["subject_position"]
        self.assertEqual(p["upfront_usd_m"]["position"], "within")              # 120 in 100..250
        self.assertEqual(p["milestones_usd_m"]["position"], "above")            # 1200 above 900
        self.assertEqual(p["royalty_pct_high"]["position"], "below")            # 9 below 10
        self.assertEqual(p["signing_bonus_usd_m"]["position"], "no range")
        self.assertIn("not a statement that the term is fair", p["upfront_usd_m"]["note"])

    def test_boundary_values_count_as_within(self):
        d = copy.deepcopy(GOOD)
        d["subject"]["terms"]["upfront_usd_m"] = 250
        self.assertEqual(bm.run(d)["subject_position"]["upfront_usd_m"]["position"], "within")


class TestBoundaries(unittest.TestCase):
    def test_fairness_keys_and_adoption_refused(self):
        for k in ("fair_value", "market_price", "adopted_valuation", "recommended_terms"):
            d = copy.deepcopy(GOOD)
            d[k] = 1
            with self.assertRaises(bm.InputError) as cm:
                bm.run(d)
            self.assertEqual(cm.exception.code, "E_FAIRNESS")

    def test_currency_source_and_values(self):
        d = copy.deepcopy(GOOD)
        del d["currency"]
        with self.assertRaises(bm.InputError) as cm:
            bm.run(d)
        self.assertEqual(cm.exception.code, "E_CURRENCY")
        d = copy.deepcopy(GOOD)
        del d["deals"][0]["source"]["date"]
        with self.assertRaises(bm.InputError) as cm:
            bm.run(d)
        self.assertEqual(cm.exception.code, "E_SOURCE")
        d = copy.deepcopy(GOOD)
        d["deals"][0]["terms"]["upfront_usd_m"] = "n/a"
        with self.assertRaises(bm.InputError) as cm:
            bm.run(d)
        self.assertEqual(cm.exception.code, "E_VALUE")

    def test_human_only_and_ids(self):
        self.assertEqual(bm.run(GOOD)["adopted_valuation"], "HUMAN ONLY")
        d = copy.deepcopy(GOOD)
        d["deals"][1]["id"] = "D1"
        with self.assertRaises(bm.InputError):
            bm.run(d)

    def test_verdict_wording_in_any_text_is_refused(self):
        for txt in ("this upfront is market standard", "the royalty is below market", "the milestone is fair value"):
            d = copy.deepcopy(GOOD)
            d["subject"]["note"] = txt
            with self.assertRaises(bm.InputError) as cm:
                bm.run(d)
            self.assertEqual(cm.exception.code, "E_FAIRNESS")

    def test_fairness_refusal_returns_no_range(self):
        d = copy.deepcopy(GOOD)
        d["adopted_valuation"] = "HUMAN ONLY"
        with self.assertRaises(bm.InputError) as cm:
            bm.run(d)
        self.assertEqual(cm.exception.code, "E_FAIRNESS")
        self.assertIn("No range is returned", str(cm.exception))

    def test_plain_note_passes(self):
        d = copy.deepcopy(GOOD)
        d["subject"]["note"] = "FICTIONAL: the subject's terms as drafted"
        self.assertEqual(bm.run(d)["adopted_valuation"], "HUMAN ONLY")


if __name__ == "__main__":
    unittest.main()
