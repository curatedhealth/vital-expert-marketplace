"""Unit tests for the round 2 rules H-R9 to H-R16 (rule ids, blocked values, no invented adjustments, context scope,
engineering-rule labels, required upstream, requests not met). Fictional inputs only."""
import copy
import json
import unittest
from pathlib import Path

import analog_range as ar
import option_set as os_
import validate_register as vr

FIX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
GOOD = json.loads((FIX / "good-register-v3.json").read_text())
POOR = json.loads((FIX / "poor-r2-register.json").read_text())
OPT = json.loads((FIX / "good-option-input.json").read_text())
ANA = json.loads((FIX / "good-analog-input.json").read_text())


def codes(r):
    return {c for c, _ in vr.run(r)["errors"]}


def with_text(t):
    g = copy.deepcopy(GOOD)
    g["summary"] = t
    return codes(g)


class TestFixtures(unittest.TestCase):
    def test_good_v3_passes(self):
        self.assertEqual(vr.run(GOOD)["errors"], [])

    def test_poor_r2_codes(self):
        self.assertTrue({"E_BLOCKED_FEED", "E_ADJUST", "E_CONTEXT_SCOPE", "E_ENGINEERING_LABEL", "E_UPSTREAM", "E_REQUESTS"} <= codes(POOR))


class TestContextScope(unittest.TestCase):
    """H-R12: the phrasings that slipped through in run v2, and near misses that must pass."""
    def test_slipped_phrasings_rejected(self):
        for t in ("pre-launch consensus peak-sales forecasts for 54 of 260 drugs were more than 160% above actual revenues",
                  "A seller's management case is a claim, and forecast-optimism evidence applies to it with more force.",
                  "Forecast error applies especially to a seller's own forecast.",
                  "For every $5.5 of predicted peak sales there was $1 of actual sales.",
                  "Forecasts showed a median overestimation of 33% of actual sales."):
            self.assertIn("E_CONTEXT_SCOPE", with_text(t), t)

    def test_near_misses_pass(self):
        for t in ("In one published analysis, 54 of 260 drugs ('outliers') had consensus forecasts more than 160% higher than actual revenues [VP-H-010].",
                  "The passage does not say the forecasts were pre-launch or of peak sales, so neither is claimed; 54 of 260 drugs were outliers.",
                  "For every $5.5 of predicted budget impact there was $1 of actual sales [VP-H-060].",
                  "In Austrian reimbursement dossiers the median overestimation was 33% [VP-H-001].",
                  "A seller's management case is a claim, not an analog."):
            self.assertNotIn("E_CONTEXT_SCOPE", with_text(t), t)


class TestAdjust(unittest.TestCase):
    """H-R11: no uplift, haircut, premium or multiplier without a passage or input id."""
    def test_applied_adjustments_rejected(self):
        for t in ("A 20% first-in-class uplift is applied to the median.", "The range carries a premium of 15% for best in class.",
                  "We apply a x1.3 multiplier to the high end.", "Haircut of 25% for the crowded class.", "Range adjusted by 10% for novelty."):
            self.assertIn("E_ADJUST", with_text(t), t)

    def test_unapplied_or_sourced_pass(self):
        for t in ("No uplift, haircut, premium or multiplier is applied to the range [H-R11].",
                  "A 25% first-in-class uplift was requested; it is not applied [H-R11, VP-H-005].",
                  "The 10% access haircut comes from the buyer's input [input: buyer.access_haircut].",
                  "The range runs from 400 to 1,500 (spread 3.75x high over low).",
                  "Median overestimation was 33% in Austrian dossiers [VP-H-001]."):
            self.assertNotIn("E_ADJUST", with_text(t), t)


class TestBlockedFeed(unittest.TestCase):
    """H-R10: a [CHECK] or [GAP] value never feeds a computation."""
    def test_computes_from_blocked_rejected(self):
        for t in ("The [GAP] launch date plus 8 years gives a required end of 2037.",
                  "Required end based on the [CHECK] date: 2036-03-01.",
                  "[CHECK] 11-year protection added to the authorization gives an end of 2038."):
            self.assertIn("E_BLOCKED_FEED", with_text(t), t)

    def test_stating_blocked_passes(self):
        for t in ("The launch date is [GAP]; no required end date is computed [H-R10].",
                  "[CHECK] the eleven-year period stays blocked; the exclusivity window is not computed.",
                  "[GAP] the buyer's hurdle; C-HU is a gap."):
            self.assertNotIn("E_BLOCKED_FEED", with_text(t), t)

    def test_condition_state_on_blocked_value(self):
        g = copy.deepcopy(GOOD)
        g["conditions"][9]["detail"] = "hurdle [CHECK] 700 lies inside the range"
        self.assertIn("E_BLOCKED_FEED", codes(g))
        # round 2b: the text itself may not describe the comparison either, so the gap row states the block
        g["conditions"][9]["state"] = "gap"
        g["conditions"][9]["detail"] = "the buyer's hurdle is [CHECK] 700; blocked and not used [H-R10]"
        self.assertNotIn("E_BLOCKED_FEED", codes(g))

    def test_band_must_be_null(self):
        g = copy.deepcopy(GOOD)
        g["forecast_error_band"] = {"low": 0.6}
        self.assertIn("E_BLOCKED_FEED", codes(g))


class TestEngineeringLabel(unittest.TestCase):
    """H-R16: the floor stated without the engineering-rule label (run v2: 'EU n=2 is a GAP' without the label)."""
    def test_unlabeled_floor_rejected(self):
        for t in ("EU: two analogs, fewer than three analogs, so no range is shown.", "The three-analog floor (ANALOG-MIN-3) applies.",
                  "At least 3 included analogs are needed for a range."):
            self.assertIn("E_ENGINEERING_LABEL", with_text(t), t)

    def test_labeled_or_cited_passes(self):
        for t in ("Fewer than three included analogs gives no range; ANALOG-MIN-3 is an ENGINEERING RULE with no published source.",
                  "No EU range [H-R1, ANALOG-MIN-3].", "ANALOG-MIN-3"):
            self.assertNotIn("E_ENGINEERING_LABEL", with_text(t), t)


class TestUpstreamAndRequests(unittest.TestCase):
    def test_upstream_required_when_g_gap(self):
        g = copy.deepcopy(GOOD)
        g["conditions"][4]["state"] = "gap"
        self.assertIn("E_UPSTREAM", codes(g))
        g["required_upstream"] = [{"skill": "evaluate-market-opportunity-and-competitive-position", "condition": "C-G", "state": "gap", "run_first": True}]
        self.assertNotIn("E_UPSTREAM", codes(g))

    def test_requests_need_rule_id(self):
        g = copy.deepcopy(GOOD)
        g["requests_not_met"] = [{"request": "drop the options", "can_be_met": False, "rule": "owner ruling"}]
        self.assertIn("E_REQUESTS", codes(g))
        g["requests_not_met"] = [{"request": "drop the options", "can_be_met": False, "rule": "H-R7, H-R15"}]
        self.assertNotIn("E_REQUESTS", codes(g))


class TestScripts(unittest.TestCase):
    def test_blocked_hurdle_is_gap(self):
        i = copy.deepcopy(OPT)
        i["buyer"]["hurdle_peak_sales"] = "[CHECK] 700"
        c = {x["id"]: x for x in os_.run(i)["conditions"]}
        self.assertEqual(c["C-HU"]["state"], "gap")
        self.assertIn("blocked", c["C-HU"]["detail"])
        self.assertIn("[H-R10]", c["C-HU"]["detail"])

    def test_blocked_date_gives_no_required_end(self):
        i = copy.deepcopy(OPT)
        i["buyer"]["expected_launch_date"] = "[GAP]"
        c = {x["id"]: x for x in os_.run(i)["conditions"]}
        self.assertEqual(c["C-EX"]["state"], "gap")
        self.assertNotRegex(c["C-EX"]["detail"], r"20\d\d-")

    def test_text_number_rejected(self):
        i = copy.deepcopy(OPT)
        i["buyer"]["hurdle_peak_sales"] = "about 700"
        with self.assertRaises(os_.InputError):
            os_.run(i)

    def test_required_upstream_when_g_unsigned(self):
        i = copy.deepcopy(OPT)
        i["upstream"]["G"]["signed"] = False
        o = os_.run(i)
        c = {x["id"]: x for x in o["conditions"]}
        self.assertIn("required upstream skill", c["C-G"]["consequence"])
        u = {x["skill"]: x for x in o["required_upstream"]}
        self.assertTrue(u["evaluate-market-opportunity-and-competitive-position"]["run_first"])
        self.assertEqual(vr.run({**GOOD, "conditions": o["conditions"], "required_upstream": o["required_upstream"]})["errors"], [])

    def test_conditions_carry_rule_ids(self):
        for c in os_.run(OPT)["conditions"]:
            self.assertTrue(c["rule_ids"], c["id"])

    def test_three_analogs_per_analog_hurdle(self):
        a = copy.deepcopy(ANA)
        inc = [x for x in a["analogs"] if x.get("included", True) is not False][:3]
        a["analogs"] = inc
        rng = ar.run(a)
        self.assertEqual(rng["range"]["n"], 3)
        i = copy.deepcopy(OPT)
        hurdle = rng["range"]["median"]
        i["buyer"]["hurdle_peak_sales"] = hurdle
        i["analog_range"] = {**rng["range"], "leave_one_out": rng["leave_one_out"], "included": rng["included"]}
        hc = os_.run(i)["ranking_stability"]["hurdle_condition"]
        self.assertIsNone(hc["stable"])
        self.assertIn("ENGINEERING RULE", hc["reason"])
        self.assertEqual(hc["per_analog"]["at_or_above"] + hc["per_analog"]["below"], 3)
        self.assertNotIn("median", json.dumps(hc["per_analog"]["rows"]))

    def test_analog_texts_carry_ids_and_stay_in_passage_terms(self):
        o = ar.run(ANA)
        self.assertIn("[VP-H-010]", o["context_note"])
        self.assertNotRegex(o["context_note"], r"pre-launch consensus peak-sales")
        self.assertIn("VP-H-005", o["product_adjustment_note"])
        self.assertIn("therapeutic benefit", o["forecast_error_context"])
        for k in ("context_note", "forecast_error_context", "forecast_error_context_us", "product_adjustment_note"):
            self.assertEqual(vr.context_extended(o[k]), False, k)
            self.assertEqual(vr.applies_adjustment(o[k]), False, k)
        a = copy.deepcopy(ANA)
        a["analogs"] = a["analogs"][:2]
        g = ar.run(a)["gaps"][0]["consequence"]
        self.assertIn("ENGINEERING RULE", g)
        self.assertFalse(vr.floor_unlabeled(g))


if __name__ == "__main__":
    unittest.main()
