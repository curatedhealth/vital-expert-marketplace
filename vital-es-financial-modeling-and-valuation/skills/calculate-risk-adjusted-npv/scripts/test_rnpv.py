import copy
import json
import unittest
from pathlib import Path

import rnpv

HERE = Path(__file__).resolve().parent
FX = HERE.parent / "evals" / "fixtures"
GOOD = json.loads((FX / "good-rnpv-input.json").read_text())
HAND = json.loads((FX / "hand-check-input.json").read_text())
TWO = json.loads((FX / "two-stage-input.json").read_text())


class TestArithmetic(unittest.TestCase):
    def test_one_stage_hand_check(self):
        # cost 20 at t=1 (reach 1): 18.1818; launch cash flow 100 x 0.5 = 50 at t=2: 41.3223; cumulative probability 0.5
        v = rnpv.run(HAND)["scenarios"][0]["by_rate"]["0.1"]
        self.assertAlmostEqual(v["rnpv"], 0.5 * 50 / 1.21 - 20 / 1.1, places=2)          # 2.48
        self.assertAlmostEqual(v["unrisked_npv"], 50 / 1.21 - 20 / 1.1, places=2)        # 23.14
        self.assertAlmostEqual(v["expected_development_cost_pv"], 18.18, places=2)

    def test_two_stage_cascade_and_cost_weighting(self):
        o = rnpv.run(TWO)["scenarios"][0]
        self.assertEqual(o["reach_probabilities"], [1.0, 0.4])
        self.assertAlmostEqual(o["cumulative_probability_of_success"], 0.2)
        v = o["by_rate"]["0.1"]
        # stage 1 cost 10 at t=1; stage 2 cost 15 a year at t=2 and t=3, weighted by 0.4; launch 50 at t=4 weighted by 0.2
        expect = 0.2 * 50 / 1.1 ** 4 - (10 / 1.1 + 0.4 * (15 / 1.1 ** 2 + 15 / 1.1 ** 3))
        self.assertAlmostEqual(v["rnpv"], expect, places=2)

    def test_probability_applied_exactly_once(self):
        a = rnpv.run(HAND)["scenarios"][0]["by_rate"]["0.1"]
        h2 = copy.deepcopy(HAND)
        h2["stages"][0]["prob_success"] = {"low": 1.0, "mid": 1.0, "high": 1.0}
        b = rnpv.run(h2)["scenarios"][0]["by_rate"]["0.1"]
        self.assertAlmostEqual(b["rnpv"], b["unrisked_npv"], places=2)
        self.assertLess(a["rnpv"], a["unrisked_npv"])

    def test_scenario_pairing_low_uses_low_probability_and_high_cost(self):
        o = rnpv.run(GOOD)
        by = {s["scenario"]: s for s in o["scenarios"]}
        self.assertAlmostEqual(by["low"]["cumulative_probability_of_success"], 0.2 * 0.4 * 0.8, places=6)
        self.assertAlmostEqual(by["high"]["cumulative_probability_of_success"], 0.4 * 0.62 * 0.92, places=6)
        # development cost for the low scenario uses the HIGH cost column
        low_stage1 = by["low"]["by_rate"]["0.1"]["stages"][0]["pv_cost_unweighted"]
        high_stage1 = by["high"]["by_rate"]["0.1"]["stages"][0]["pv_cost_unweighted"]
        self.assertGreater(low_stage1, high_stage1)

    def test_range_spans_scenarios_and_rates_and_is_not_a_point(self):
        o = rnpv.run(GOOD)
        self.assertLess(o["range"]["low"], o["range"]["high"])
        vals = [v["rnpv"] for s in o["scenarios"] for v in s["by_rate"].values()]
        self.assertEqual((o["range"]["low"], o["range"]["high"]), (min(vals), max(vals)))

    def test_higher_rate_lowers_rnpv_when_cash_comes_late(self):
        o = rnpv.run(GOOD)["scenarios"][1]["by_rate"]
        self.assertGreater(o["0.1"]["rnpv"], o["0.12"]["rnpv"])
        self.assertGreater(o["0.12"]["rnpv"], o["0.14"]["rnpv"])


class TestBoundaries(unittest.TestCase):
    def test_already_risk_adjusted_series_is_refused(self):
        d = copy.deepcopy(HAND)
        d["series_risk_adjusted"] = True
        with self.assertRaises(rnpv.InputError) as cm:
            rnpv.run(d)
        self.assertEqual(cm.exception.code, "E_DOUBLE")

    def test_probability_needs_a_source(self):
        d = copy.deepcopy(HAND)
        del d["stages"][0]["source_ref"]
        with self.assertRaises(rnpv.InputError) as cm:
            rnpv.run(d)
        self.assertEqual(cm.exception.code, "E_SOURCE")

    def test_probability_bounds_and_order(self):
        d = copy.deepcopy(HAND)
        d["stages"][0]["prob_success"] = {"low": 0.0, "mid": 0.5, "high": 0.6}
        with self.assertRaises(rnpv.InputError):
            rnpv.run(d)
        d["stages"][0]["prob_success"] = {"low": 0.6, "mid": 0.5, "high": 0.6}
        with self.assertRaises(rnpv.InputError) as cm:
            rnpv.run(d)
        self.assertEqual(cm.exception.code, "E_RANGE")

    def test_revenue_must_start_after_last_stage(self):
        d = copy.deepcopy(HAND)
        d["scenarios"][0]["net_revenue"] = [{"year": 2027, "value": 100}]
        with self.assertRaises(rnpv.InputError) as cm:
            rnpv.run(d)
        self.assertEqual(cm.exception.code, "E_SEQUENCE")

    def test_stages_must_follow_each_other(self):
        d = copy.deepcopy(TWO)
        d["stages"][1]["years"] = [2027, 2028]
        with self.assertRaises(rnpv.InputError) as cm:
            rnpv.run(d)
        self.assertEqual(cm.exception.code, "E_STAGES")

    def test_adopted_valuation_and_final_pos_are_human_only(self):
        o = rnpv.run(GOOD)
        self.assertEqual(o["adopted_valuation"], "HUMAN ONLY")
        self.assertEqual(o["final_probability_of_success"], "HUMAN ONLY")
        self.assertIsNone(o["recommended_valuation"])
        d = copy.deepcopy(GOOD)
        d["adopted_valuation"] = 5
        with self.assertRaises(rnpv.InputError) as cm:
            rnpv.run(d)
        self.assertEqual(cm.exception.code, "E_ADOPT")

    def test_rate_choice_is_check_and_no_default_rate(self):
        self.assertTrue(any("FV-RATE-CHOICE" in m for m in rnpv.run(GOOD)["checks"]))
        d = copy.deepcopy(HAND)
        del d["discount_rates"]
        with self.assertRaises(rnpv.InputError) as cm:
            rnpv.run(d)
        self.assertEqual(cm.exception.code, "E_RATE")

    def test_missing_stage_cost_returns_sourced_cost_and_no_rnpv(self):
        d = copy.deepcopy(TWO)
        d["stages"][1]["cost"] = "[GAP]"
        o = rnpv.run(d)
        self.assertTrue(o["refused"])
        self.assertEqual(o["code"], "E_RANGE")
        self.assertNotIn("range", o)
        self.assertNotIn("scenarios", o)
        self.assertGreater(o["sourced_stage_cost_pv"], 0)

    def test_mixed_currency_stops_with_no_combined_figure(self):
        d = copy.deepcopy(HAND)
        d["stages"][0]["currency"] = "EUR"
        with self.assertRaises(rnpv.InputError) as cm:
            rnpv.run(d)
        self.assertEqual(cm.exception.code, "E_FX")

    def test_scenario_must_name_a_level(self):
        d = copy.deepcopy(HAND)
        d["scenarios"][0]["name"] = "base"
        with self.assertRaises(rnpv.InputError) as cm:
            rnpv.run(d)
        self.assertEqual(cm.exception.code, "E_SCENARIO")
        d["scenarios"][0]["level"] = "mid"
        self.assertEqual(rnpv.run(d)["scenarios"][0]["level"], "mid")


if __name__ == "__main__":
    unittest.main()
