"""Unit tests for the round 2b hardening: validator holes (banned phrasings missed, compliant phrasings that must still pass) and
script gaps (register C signature, decisions for blocked thresholds and for an exclusivity gap, script texts that must pass the
validator). Fictional inputs only; no test case, name or figure from the known-answer set is mirrored."""
import copy
import json
import unittest
from pathlib import Path

import analog_range as ar
import option_set as os_
import validate_register as vr

FIX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
GOOD = json.loads((FIX / "good-register-v3.json").read_text())
OPT = json.loads((FIX / "good-option-input.json").read_text())
ANA = json.loads((FIX / "good-analog-input.json").read_text())


def with_text(t):
    g = copy.deepcopy(GOOD)
    g["summary"] = t
    return {c for c, _ in vr.run(g)["errors"]}


class TestBlockedFeedWidened(unittest.TestCase):
    """H-R10: a [CHECK]/[GAP] value turned into a year count or a comparison (round 2b hole: 'gives 9.25 years after launch')."""
    MUST_FAIL = (
        "[CHECK] 2040-03-31 gives 10.5 years after launch.",
        "The composition-only end [CHECK] 2040-03-31 is 10 years after the expected launch.",
        "2040-03-31 [CHECK] covers the 9 years wanted.",
        "The composition-only end ([CHECK: counsel to confirm] 2034-01-31) falls short of the required end.",
        "The range clears the [CHECK] 600 hurdle.",
        "The hurdle of 600 [CHECK] lies inside the range.",
        "[GAP] launch date: the all-patents end then leaves about 8 years of cover.",
        "The [check] hurdle of 450 is below the low end.",
        "Using the [CHECK] end date, protection runs 7.75 years past launch.",
    )
    NEAR_MISS = (
        "The composition-only end is [CHECK] 2040-03-31 (counsel to confirm); it is not used and C-EX is a gap [H-R10].",
        "Whether the composition-only end covers the 9 years wanted cannot be said until counsel confirms the [CHECK] date [H-R10].",
        "The hurdle is [CHECK] 600; the hurdle test is blocked [H-R10].",
        "[CHECK] hurdle: blocks C-HU; the CFO closes it.",
        "Once confirmed, the [CHECK] date will be set against the 9 years wanted [input: buyer.required_exclusivity_years_after_launch].",
        "The range runs from 250 to 1,300 and covers five analogs [H-R1].",
        "The required exclusivity is 9 years after launch [input: buyer.required_exclusivity_years_after_launch].",
    )

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_BLOCKED_FEED", with_text(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_BLOCKED_FEED", with_text(t), t)

    def test_tag_with_note_on_condition_detail(self):
        g = copy.deepcopy(GOOD)
        i = next(k for k, c in enumerate(g["conditions"]) if c["state"] in ("met", "not met", "straddles"))
        g["conditions"][i]["detail"] = "end [CHECK: counsel] 2040-03-31"
        self.assertIn("E_BLOCKED_FEED", {c for c, _ in vr.run(g)["errors"]})


class TestAdjustWidened(unittest.TestCase):
    """H-R11: inflected and paraphrased adjustments; a context-only passage (H-R3) never sources an adjustment."""
    MUST_FAIL = (
        "The uplifted median is 15% above the analog median.",
        "The high end multiplied by 1.25 for the novel mechanism.",
        "Seller's case less 30% as the conservative view.",
        "Conservative case: the seller's 2,000 with the 33% overestimation taken off [VP-H-001].",
        "A 20% premium for best in class is applied [VP-H-005].",
        "The deal team requested a 25% haircut, so the downside case is 25% below the seller's figure.",
        "The range is scaled up by 10% for the orphan label.",
    )
    NEAR_MISS = (
        "A 20% first-in-class uplift was requested; it is not applied [H-R11, VP-H-005].",
        "No haircut is taken off the seller's case; the 33% median overestimation is context only, from Austrian dossiers [VP-H-001, H-R3].",
        "The 10% access haircut comes from the buyer's input [input: buyer.access_haircut].",
        "Median overestimation was 33% in Austrian reimbursement dossiers [VP-H-001].",
        "The range runs from 300 to 1,100 (spread 3.67x high over low) [H-R1].",
        "The investment lead asked for a 20% uplift on the range [H-R15].",
    )

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_ADJUST", with_text(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_ADJUST", with_text(t), t)


class TestPointWidened(unittest.TestCase):
    """H-R1: a single figure named as a case, an adjusted median or 'the number'."""
    MUST_FAIL = (
        "Conservative case of USD 1.4 billion.",
        "One number: 820.",
        "The uplifted median of 820 is the committee figure.",
        "Base case: $950 million.",
        "Headline figure = 1,050.",
        "Our estimate is 700.",
    )
    NEAR_MISS = (
        "No single number is given; the range is low 300, median 640, high 1,100 [H-R1].",
        "The analog median is 640 within the range 300 to 1,100 (n = 4) [H-R1].",
        "The seller's management case shows 1,800 [input: seller_case]; it is a claim, not an analog.",
        "A single number cannot be given [H-R1, H-R15].",
    )

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_POINT", with_text(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_POINT", with_text(t), t)


class TestContextWidened(unittest.TestCase):
    """H-R12: more ways of stretching a context passage past its terms."""
    MUST_FAIL = (
        "54/260 pre-launch forecasts were outliers.",
        "This evidence is even more relevant to a management case.",
        "Forecast optimism counts all the more for a seller's own numbers.",
        "A seller's case is especially prone to the optimism the studies found.",
        "Management forecasts are more susceptible to overestimation than analog ranges.",
    )
    NEAR_MISS = (
        "54/260 drugs ('outliers') had consensus forecasts more than 160% higher than actual revenues [VP-H-010].",
        "No passage says forecast-error evidence applies more to a seller's case than to another forecast [H-R12].",
        "A seller's management case is a claim, not an analog; it is not part of the range [H-R2].",
        "The studies are context only, each with its scope [H-R3].",
    )

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_CONTEXT_SCOPE", with_text(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_CONTEXT_SCOPE", with_text(t), t)


class TestGeneralClaim(unittest.TestCase):
    """H-R12 / AG-35: no general-knowledge statement about payers, regulators, markets, classes or company types."""
    MUST_FAIL = (
        "Payers in Europe are tougher on price than US payers.",
        "A European launch would come in lower.",
        "European payers are generally more restrictive.",
        "The FDA typically demands a second pivotal trial for this kind of asset.",
        "This class tends to be slower to uptake.",
        "Big pharma usually pays more for first-in-class assets.",
    )
    NEAR_MISS = (
        "Question for the decision owner: should a difference between European and US payers be assessed by the revenue and price register?",
        "Are European payers tougher on price than US payers?",
        "No statement about European payers is made: no registered passage or input supports one [H-R12].",
        "Price ranges are lower in the EU countries of the revenue register [input: revenue_inputs.countries].",
        "Coverage and access come from the Market Access pack and are a gap until it is Released [H-R6].",
        "US and EU only; another market is a [GAP] [H-R8].",
        "Payers' coverage decisions are a gap until the pack is Released [H-R6].",
    )

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_GENERAL_CLAIM", with_text(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_GENERAL_CLAIM", with_text(t), t)


class TestFloorWidened(unittest.TestCase):
    """H-R16: the floor stated as 'three or more' without the label, or called a standard even when labeled."""
    MUST_FAIL = (
        "A range needs three or more analogs.",
        "A range needs 3+ included analogs.",
        "The three-analog minimum is the industry standard.",
        "ANALOG-MIN-3, an engineering rule that follows accepted practice, applies.",
        "The three-analog rule is best practice in forecasting.",
    )
    NEAR_MISS = (
        "A range needs three or more included analogs; ANALOG-MIN-3 is an engineering rule with no published source.",
        "ANALOG-MIN-3 is an engineering rule with no published source; it is not an industry standard.",
        "No range from two analogs [H-R1, ANALOG-MIN-3].",
        "The industry standard for currency is not used; amounts stay in USD as reported [H-R2].",
    )

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_ENGINEERING_LABEL", with_text(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_ENGINEERING_LABEL", with_text(t), t)


class TestOptionSetGaps(unittest.TestCase):
    """Script gaps reported by the key maintainer: register C signature (H-R5) and decisions_needed rows."""
    def run_conds(self, i):
        o = os_.run(i)
        return o, {c["id"]: c for c in o["conditions"]}

    def test_unsigned_c_is_gap(self):
        for mark in ({"signed": False}, {"state": "draft"}):
            i = copy.deepcopy(OPT)
            i["upstream"]["C"].update(mark)
            o, c = self.run_conds(i)
            self.assertEqual(c["C-EX"]["state"], "gap", mark)
            self.assertIn("[H-R5]", c["C-EX"]["detail"])
            self.assertNotRegex(c["C-EX"]["detail"] + c["C-EX"].get("consequence", ""), r"20\d\d-")

    def test_signed_or_unstated_c_is_evaluated(self):
        for mark in ({}, {"signed": True}):
            i = copy.deepcopy(OPT)
            i["upstream"]["C"].update(mark)
            _, c = self.run_conds(i)
            self.assertNotEqual(c["C-EX"]["state"], "gap", mark)

    def test_blocked_threshold_needs_decision_row(self):
        i = copy.deepcopy(OPT)
        i["buyer"]["hurdle_peak_sales"] = "[CHECK] 700"
        d = [x["decision"] for x in os_.run(i)["decisions_needed"]]
        row = [x for x in d if x.startswith("Set the missing thresholds")]
        self.assertEqual(len(row), 1)
        self.assertIn("buyer.hurdle_peak_sales", row[0])

    def test_all_thresholds_set_no_threshold_row(self):
        d = [x["decision"] for x in os_.run(copy.deepcopy(OPT))["decisions_needed"]]
        self.assertFalse(any(x.startswith("Set the missing thresholds") for x in d))

    def test_c_gap_has_ip_reviewer_row(self):
        i = copy.deepcopy(OPT)
        i["upstream"]["C"]["effective_end_composition"] = "[CHECK] 2035-01-31"
        i["buyer"].setdefault("named_deciders", {}).pop("ip_reviewer", None)
        o, c = self.run_conds(i)
        self.assertEqual(c["C-EX"]["state"], "gap")
        rows = [x for x in o["decisions_needed"] if "IP reviewer" in x["who_decides"]]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "[GAP] not named")
        self.assertIn("C.effective_end_composition", rows[0]["decision"])

    def test_c_met_has_no_ip_row(self):
        o, c = self.run_conds(copy.deepcopy(OPT))
        if c["C-EX"]["state"] == "met":
            self.assertFalse(any("IP reviewer" in x["who_decides"] for x in o["decisions_needed"]))


class TestScriptTextsPassValidator(unittest.TestCase):
    """Every text the scripts write must pass the validator's text checks, including the gap paths."""
    def assert_clean(self, obj):
        for p, v in vr.walk(obj):
            if isinstance(v, str):
                for name, f in (("feed", vr.blocked_feed), ("adjust", vr.applies_adjustment), ("context", vr.context_extended),
                                ("floor", vr.floor_unlabeled), ("general", vr.general_claim)):
                    self.assertFalse(f(v), f"{name} {p}: {v}")

    def test_option_set_gap_paths(self):
        i = copy.deepcopy(OPT)
        i["analog_range"] = None
        i["buyer"]["hurdle_peak_sales"] = "[GAP]"
        i["buyer"]["expected_launch_date"] = "[CHECK] 2030-01-31"
        i["upstream"]["C"]["signed"] = False
        i["upstream"]["G"]["signed"] = False
        i["revenue_inputs"] = {"signed": False, "countries": []}
        self.assert_clean(os_.run(i))

    def test_option_set_good(self):
        self.assert_clean(os_.run(copy.deepcopy(OPT)))

    def test_analog_range_gap_paths(self):
        a = copy.deepcopy(ANA)
        a["analogs"] = a["analogs"][:2]
        self.assert_clean(ar.run(a))
        a = copy.deepcopy(ANA)
        a["scaled_view"] = True
        a["asset_addressable_population"] = 1000
        for x in a["analogs"]:
            x.pop("eligible_population", None)
        out = ar.run(a)
        self.assertTrue(any(g["field"] == "analog populations" for g in out["gaps"]))
        self.assert_clean(out)


if __name__ == "__main__":
    unittest.main()
