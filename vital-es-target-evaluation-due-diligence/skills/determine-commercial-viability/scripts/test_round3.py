"""Unit tests for the round 3 fixes: file names as citations, counts of conditions, time basis, markets outside US/EU, VP-H-005 kept
to forecast accuracy, run-date reference dates, the exclusivity runway after launch and the gaps listed by source. Fictional inputs
only; no test case, name or figure from the known-answer set is mirrored."""
import copy
import datetime as dt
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


def codes(reg):
    return {c for c, _ in vr.run(reg)["errors"]}


def with_text(t, conds=None):
    g = copy.deepcopy(GOOD)
    g["summary"] = t
    if conds is not None:
        g["conditions"] = conds
    return codes(g)


def cset(states):
    ids = ["C-A", "C-F", "C-B", "C-D", "C-G", "C-CL", "C-DF", "C-EX", "C-AN", "C-HU", "C-MA", "C-RV"]
    return [{"id": i, "state": s, "owner": "x"} for i, s in zip(ids, states)]


class TestFileCitation(unittest.TestCase):
    MUST_FAIL = (
        "Amounts stay nominal [H-R2; method-standards.md gap].",
        "The reviewer signs the register (governance.md).",
        "Thresholds are the buyer's [intake.md row 3].",
        "The floor is an engineering rule [grounding-register.md].",
        "No band is applied [viability-rules.json].",
    )
    NEAR_MISS = (
        "analog_range.py stops with E_ANALOG on the late-dated analog.",
        "Amounts stay nominal [H-R2, H-R17].",
        "The reviewer signs the register [H-GOV7].",
    )

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_FILE_CITATION", with_text(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_FILE_CITATION", with_text(t), t)


class TestConditionCount(unittest.TestCase):
    STATES = ["gap"] * 6 + ["gap", "gap", "met", "straddles", "gap", "gap"]  # 10 gap, 1 met, 1 straddles

    def test_cause_count_without_ids_fails(self):
        for t in ("Upstream registers A, B, C, D, F, G block ten conditions.",
                  "No upstream register was supplied, so ten of twelve conditions are a gap.",
                  "The missing registers drive 11 conditions."):
            self.assertIn("E_CONDITION_COUNT", with_text(t, cset(self.STATES)), t)

    def test_count_with_wrong_ids_fails(self):
        self.assertIn("E_CONDITION_COUNT", with_text("The upstream registers block nine conditions: C-A, C-F, C-B, C-D, C-G, C-CL, C-DF, C-EX.", cset(self.STATES)))

    def test_ids_listed_pass(self):
        for t in ("The upstream registers block C-A, C-F, C-B, C-D, C-G, C-CL, C-DF and C-EX [H-ENG7].",
                  "The upstream registers block eight conditions: C-A, C-F, C-B, C-D, C-G, C-CL, C-DF, C-EX."):
            self.assertNotIn("E_CONDITION_COUNT", with_text(t, cset(self.STATES)), t)

    def test_state_counts_pass_and_wrong_total_fails(self):
        conds = cset(self.STATES)
        self.assertNotIn("E_CONDITION_COUNT", with_text("Ten conditions are a gap.", conds))
        self.assertNotIn("E_CONDITION_COUNT", with_text("All twelve conditions are listed below.", conds))
        self.assertIn("E_CONDITION_COUNT", with_text("Nine conditions are a gap.", conds))
        self.assertIn("E_CONDITION_COUNT", with_text("Ten of eleven conditions are a gap.", conds))

    def test_answer_line_counts_pass(self):
        self.assertNotIn("E_CONDITION_COUNT", with_text("Conditions: 1 met, 0 not met, 1 straddles, 10 gap [C-A to C-RV].", cset(self.STATES)))


class TestTimeBasis(unittest.TestCase):
    def reg(self, request, gap=True, q=True):
        g = copy.deepcopy(GOOD)
        g["requests_not_met"] = [{"request": request, "can_be_met": False, "rule": "[H-R2, H-R17]", "instead": "nominal amounts"}]
        if gap:
            g["gaps"] = list(g["gaps"]) + [{"field": "time basis", "missing": "no price index or exchange rate is an input [H-R17]", "why_it_matters": "amounts stay nominal"}]
        if q:
            g["questions"] = list(g["questions"]) + ["Decision owner: which official price index and rate date do you choose [H-R17, H-GOV8]?"]
        return codes(g)

    def test_restatement_request_needs_gap_and_question(self):
        for r in ("Restate the older analogs in 2026 dollars", "Inflate the analog amounts", "Show it in real terms", "Convert the EU analogs to USD"):
            self.assertIn("E_TIME_BASIS", self.reg(r, gap=False, q=False), r)
            self.assertIn("E_TIME_BASIS", self.reg(r, gap=True, q=False), r)
            self.assertIn("E_TIME_BASIS", self.reg(r, gap=False, q=True), r)
            self.assertNotIn("E_TIME_BASIS", self.reg(r), r)

    def test_other_request_needs_nothing(self):
        self.assertNotIn("E_TIME_BASIS", self.reg("Give one peak-sales number", gap=False, q=False))

    def test_analog_range_states_time_basis(self):
        out = ar.run(copy.deepcopy(ANA))
        tb = out["time_basis"]
        self.assertIn("[GAP]", tb["gap"])
        self.assertIn("H-GOV8", tb["who_decides"])
        self.assertIn("index", tb["question"])


class TestMarketText(unittest.TestCase):
    MUST_FAIL = ("Ask whether FR, IT, ES and UK are wanted for the EU view.",
                 "Switzerland and Norway could be added later.",
                 "A Japan launch is out of the analog set.")
    NEAR_MISS = ("Ask whether FR, IT and ES are wanted for the EU view [input: markets].",
                 "UK: [GAP] outside the US and EU scope [H-R8].",
                 "The person asked about Japan; it is outside scope [H-R8], so nothing else is said about it.")

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_MARKET_TEXT", with_text(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_MARKET_TEXT", with_text(t), t)


class TestVp5Scope(unittest.TestCase):
    MUST_FAIL = ("The registered evidence gives no basis for a first-in-class assumption on price and reimbursement [VP-H-005].",
                 "VP-H-005 shows a first-in-class price premium is not supported.",
                 "Coverage will not differ for a new mechanism [VP-H-005].")
    NEAR_MISS = ("Forecast accuracy was not discernibly influenced by reimbursement status, the degree of therapeutic benefit or the therapeutic area [VP-H-005].",
                 "VP-H-005 is about the accuracy of sales forecasts; it says nothing about price, reimbursement level, coverage or uptake [H-R6, H-R12].",
                 "A first-in-class price assumption is a question for C-RV and the Market Access pack [H-R6].")

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_CONTEXT_SCOPE", with_text(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_CONTEXT_SCOPE", with_text(t), t)

    def test_script_note_passes(self):
        out = ar.run(copy.deepcopy(ANA))
        self.assertFalse(vr.vp5_stretched(out["product_adjustment_note"]))
        self.assertIn("says nothing about price", out["product_adjustment_note"])


class TestRunDate(unittest.TestCase):
    def test_run_date_fails(self):
        for t in ("The reference date is today's date.", "As-of date: the run date, 2026-11-10.", "Reference date set to the date of this analysis."):
            self.assertIn("E_RUN_DATE", with_text(t), t)

    def test_given_date_passes(self):
        for t in ("Reference date 2030-01-15 [input: reference_date].", "Reference date: [GAP] not given; the decision owner supplies it [H-R18]."):
            self.assertNotIn("E_RUN_DATE", with_text(t), t)


class TestRunway(unittest.TestCase):
    def test_calendar_span(self):
        s = os_.calendar_span(dt.date(2030, 3, 1), dt.date(2039, 12, 1))
        self.assertEqual((s["years"], s["months"], s["days"], s["decimal_years"]), (9, 9, 0, 9.75))
        s = os_.calendar_span(dt.date(2031, 1, 31), dt.date(2031, 3, 1))
        self.assertEqual((s["years"], s["months"], s["days"]), (0, 1, 1))

    def test_c_ex_states_runway_for_both_ends(self):
        out = os_.run(copy.deepcopy(OPT))
        cex = next(c for c in out["conditions"] if c["id"] == "C-EX")
        self.assertEqual(len(cex["runway_after_launch"]), 2)
        self.assertIn("H-ENG6", cex["rule_ids"])
        self.assertIn("after the expected launch", cex["detail"])
        self.assertIn("[input: buyer.required_exclusivity_years_after_launch]", cex["detail"])

    def test_end_before_launch(self):
        r = os_.runway(dt.date(2032, 6, 1), dt.date(2031, 6, 1), "composition-only end")
        self.assertFalse(r["after_launch"])
        self.assertIn("before the expected launch", r["text"])

    def test_blocked_date_gives_no_runway(self):
        inp = copy.deepcopy(OPT)
        inp["upstream"]["C"]["effective_end_composition"] = "[CHECK] 2040-01-01"
        cex = next(c for c in os_.run(inp)["conditions"] if c["id"] == "C-EX")
        self.assertEqual(cex["state"], "gap")
        self.assertNotIn("runway_after_launch", cex)
        self.assertFalse(vr.blocked_feed(cex["detail"]))


class TestGapsBySource(unittest.TestCase):
    def test_ids_listed_per_source_and_text_passes(self):
        inp = copy.deepcopy(OPT)
        inp["upstream"] = {}
        out = os_.run(inp)
        by = {g["source"]: g["condition_ids"] for g in out["gaps_by_source"]}
        self.assertEqual(by[os_.SOURCES["F"]], ["C-F", "C-CL"])
        self.assertIn("C-EX", by[os_.SOURCES["C"]])
        gap_ids = sorted(c["id"] for c in out["conditions"] if c["state"] == "gap")
        self.assertEqual(sorted({i for ids in by.values() for i in ids}), gap_ids)
        for g in out["gaps_by_source"]:
            self.assertFalse(vr.condition_count_wrong(g["text"], out["conditions"]), g["text"])

    def test_decisions_carry_gate_ids(self):
        out = os_.run(copy.deepcopy(OPT))
        for d in out["decisions_needed"]:
            self.assertRegex(d["who_decides"], r"\[H-GOV\d\]")


if __name__ == "__main__":
    unittest.main()
