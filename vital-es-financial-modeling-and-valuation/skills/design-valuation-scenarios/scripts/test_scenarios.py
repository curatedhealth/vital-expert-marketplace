import copy
import json
import unittest
from pathlib import Path

import scenarios as sc

GOOD = json.loads((Path(__file__).resolve().parent.parent / "evals" / "fixtures" / "good-scenario-input.json").read_text())


def tbl(o):
    return {r["scenario"]: r for r in o["scenario_table"]}


class TestPairing(unittest.TestCase):
    def test_low_takes_adverse_ends(self):
        t = tbl(sc.run(GOOD))
        self.assertEqual(t["low"]["values"]["peak_net_revenue"], 300)          # higher is better: low end
        self.assertEqual(t["low"]["values"]["development_cost"], 120)          # lower is better: high end is adverse
        self.assertEqual(t["low"]["values"]["discount_rate"], 0.14)
        self.assertEqual(t["low"]["values"]["launch_delay_years"], 2)

    def test_high_takes_favorable_ends_and_mid_the_middle(self):
        t = tbl(sc.run(GOOD))
        self.assertEqual(t["high"]["values"]["peak_net_revenue"], 980)
        self.assertEqual(t["high"]["values"]["development_cost"], 100)
        self.assertEqual(t["high"]["values"]["discount_rate"], 0.10)
        self.assertEqual(t["mid"]["values"]["probability_of_success"], 0.136)

    def test_coverage_gap_for_missing_required_driver(self):
        g = sc.run(GOOD)["gaps"]
        self.assertEqual([x["driver"] for x in g], ["terminal_change"])
        self.assertIn("not filled", g[0]["consequence"])

    def test_named_scenarios_list_drivers_not_set(self):
        n = {x["scenario"]: x for x in sc.run(GOOD)["named_scenarios"]}
        self.assertIn("discount_rate", n["as planned"]["drivers_not_set"])
        self.assertEqual(n["competitor launches first"]["values"]["peak_net_revenue"], 300)


class TestBoundaries(unittest.TestCase):
    def test_weights_sum_and_all_or_none(self):
        o = sc.run(GOOD)
        self.assertEqual(o["weights"]["sum"], 1.0)
        d = copy.deepcopy(GOOD)
        d["named_scenarios"][0]["weight"] = 0.9
        with self.assertRaises(sc.InputError) as cm:
            sc.run(d)
        self.assertEqual(cm.exception.code, "E_WEIGHT")
        d = copy.deepcopy(GOOD)
        del d["named_scenarios"][1]["weight"]
        with self.assertRaises(sc.InputError):
            sc.run(d)
        d = copy.deepcopy(GOOD)
        for s in d["named_scenarios"]:
            s.pop("weight")
        o = sc.run(d)
        self.assertFalse(o["weights"]["supplied"])
        self.assertIsNone(o["weights"]["sum"])

    def test_no_expected_value_is_computed(self):
        self.assertNotIn("expected_value", json.dumps(sc.run(GOOD)))

    def test_driver_needs_source_or_labelled_team_assumption_with_owner(self):
        d = copy.deepcopy(GOOD)
        d["drivers"][0].pop("source_ref")
        with self.assertRaises(sc.InputError) as cm:
            sc.run(d)
        self.assertEqual(cm.exception.code, "E_SOURCE")
        d["drivers"][0].update(label="TEAM ASSUMPTION")
        with self.assertRaises(sc.InputError):
            sc.run(d)                      # no owner
        d["drivers"][0].update(owner="FICTIONAL R. Castellane")
        sc.run(d)

    def test_range_order_direction_and_unknowns(self):
        d = copy.deepcopy(GOOD)
        d["drivers"][0].update(low=700)
        with self.assertRaises(sc.InputError) as cm:
            sc.run(d)
        self.assertEqual(cm.exception.code, "E_RANGE")
        d = copy.deepcopy(GOOD)
        d["drivers"][0]["direction"] = "bigger"
        with self.assertRaises(sc.InputError) as cm:
            sc.run(d)
        self.assertEqual(cm.exception.code, "E_DIRECTION")
        d = copy.deepcopy(GOOD)
        d["named_scenarios"][0]["settings"]["weather"] = "low"
        with self.assertRaises(sc.InputError) as cm:
            sc.run(d)
        self.assertEqual(cm.exception.code, "E_UNKNOWN_DRIVER")
        d = copy.deepcopy(GOOD)
        d["drivers"].append(copy.deepcopy(d["drivers"][0]))
        with self.assertRaises(sc.InputError):
            sc.run(d)

    def test_human_only(self):
        self.assertEqual(sc.run(GOOD)["adopted_valuation"], "HUMAN ONLY")


if __name__ == "__main__":
    unittest.main()
