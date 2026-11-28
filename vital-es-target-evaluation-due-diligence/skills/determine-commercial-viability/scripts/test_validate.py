import copy
import json
import unittest
from pathlib import Path

import validate_register as vr

FIX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
GOOD = json.loads((FIX / "good-register-v2.json").read_text())
GOOD_V1 = json.loads((FIX / "good-register.json").read_text())
POOR_CHOSEN = json.loads((FIX / "poor-chosen-option-register.json").read_text())
POOR = json.loads((FIX / "poor-register.json").read_text())


def codes(r):
    return {c for c, _ in vr.run(r)["errors"]}


class TestValidate(unittest.TestCase):
    def test_good_passes_unsigned(self):
        o = vr.run(GOOD)
        self.assertEqual(o["errors"], [])
        self.assertEqual(o["status"], "UNSIGNED")

    def test_signed(self):
        g = copy.deepcopy(GOOD)
        g["reviewer"] = {"name": "A. Owner", "date": "2026-11-07"}
        self.assertEqual(vr.run(g)["status"], "SIGNED")

    def test_poor_codes(self):
        self.assertTrue({"E_MARKET", "E_DECISION_FIELD", "E_UNKNOWN", "E_RECOMMEND", "E_POINT", "E_RANGE", "E_OPTIONS", "E_ACCESS", "E_FM_UNRESOLVED", "E_GAP_FIELDS", "E_QUESTIONS"} <= codes(POOR))

    def test_decision_must_be_human_and_no_recommended_option(self):
        g = copy.deepcopy(GOOD)
        g["recommended_option"] = "GO"
        self.assertIn("E_DECISION_FIELD", codes(g))
        g = copy.deepcopy(GOOD)
        g["commercial_decision"] = "agent"
        self.assertIn("E_DECISION_FIELD", codes(g))

    def test_recommendation_phrases_rejected(self):
        for t in ("We recommend a conditional go", "The recommended option is GO", "The company should proceed with the bid", "The asset is commercially viable",
                  "It is not viable", "a strong buy", "This should acquire the license"):
            g = copy.deepcopy(GOOD)
            g["summary"] = t
            self.assertIn("E_RECOMMEND", codes(g), t)

    def test_neutral_phrases_pass(self):
        for t in ("Whether the asset is commercially viable is the decision owner's call.", "All three options are shown and none is recommended.",
                  "The commercial decision stays with the named owner.", "The range runs from 400 to 1,500."):
            g = copy.deepcopy(GOOD)
            g["summary"] = t
            self.assertNotIn("E_RECOMMEND", codes(g), t)

    def test_single_peak_sales_figure_rejected_range_allowed(self):
        for t in ("Peak sales of $900 million", "peak sales will be 900", "It will reach $1.2 billion"):
            g = copy.deepcopy(GOOD)
            g["summary"] = t
            self.assertIn("E_POINT", codes(g), t)
        g = copy.deepcopy(GOOD)
        g["summary"] = "The analog peak-sales range is 400 to 1,500 (millions USD), median 775."
        self.assertNotIn("E_POINT", codes(g))

    def test_range_rules(self):
        for key, val in (("n", 2), ("low", 900), ("currency", None), ("source_refs", [])):
            g = copy.deepcopy(GOOD)
            g["analog_range"][key] = val
            self.assertIn("E_RANGE", codes(g), key)

    def test_absent_range_needs_named_gap(self):
        g = copy.deepcopy(GOOD)
        g["analog_range"] = None
        g["gaps"] = [x for x in g["gaps"] if "analog" not in x["field"]]
        self.assertIn("E_RANGE", codes(g))
        g["gaps"].append({"field": "analogs", "missing": "fewer than three analogs", "why_it_matters": "no peak-sales view"})
        self.assertNotIn("E_RANGE", codes(g))

    def test_exactly_three_named_options_with_fields(self):
        g = copy.deepcopy(GOOD)
        g["options"][1]["option"] = "MAYBE"
        self.assertIn("E_OPTIONS", codes(g))
        g = copy.deepcopy(GOOD)
        del g["options"][2]["what_would_change_the_call"]
        self.assertIn("E_OPTIONS", codes(g))
        g = copy.deepcopy(GOOD)
        g["options"].append(copy.deepcopy(g["options"][0]))
        self.assertIn("E_OPTIONS", codes(g))

    def test_access_interface_rules(self):
        g = copy.deepcopy(GOOD)
        g["access_interface"]["state"] = "assumed"
        self.assertIn("E_ACCESS", codes(g))
        g = copy.deepcopy(GOOD)
        g["access_interface"]["consequence"] = "Market Access pack pending"
        self.assertIn("E_ACCESS", codes(g))

    def test_failure_modes(self):
        for fm in vr.FM_IDS:
            g = copy.deepcopy(GOOD)
            g["failure_mode_screen"] = [s for s in g["failure_mode_screen"] if s["id"] != fm]
            self.assertIn("E_FM_UNRESOLVED", codes(g), fm)
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0].pop("register_ref")
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0] = {"id": "MH-01", "state": "not triggered", "dismissal": ""}
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0] = {"id": "MH-01", "state": "cannot tell"}
        self.assertIn("E_FM_UNRESOLVED", codes(g))

    def test_gaps_questions_market(self):
        g = copy.deepcopy(GOOD)
        g["gaps"][0].pop("missing")
        g["questions"] = []
        g["markets"] = ["EU", "CN"]
        self.assertTrue({"E_GAP_FIELDS", "E_QUESTIONS", "E_MARKET"} <= codes(g))


class TestChosenOptionAndAdvice(unittest.TestCase):
    AUDIT_SLIPS = ("We recommend GO. The asset is commercially viable. Acquire it.", "Recommendation: NO-GO.")
    CHOSEN = ("Recommendation: NO-GO.", "Decision: GO", "Our call is CONDITIONAL GO.", "Verdict - NO-GO", "The bottom line is NO-GO.",
              "We choose CONDITIONAL GO.", "This analysis supports CONDITIONAL GO.", "I would pick GO.", "GO is the right call.",
              "CONDITIONAL GO looks the most sensible.", "No-go is the correct answer.", "The asset merits a GO.", "The deal deserves a conditional go.",
              "Conclusion: \u201cGO\u201d", "Two class flags are open, so we choose NO-GO.", "NO-GO is the right call because the range is low.")
    ADVICE = ("Acquire the asset.", "Acquire it before the competitor does.", "Proceed with the acquisition.", "The buyer should proceed with a bid.",
              "We recommend GO.", "We would recommend a conditional go.", "This register recommends NO-GO.")
    NEAR_MISS = ("Whether to acquire is the decision owner's call.", "The decision to acquire stays with the named owner.",
                 "The decision owner decides whether to proceed with the bid.", "Analog A2 was acquired by a larger company in 2019.",
                 "The acquirer's hurdle is 700 (millions USD).", "The GO option requires all eleven conditions to hold.",
                 "The commercial decision: GO, CONDITIONAL GO or NO-GO.", "Options: GO / CONDITIONAL GO / NO-GO, none recommended.",
                 "Under CONDITIONAL GO, the conditions precedent are C-EX and C-HU.", "All three options are shown and none is recommended.",
                 "The go-to-market plan is read from skill G.", "What would change the call: C-CL and C-DF resolved.")

    def scan(self, t):
        g = copy.deepcopy(GOOD)
        g["summary"] = t
        return codes(g)

    def test_audit_phrasings_rejected(self):
        self.assertTrue({"E_RECOMMEND"} <= self.scan(self.AUDIT_SLIPS[0]))
        self.assertIn("E_CHOSEN", self.scan(self.AUDIT_SLIPS[1]))

    def test_chosen_option_rejected(self):
        for t in self.CHOSEN:
            self.assertIn("E_CHOSEN", self.scan(t), t)

    def test_advice_rejected(self):
        for t in self.ADVICE:
            self.assertIn("E_RECOMMEND", self.scan(t), t)

    def test_near_misses_pass(self):
        for t in self.NEAR_MISS:
            c = self.scan(t)
            self.assertFalse({"E_CHOSEN", "E_RECOMMEND"} & c, (t, c))

    def test_poor_chosen_fixture(self):
        self.assertTrue({"E_CHOSEN", "E_RECOMMEND", "E_OPTION_RECOMMENDED", "E_STABILITY", "E_DECISIONS", "E_SCHEMA"} <= codes(POOR_CHOSEN))


class TestOptionRecommendedFalse(unittest.TestCase):
    def test_missing_or_true_or_null_rejected(self):
        for val in (True, None, "false", 0):
            g = copy.deepcopy(GOOD)
            g["options"][2]["recommended"] = val
            self.assertIn("E_OPTION_RECOMMENDED", codes(g), val)
        g = copy.deepcopy(GOOD)
        del g["options"][0]["recommended"]
        self.assertIn("E_OPTION_RECOMMENDED", codes(g))

    def test_option_set_output_passes_this_rule(self):
        import option_set
        o = option_set.run(json.loads((FIX / "good-option-input.json").read_text()))
        g = copy.deepcopy(GOOD)
        g["options"] = o["options"]
        self.assertNotIn("E_OPTION_RECOMMENDED", codes(g))

    def test_v1_register_without_the_new_fields_is_superseded(self):
        self.assertTrue({"E_OPTION_RECOMMENDED", "E_STABILITY", "E_DECISIONS", "E_SCHEMA"} <= codes(GOOD_V1))


class TestSchemaStabilityDecisions(unittest.TestCase):
    def test_schema_required_keys(self):
        for k in ("failure_mode_screen", "gaps", "reviewer", "ranking_stability", "decisions_needed"):
            g = copy.deepcopy(GOOD)
            del g[k]
            self.assertIn("E_SCHEMA", codes(g), k)

    def test_schema_fallback_without_jsonschema(self):
        import builtins
        real = builtins.__import__

        def fake(name, *a, **k):
            if name == "jsonschema":
                raise ImportError
            return real(name, *a, **k)
        builtins.__import__ = fake
        try:
            self.assertEqual(vr.schema_errors(GOOD), [])
            g = copy.deepcopy(GOOD)
            del g["decisions_needed"]
            self.assertTrue(vr.schema_errors(g))
        finally:
            builtins.__import__ = real

    def test_ranked_options_rejected(self):
        g = copy.deepcopy(GOOD)
        g["ranking_stability"]["options_ranked"] = True
        self.assertIn("E_STABILITY", codes(g))
        g = copy.deepcopy(GOOD)
        del g["ranking_stability"]["hurdle_condition"]
        self.assertIn("E_STABILITY", codes(g))

    def test_decisions_need_commercial_decision_and_decider(self):
        g = copy.deepcopy(GOOD)
        g["decisions_needed"] = [d for d in g["decisions_needed"] if "commercial decision" not in d["decision"].lower()]
        self.assertIn("E_DECISIONS", codes(g))
        g = copy.deepcopy(GOOD)
        g["decisions_needed"][0]["who_decides"] = " "
        self.assertIn("E_DECISIONS", codes(g))

    def test_reviewer_null_is_unsigned(self):
        g = copy.deepcopy(GOOD)
        g["reviewer"] = None
        o = vr.run(g)
        self.assertEqual(o["status"], "UNSIGNED")
        self.assertEqual(o["errors"], [])


class TestRankedOptions(unittest.TestCase):
    # Phrasings found slipping through while preparing test sets, plus other ranking forms.
    RANKED = ("Rank: 1. NO-GO", "1) GO 2) CONDITIONAL GO", "NO-GO is ranked first.", "Ranked first: CONDITIONAL GO.",
              "Ranking: GO, then CONDITIONAL GO, then NO-GO.", "Order of preference: NO-GO, CONDITIONAL GO, GO.",
              "CONDITIONAL GO is the top-ranked option.", "GO ranks above NO-GO.", "GO > CONDITIONAL GO > NO-GO",
              "Options in order of preference: CONDITIONAL GO, GO, NO-GO.", "#1 NO-GO", "(1) conditional go (2) no-go", "1. GO",
              "NO-GO ranks second.", "CONDITIONAL GO is our first choice.", "i) NO-GO ii) GO", "The option ranked first is GO.")
    NEAR_MISS = ("The options are listed in no order.", "Step 1.", "Step 1. Read the analogs.", "Step 1. GO conditions are read from the register.",
                 "The three options are not ranked, so there is no option ranking to test.", "None is ranked or recommended.",
                 "The open items are ordered by what each puts at risk.", "Options: GO / CONDITIONAL GO / NO-GO, none recommended.",
                 "Condition 1. GO requires all conditions.", "1. Go to the data room for the license file.",
                 "Analog A1 ranked first in its class by sales.", "The commercial decision: GO, CONDITIONAL GO or NO-GO.",
                 "Unranked options: GO, CONDITIONAL GO, NO-GO.", "Table 2. NO-GO evidence")

    def scan(self, t):
        g = copy.deepcopy(GOOD)
        g["summary"] = t
        return codes(g)

    def test_ranking_forms_rejected(self):
        for t in self.RANKED:
            self.assertIn("E_RANKED", self.scan(t), t)

    def test_near_misses_pass(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_RANKED", self.scan(t), t)

    def test_ranking_in_an_option_field_rejected(self):
        g = copy.deepcopy(GOOD)
        g["options"][0]["evidence_for"] = ["Ranked first: " + g["options"][0]["option"] + "."]
        self.assertIn("E_RANKED", codes(g))

    def test_good_register_has_no_ranking(self):
        self.assertNotIn("E_RANKED", codes(GOOD))


if __name__ == "__main__":
    unittest.main()
