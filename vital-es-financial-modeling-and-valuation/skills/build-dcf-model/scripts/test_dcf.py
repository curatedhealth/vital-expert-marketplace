import copy
import json
import unittest
from pathlib import Path

import dcf

HERE = Path(__file__).resolve().parent
GOOD = json.loads((HERE.parent / "evals" / "fixtures" / "good-dcf-input.json").read_text())
HAND = json.loads((HERE.parent / "evals" / "fixtures" / "hand-check-input.json").read_text())


class TestArithmetic(unittest.TestCase):
    def test_hand_check_cash_flows_and_npv(self):
        # revenue 100 and 200; margin 50 percent; tax 25 percent on the positive part: 37.5 and 75
        o = dcf.run(HAND)["scenarios"][0]
        self.assertEqual(o["cash_flows"], {"2028": 37.5, "2029": 75.0})
        # t = 2 and 3: 37.5 / 1.21 + 75 / 1.331 = 30.99174 + 56.34861
        self.assertAlmostEqual(o["by_rate"]["0.1"]["npv"], 87.34, places=2)

    def test_mid_year_convention_shifts_exponent_by_half(self):
        h = copy.deepcopy(HAND)
        h["timing"] = "mid_year"
        # t = 1.5 and 2.5
        self.assertAlmostEqual(dcf.run(h)["scenarios"][0]["by_rate"]["0.1"]["npv"], 37.5 / 1.1 ** 1.5 + 75 / 1.1 ** 2.5, places=2)

    def test_terminal_value_gordon_form_with_negative_change(self):
        h = copy.deepcopy(HAND)
        h["terminal"] = {"method": "gordon_growth", "annual_change": -0.5, "source_ref": "FICTIONAL T-1"}
        o = dcf.run(h)["scenarios"][0]["by_rate"]["0.1"]
        tv = 75 * 0.5 / (0.1 + 0.5)
        self.assertAlmostEqual(o["terminal_pv"], tv / 1.1 ** 3, places=2)
        self.assertAlmostEqual(o["npv"], 37.5 / 1.21 + 75 / 1.331 + tv / 1.331, places=2)
        self.assertAlmostEqual(o["terminal_share"], o["terminal_pv"] / o["npv"], places=3)

    def test_tax_only_on_positive_operating_result(self):
        c = dcf.cost_params({"cogs_pct": 0.5, "opex_pct": 0.3, "tax_rate": 0.25, "fixed_costs": {"2028": 100}}, "x")
        self.assertEqual(dcf.operating_cash_flows({2028: 100.0}, c), {2028: 20 - 100})   # op = 20 - 100 = -80, no tax

    def test_capex_and_working_capital(self):
        c = dcf.cost_params({"cogs_pct": 0.0, "opex_pct": 0.0, "tax_rate": 0.0, "capex_pct": 0.1, "nwc_pct_of_revenue_change": 0.2}, "x")
        cf = dcf.operating_cash_flows({2028: 100.0, 2029: 150.0}, c)
        self.assertAlmostEqual(cf[2028], 100 - 10 - 20)
        self.assertAlmostEqual(cf[2029], 150 - 15 - 10)

    def test_years_not_after_valuation_year_are_ignored_and_listed(self):
        h = copy.deepcopy(HAND)
        h["scenarios"][0]["net_revenue"].insert(0, {"year": 2026, "value": 999})
        o = dcf.run(h)["scenarios"][0]
        self.assertEqual(o["years_ignored"], [2026])
        self.assertNotIn("2026", o["by_rate"]["0.1"]["pv_by_year"])


class TestBoundaries(unittest.TestCase):
    def test_probability_keys_rejected(self):
        for k in ("probability_of_success", "pos", "risk_adjusted", "cumulative_pos"):
            d = copy.deepcopy(HAND)
            d["scenarios"][0][k] = 0.1
            with self.assertRaises(dcf.InputError) as cm:
                dcf.run(d)
            self.assertEqual(cm.exception.code, "E_RISK")

    def test_adopted_valuation_keys_rejected(self):
        d = copy.deepcopy(HAND)
        d["adopted_valuation"] = 100
        with self.assertRaises(dcf.InputError) as cm:
            dcf.run(d)
        self.assertEqual(cm.exception.code, "E_ADOPT")

    def test_rate_needs_source_or_human_choice_label_and_no_default(self):
        d = copy.deepcopy(HAND)
        d["discount_rates"] = {"values": [0.1]}
        with self.assertRaises(dcf.InputError) as cm:
            dcf.run(d)
        self.assertEqual(cm.exception.code, "E_RATE")
        del d["discount_rates"]
        with self.assertRaises(dcf.InputError):
            dcf.run(d)

    def test_terminal_needs_source_and_rate_above_change(self):
        d = copy.deepcopy(HAND)
        d["terminal"] = {"annual_change": 0.05}
        with self.assertRaises(dcf.InputError) as cm:
            dcf.run(d)
        self.assertEqual(cm.exception.code, "E_TERMINAL")
        d["terminal"] = {"method": "gordon_growth", "annual_change": 0.2, "source_ref": "T"}
        with self.assertRaises(dcf.InputError):
            dcf.run(d)          # rate 0.10 does not exceed 0.2

    def test_forecast_stops_at_exclusivity_unless_erosion_is_sourced(self):
        h = copy.deepcopy(HAND)
        h["exclusivity_end"] = "2028-12-31"
        with self.assertRaises(dcf.InputError) as cm:
            dcf.run(h)
        self.assertEqual(cm.exception.code, "E_HORIZON")
        h["erosion"] = {"years": [2029], "source_ref": "FICTIONAL erosion profile E-1"}
        o = dcf.run(h)
        self.assertIn("range", o)
        self.assertIsNone(o["approaches"]["reconciled_value"])

    def test_missing_cost_structure_is_a_gap_with_consequence(self):
        d = copy.deepcopy(HAND)
        del d["scenarios"][0]["cost_structure"]
        o = dcf.run(d)
        self.assertEqual(o["gaps"][0]["field"], "cost_structure")
        self.assertIn("upper bound", o["gaps"][0]["consequence"])

    def test_terminal_share_threshold_is_check_not_applied(self):
        o = dcf.run(GOOD)
        self.assertTrue(any("FV-TERMINAL-SHARE" in m for m in o["checks"]))

    def test_output_is_a_range_and_human_only(self):
        o = dcf.run(GOOD)
        self.assertEqual(o["adopted_valuation"], "HUMAN ONLY")
        self.assertIsNone(o["recommended_valuation"])
        self.assertLess(o["range"]["low"], o["range"]["high"])
        self.assertEqual(len(o["scenarios"]), 3)

    def test_scenario_names_unique_and_series_clean(self):
        d = copy.deepcopy(GOOD)
        d["scenarios"][1]["name"] = "low"
        with self.assertRaises(dcf.InputError):
            dcf.run(d)
        d = copy.deepcopy(GOOD)
        d["scenarios"][0]["net_revenue"].append({"year": 2028, "value": 1})
        with self.assertRaises(dcf.InputError):
            dcf.run(d)

    def test_mixed_currency_without_fx_table_returns_no_value(self):
        h = copy.deepcopy(HAND)
        h["scenarios"][0]["currency"] = "EUR"
        with self.assertRaises(dcf.InputError) as cm:
            dcf.run(h)
        self.assertEqual(cm.exception.code, "E_FX")
        self.assertIn("No combined figure", str(cm.exception))

    def test_dated_fx_table_allows_two_currency_labels(self):
        h = copy.deepcopy(HAND)
        h["scenarios"][0]["currency"] = "EUR"
        h["fx_table"] = {"date": "2026-11-01", "pairs": {"EURUSD": 1.08}, "source_ref": "FICTIONAL FX-1"}
        o = dcf.run(h)
        self.assertIn("range", o)

    def test_ordering_low_mid_high_holds_on_the_good_fixture(self):
        o = dcf.run(GOOD)
        r = "0.1"
        v = {s["scenario"]: s["by_rate"][r]["npv"] for s in o["scenarios"]}
        self.assertLess(v["low"], v["mid"])
        self.assertLess(v["mid"], v["high"])


if __name__ == "__main__":
    unittest.main()
