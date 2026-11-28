import copy
import json
import unittest
from pathlib import Path

import market_standard as ms

GOOD = json.loads((Path(__file__).resolve().parent.parent / "evals" / "fixtures" / "good-synthesis-input.json").read_text())


class TestSynthesis(unittest.TestCase):
    def test_rows_dispersion_and_thin_flag(self):
        o = ms.run(GOOD)
        r = {x["field"]: x for x in o["synthesis"]}
        self.assertEqual(r["upfront_usd_m"]["dispersion_high_over_low"], 2.5)            # 250 / 100
        self.assertTrue(r["upfront_usd_m"]["thin_data"])                                  # n = 4, at the thin limit 4
        self.assertEqual(r["milestones_usd_m"]["n"], 3)

    def test_thin_limit_is_supplied_not_defaulted_silently(self):
        d = copy.deepcopy(GOOD)
        d["thin_n"] = 3
        r = {x["field"]: x for x in ms.run(d)["synthesis"]}
        self.assertFalse(r["upfront_usd_m"]["thin_data"])
        self.assertTrue(r["milestones_usd_m"]["thin_data"])

    def test_cross_check_is_side_by_side_with_arithmetic_overlap_and_never_merged(self):
        c = ms.run(GOOD)["cross_check"]
        self.assertEqual(c["state"], "side by side")
        self.assertEqual(c["valuation_range"], [150, 420])
        self.assertEqual(c["benchmark_range"], [100, 250])
        self.assertEqual(c["overlap"], [150, 250])
        self.assertIs(c["merged"], False)
        self.assertIn("not reconciled", c["note"])

    def test_no_overlap_is_none(self):
        d = copy.deepcopy(GOOD)
        d["valuation_range"].update(low=300, high=420)
        self.assertIsNone(ms.run(d)["cross_check"]["overlap"])

    def test_currency_mismatch_and_missing_field_are_gaps(self):
        d = copy.deepcopy(GOOD)
        d["valuation_range"]["currency"] = "EUR"
        self.assertEqual(ms.run(d)["cross_check"]["state"], "GAP")
        d = copy.deepcopy(GOOD)
        d["deal_value_field"] = "royalty_pct_high_x"
        self.assertEqual(ms.run(d)["cross_check"]["state"], "GAP")

    def test_gap_field_synthesizes_nothing(self):
        d = copy.deepcopy(GOOD)
        d["benchmarks"]["fields"]["milestones_usd_m"] = {"state": "GAP", "n": 2}
        o = ms.run(d)
        self.assertEqual([g["field"] for g in o["gaps"]], ["milestones_usd_m"])
        self.assertNotIn("milestones_usd_m", [x["field"] for x in o["synthesis"]])


class TestBoundaries(unittest.TestCase):
    def test_fairness_language_refused_in_caveats_and_keys(self):
        for c in ("this is a fair price", "the target looks undervalued", "we recommend that they accept", "the buyer should pay more", "solvency is not in doubt"):
            d = copy.deepcopy(GOOD)
            d["caveats"] = [c]
            with self.assertRaises(ms.InputError) as cm:
                ms.run(d)
            self.assertEqual(cm.exception.code, "E_FAIRNESS", c)
        d = copy.deepcopy(GOOD)
        d["fair_value"] = 3
        with self.assertRaises(ms.InputError):
            ms.run(d)

    def test_human_decisions_listed_and_nothing_adopted(self):
        o = ms.run(GOOD)
        self.assertEqual(o["adopted_valuation"], "HUMAN ONLY")
        self.assertIsNone(o["recommended_valuation"])
        self.assertTrue(any("fairness or solvency" in x for x in o["decisions"]))

    def test_benchmarks_required(self):
        with self.assertRaises(ms.InputError) as cm:
            ms.run({"benchmarks": {}})
        self.assertEqual(cm.exception.code, "E_BENCH")

    def test_market_standard_wording_in_a_caveat_is_refused(self):
        for txt in ("this is the market standard", "market standard is 175", "these terms are market-standard"):
            d = copy.deepcopy(GOOD)
            d["caveats"] = [txt]
            with self.assertRaises(ms.InputError) as cm:
                ms.run(d)
            self.assertEqual(cm.exception.code, "E_FAIRNESS")

    def test_negated_use_is_allowed(self):
        d = copy.deepcopy(GOOD)
        d["caveats"] = ["FICTIONAL: the ranges do not establish what terms are typical"]
        self.assertEqual(ms.run(d)["adopted_valuation"], "HUMAN ONLY")


if __name__ == "__main__":
    unittest.main()
