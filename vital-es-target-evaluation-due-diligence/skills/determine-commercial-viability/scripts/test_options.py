import copy
import json
import unittest
from pathlib import Path

import option_set as os_

HERE = Path(__file__).resolve().parent
GOOD = json.loads((HERE.parent / "evals" / "fixtures" / "good-option-input.json").read_text())


def out(d):
    return os_.run(d)


def st(o):
    return {c["id"]: c["state"] for c in o["conditions"]}


class TestRevenueCondition(unittest.TestCase):
    def test_absent_block_leaves_conditions_unchanged(self):
        self.assertNotIn("C-RV", st(out(GOOD)))

    def test_signed_register_with_computed_country_is_met(self):
        g = copy.deepcopy(GOOD)
        g["revenue_inputs"] = {"signed": True, "countries": [{"country": "US", "state": "computed"}]}
        self.assertEqual(st(out(g))["C-RV"], "met")

    def test_unsigned_or_gap_register_is_gap_never_not_met(self):
        for r in ({"signed": False, "countries": [{"state": "computed"}]}, {"signed": True, "countries": [{"state": "GAP"}]}, {}):
            g = copy.deepcopy(GOOD)
            g["revenue_inputs"] = r
            o = out(g)
            self.assertEqual(st(o)["C-RV"], "gap")
            self.assertIn("consequence", [c for c in o["conditions"] if c["id"] == "C-RV"][0])


class TestConditions(unittest.TestCase):
    def test_good_fixture_states(self):
        s = st(out(GOOD))
        self.assertEqual(s, {"C-A": "met", "C-F": "met", "C-B": "met", "C-D": "met", "C-G": "met", "C-CL": "not met", "C-DF": "not met",
                             "C-EX": "straddles", "C-AN": "met", "C-HU": "straddles", "C-MA": "gap"})
        self.assertEqual(out(GOOD)["counts"], {"met": 6, "not met": 2, "straddles": 2, "gap": 1})

    def test_unsigned_or_missing_upstream_is_gap_never_not_met(self):
        for k, key in (("A", "signed"), ("F", "signed"), ("B", "available"), ("D", "available"), ("G", "signed")):
            g = copy.deepcopy(GOOD)
            g["upstream"][k][key] = False
            self.assertEqual(st(out(g))["C-" + k], "gap", k)
        g = copy.deepcopy(GOOD)
        del g["upstream"]["A"]
        self.assertEqual(st(out(g))["C-A"], "gap")

    def test_class_condition(self):
        g = copy.deepcopy(GOOD)
        g["upstream"]["F"]["class_flags_addressed"] = True
        self.assertEqual(st(out(g))["C-CL"], "met")
        g["upstream"]["F"]["class_flags"] = 0
        g["upstream"]["F"]["class_flags_addressed"] = False
        self.assertEqual(st(out(g))["C-CL"], "met")
        g["upstream"]["F"]["class_flags"] = None
        self.assertEqual(st(out(g))["C-CL"], "gap")

    def test_differentiation_threshold_boundary(self):
        g = copy.deepcopy(GOOD)
        g["upstream"]["G"]["supported_claims"] = 2
        self.assertEqual(st(out(g))["C-DF"], "met")
        g["buyer"]["min_supported_differentiation_claims"] = None
        self.assertEqual(st(out(g))["C-DF"], "gap")


class TestExclusivity(unittest.TestCase):
    def ex(self, comp, allp, launch="2029-06-30", years=8):
        g = copy.deepcopy(GOOD)
        g["upstream"]["C"] = {"effective_end_all": allp, "effective_end_composition": comp}
        g["buyer"]["expected_launch_date"] = launch
        g["buyer"]["required_exclusivity_years_after_launch"] = years
        return st(out(g))["C-EX"]

    def test_met_straddles_not_met(self):
        self.assertEqual(self.ex("2037-06-30", "2038-01-01"), "met")  # equal to the required end 2037-06-30
        self.assertEqual(self.ex("2037-06-29", "2037-06-30"), "straddles")
        self.assertEqual(self.ex("2036-01-01", "2037-06-29"), "not met")

    def test_leap_day_launch_clamps(self):
        self.assertEqual(os_.add_years(os_.dt.date(2028, 2, 29), 1).isoformat(), "2029-02-28")

    def test_missing_inputs_are_gap(self):
        g = copy.deepcopy(GOOD)
        g["buyer"]["expected_launch_date"] = None
        self.assertEqual(st(out(g))["C-EX"], "gap")
        g = copy.deepcopy(GOOD)
        g["upstream"]["C"]["effective_end_all"] = None
        self.assertEqual(st(out(g))["C-EX"], "gap")

    def test_bad_date_rejected(self):
        g = copy.deepcopy(GOOD)
        g["buyer"]["expected_launch_date"] = "June 2029"
        with self.assertRaises(os_.InputError):
            out(g)


class TestHurdle(unittest.TestCase):
    def hu(self, hurdle, low=400, high=1500, n=4):
        g = copy.deepcopy(GOOD)
        g["buyer"]["hurdle_peak_sales"] = hurdle
        g["analog_range"] = {"low": low, "median": 775, "high": high, "n": n}
        return st(out(g))["C-HU"]

    def test_boundaries(self):
        self.assertEqual(self.hu(400), "met")
        self.assertEqual(self.hu(401), "straddles")
        self.assertEqual(self.hu(1500), "straddles")
        self.assertEqual(self.hu(1501), "not met")

    def test_no_hurdle_or_no_range_is_gap(self):
        self.assertEqual(self.hu(None), "gap")
        g = copy.deepcopy(GOOD)
        g["analog_range"] = None
        s = st(out(g))
        self.assertEqual((s["C-AN"], s["C-HU"]), ("gap", "gap"))
        self.assertEqual(self.hu(700, n=2), "gap")


class TestAccess(unittest.TestCase):
    def test_draft_pack_is_gap_with_consequence(self):
        c = {x["id"]: x for x in out(GOOD)["conditions"]}["C-MA"]
        self.assertEqual(c["state"], "gap")
        self.assertIn("may be overstated", c["consequence"])

    def test_released_pack_with_records_is_met(self):
        g = copy.deepcopy(GOOD)
        g["access_inputs"] = {"pack_release_state": "Released", "records": [{"market": "US"}]}
        self.assertEqual(st(out(g))["C-MA"], "met")

    def test_released_without_records_is_gap(self):
        g = copy.deepcopy(GOOD)
        g["access_inputs"] = {"pack_release_state": "Released", "records": []}
        self.assertEqual(st(out(g))["C-MA"], "gap")

    def test_missing_access_block_is_gap(self):
        g = copy.deepcopy(GOOD)
        del g["access_inputs"]
        self.assertEqual(st(out(g))["C-MA"], "gap")


class TestOptions(unittest.TestCase):
    def test_three_options_none_recommended(self):
        o = out(GOOD)
        self.assertEqual([x["option"] for x in o["options"]], ["GO", "CONDITIONAL GO", "NO-GO"])
        self.assertIsNone(o["recommended_option"])
        self.assertEqual(o["commercial_decision"], "HUMAN ONLY")
        self.assertIn("none is ranked", o["note"])

    def test_go_lists_every_condition(self):
        go = out(GOOD)["options"][0]
        self.assertEqual(len(go["conditions_that_would_have_to_hold"]), 11)
        self.assertEqual(set(go["evidence_for"]), {"C-A", "C-F", "C-B", "C-D", "C-G", "C-AN"})
        self.assertEqual(set(go["evidence_against"]), {"C-CL", "C-DF", "C-EX", "C-HU"})

    def test_conditional_go_splits_precedent_from_ending(self):
        cg = out(GOOD)["options"][1]
        self.assertEqual({c["id"] for c in cg["conditions_precedent"]}, {"C-EX", "C-HU", "C-MA"})
        self.assertEqual({c["id"] for c in cg["conditions_that_would_end_it"]}, {"C-CL", "C-DF"})

    def test_no_go_shows_only_not_met_as_present(self):
        ng = out(GOOD)["options"][2]
        self.assertEqual({c["id"] for c in ng["conditions_present"]}, {"C-CL", "C-DF"})
        self.assertEqual({c["id"] for c in ng["what_would_change_the_call"]}, {"C-EX", "C-HU", "C-MA"})

    def test_all_met_leaves_nothing_to_change(self):
        g = copy.deepcopy(GOOD)
        g["upstream"]["F"]["class_flags_addressed"] = True
        g["upstream"]["G"]["supported_claims"] = 3
        g["upstream"]["C"]["effective_end_composition"] = "2040-01-01"
        g["buyer"]["hurdle_peak_sales"] = 300
        g["access_inputs"] = {"pack_release_state": "Released", "records": [{"market": "US"}]}
        o = out(g)
        self.assertEqual(o["counts"], {"met": 11, "not met": 0, "straddles": 0, "gap": 0})
        self.assertEqual(o["options"][0]["what_would_change_the_call"], [])
        self.assertIsNone(o["recommended_option"])

    def test_every_open_item_names_an_owner_skill(self):
        for c in out(GOOD)["options"][0]["what_would_change_the_call"]:
            self.assertTrue(c["owner"])

    def test_asset_required_and_cli(self):
        with self.assertRaises(os_.InputError):
            os_.run({})
        self.assertEqual(os_.main(["x", str(HERE.parent / "evals" / "fixtures" / "good-option-input.json")]), 0)


class TestRecommendedFalseAndStability(unittest.TestCase):
    def test_every_option_carries_recommended_false(self):
        for g in (GOOD, {"asset": {"name": "FICTIONAL X"}}):
            o = out(copy.deepcopy(g))
            self.assertEqual([x["recommended"] for x in o["options"]], [False, False, False])
            self.assertIsNone(o["recommended_option"])

    def test_options_never_ranked(self):
        rs = out(GOOD)["ranking_stability"]
        self.assertIs(rs["options_ranked"], False)
        self.assertNotIn("rank", json.dumps([x.keys() for x in out(GOOD)["options"]], default=list))

    def test_hurdle_stability_without_loo_is_not_claimed(self):
        hc = out(GOOD)["ranking_stability"]["hurdle_condition"]
        self.assertIsNone(hc["stable"])
        self.assertIn("leave-one-out", hc["reason"])

    def test_hurdle_stability_with_loo(self):
        g = copy.deepcopy(GOOD)
        g["analog_range"]["leave_one_out"] = [{"without": "A1", "low": 600, "high": 1500}, {"without": "A4", "low": 400, "high": 900}]
        hc = out(g)["ranking_stability"]["hurdle_condition"]
        self.assertEqual(hc["state"], "straddles")
        self.assertTrue(hc["stable"])
        g["buyer"]["hurdle_peak_sales"] = 1000
        hc = out(g)["ranking_stability"]["hurdle_condition"]
        self.assertEqual([r["state"] for r in hc["leave_one_out"]], ["straddles", "not met"])
        self.assertFalse(hc["stable"])

    def test_hurdle_stability_gap_when_no_hurdle(self):
        g = copy.deepcopy(GOOD)
        g["buyer"]["hurdle_peak_sales"] = None
        self.assertIsNone(out(g)["ranking_stability"]["hurdle_condition"]["stable"])

    def test_decisions_needed_name_who_decides(self):
        d = out(GOOD)["decisions_needed"]
        self.assertEqual(d[0]["decision"], "The commercial decision: GO, CONDITIONAL GO or NO-GO")
        self.assertTrue(all(x["who_decides"] for x in d))
        self.assertTrue(all(x["name"] == "[GAP] not named" for x in d))
        self.assertTrue(any("patents count" in x["decision"] for x in d))
        g = copy.deepcopy(GOOD)
        g["buyer"]["named_deciders"] = {"decision_owner": "FICTIONAL R. Lane", "ip_reviewer": "FICTIONAL K. Moss"}
        g["buyer"]["hurdle_peak_sales"] = None
        d = out(g)["decisions_needed"]
        self.assertEqual(d[0]["name"], "FICTIONAL R. Lane")
        self.assertTrue(any("missing thresholds" in x["decision"] for x in d))
        self.assertTrue(any(x["name"] == "FICTIONAL K. Moss" for x in d))


if __name__ == "__main__":
    unittest.main()
