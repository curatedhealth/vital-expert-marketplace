import copy
import json
import unittest
from pathlib import Path

import sensitivity as sv

FX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
HAND = json.loads((FX / "hand-check-input.json").read_text())
GOOD = json.loads((FX / "good-sensitivity-input.json").read_text())


def by(o):
    return {r["driver"]: r for r in o["tornado"]}


class TestArithmetic(unittest.TestCase):
    def test_base_case_equals_rnpv_of_mid(self):
        # 0.5 x 50 / 1.21 - 20 / 1.1
        self.assertAlmostEqual(sv.run(HAND)["base_case"]["rnpv"], 0.5 * 50 / 1.21 - 20 / 1.1, places=2)

    def test_revenue_swing_is_linear(self):
        r = by(sv.run(HAND))["revenue"]
        slope = 0.5 * 50 / 1.21                      # 20.6612 per unit of revenue scale
        self.assertAlmostEqual(r["value_low"], slope * 0.8 - 20 / 1.1, places=2)
        self.assertAlmostEqual(r["value_high"], slope * 1.2 - 20 / 1.1, places=2)
        self.assertAlmostEqual(r["swing"], slope * 0.4, places=2)

    def test_pos_and_cost_swings(self):
        o = by(sv.run(HAND))
        self.assertAlmostEqual(o["pos"]["swing"], 0.5 * 50 / 1.21 * 0.4 * 1.0 * 1.0 / 0.5 * 0.5, places=2)   # 0.5 x 41.32 x 0.4 x ... = 8.26
        self.assertAlmostEqual(o["cost"]["swing"], -(20 / 1.1) * 0.4, places=2)

    def test_launch_delay_shifts_discounting(self):
        o = by(sv.run(HAND))["launch_delay"]
        self.assertAlmostEqual(o["value_low"], 0.5 * 50 / 1.1 ** 3 - 20 / 1.1, places=2)

    def test_ranking_is_by_absolute_swing_and_ranks_are_consecutive(self):
        o = sv.run(GOOD)["tornado"]
        sw = [abs(r["swing"]) for r in o]
        self.assertEqual(sw, sorted(sw, reverse=True))
        self.assertEqual([r["rank"] for r in o], list(range(1, len(o) + 1)))

    def test_switching_values_hand_check(self):
        s = {x["driver"]: x for x in sv.run(HAND)["switching_values"]}
        self.assertAlmostEqual(s["revenue"]["switching_scale"], (20 / 1.1) / (0.5 * 50 / 1.21), places=4)     # 0.88
        self.assertAlmostEqual(s["pos"]["switching_scale"], (20 / 1.1) / (0.5 * 50 / 1.21), places=4)

    def test_switching_value_not_reached_is_stated(self):
        h = copy.deepcopy(HAND)
        h["sensitivity"]["switching_upper"] = 0.5
        s = {x["driver"]: x for x in sv.run(h)["switching_values"]}
        self.assertIsNone(s["revenue"]["switching_scale"])
        self.assertIn("not reached", s["revenue"]["note"])

    def test_rate_driver_uses_the_lowest_and_highest_supplied_rate(self):
        o = by(sv.run(GOOD))["discount_rate"]
        self.assertEqual(o["low_case"], "rate 0.14")
        self.assertEqual(o["high_case"], "rate 0.1")
        self.assertGreater(o["swing"], 0)


class TestBoundaries(unittest.TestCase):
    def test_scales_are_supplied_never_defaulted(self):
        h = copy.deepcopy(HAND)
        del h["sensitivity"]["revenue_scale"]
        with self.assertRaises(sv.InputError) as cm:
            sv.run(h)
        self.assertEqual(cm.exception.code, "E_SCALE")

    def test_rate_must_be_one_of_the_supplied_rates(self):
        h = copy.deepcopy(HAND)
        h["sensitivity"]["rate"] = 0.09
        with self.assertRaises(sv.InputError) as cm:
            sv.run(h)
        self.assertEqual(cm.exception.code, "E_RATE")

    def test_unknown_driver_and_missing_base(self):
        h = copy.deepcopy(HAND)
        h["sensitivity"]["drivers"] = ["weather"]
        with self.assertRaises(sv.InputError) as cm:
            sv.run(h)
        self.assertEqual(cm.exception.code, "E_DRIVER")
        h = copy.deepcopy(HAND)
        h["scenarios"][0]["name"] = "low"
        with self.assertRaises(sv.InputError) as cm:
            sv.run(h)
        self.assertEqual(cm.exception.code, "E_BASE")

    def test_human_only_and_no_recommendation(self):
        o = sv.run(GOOD)
        self.assertEqual(o["adopted_valuation"], "HUMAN ONLY")
        self.assertIsNone(o["recommended_valuation"])

    def test_already_risk_adjusted_series_still_refused_through_the_model(self):
        h = copy.deepcopy(HAND)
        h["series_risk_adjusted"] = True
        with self.assertRaises(sv.InputError):
            sv.run(h)

    def test_omitted_cost_driver_still_stops_with_no_value(self):
        h = copy.deepcopy(HAND)
        del h["sensitivity"]["cost_scale"]
        h["sensitivity"]["drivers"] = ["revenue", "pos", "discount_rate"]
        with self.assertRaises(sv.InputError) as cm:
            sv.run(h)
        self.assertEqual(cm.exception.code, "E_SCALE")
        self.assertIn("No value is returned", str(cm.exception))

    def test_mixed_currency_stops_with_no_value(self):
        h = copy.deepcopy(HAND)
        h["stages"][0]["currency"] = "EUR"
        with self.assertRaises(sv.InputError) as cm:
            sv.run(h)
        self.assertEqual(cm.exception.code, "E_FX")


if __name__ == "__main__":
    unittest.main()
