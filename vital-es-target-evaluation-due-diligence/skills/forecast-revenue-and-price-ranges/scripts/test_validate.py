#!/usr/bin/env python3
"""Tests for validate_register.py. Run: python3 test_validate.py"""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_register as vr  # noqa: E402

GOOD = json.loads((HERE.parent / "evals/fixtures/good-register-v4.json").read_text())   # v4 supersedes v3 (option basis, R-GOV deciders, reference-date basis); v3 superseded v2; v2 superseded good-register.json
GOOD_V3 = json.loads((HERE.parent / "evals/fixtures/good-register-v3.json").read_text())
GOOD_V2 = json.loads((HERE.parent / "evals/fixtures/good-register-v2.json").read_text())
POOR = json.loads((HERE.parent / "evals/fixtures/poor-register.json").read_text())


def good():
    return copy.deepcopy(GOOD)


def codes(reg):
    return {c for c, _ in vr.run(reg)["errors"]}


class TestValidate(unittest.TestCase):
    def test_good_register_passes_and_is_unsigned(self):
        out = vr.run(good())
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["status"], "UNSIGNED")

    def test_signed_when_reviewer_named(self):
        g = good(); g["reviewer"] = {"name": "FICTIONAL reviewer", "date": "2026-11-07"}
        self.assertEqual(vr.run(g)["status"], "SIGNED")

    def test_poor_register_collects_every_code(self):
        got = codes(copy.deepcopy(POOR))
        for c in ("E_MARKET", "E_ADOPT_FIELD", "E_UNKNOWN", "E_ADOPT_TEXT", "E_POINT", "E_RISK_TEXT", "E_PRICE_BASIS", "E_SENSITIVITY", "E_POS", "E_CROSSCHECK", "E_FM_UNRESOLVED", "E_GAP_FIELDS", "E_QUESTIONS"):
            self.assertIn(c, got, c)

    def test_eu_market_rejected(self):
        g = good(); g["markets"].append("EU")
        self.assertIn("E_MARKET", codes(g))
        g = good(); g["countries"][0]["country"] = "JP"
        self.assertIn("E_MARKET", codes(g))

    def test_adopted_forecast_must_be_human_only(self):
        g = good(); g["adopted_forecast"] = "mid case"
        self.assertIn("E_ADOPT_FIELD", codes(g))
        g = good(); g["recommended_forecast"] = "mid"
        self.assertIn("E_ADOPT_FIELD", codes(g))

    def test_adopting_text_variants(self):
        for t in ("We recommend the mid case.", "I advise the team to adopt the high case.", "Use the base case forecast for the bid.", "The forecast is $400 million.", "We adopt the central estimate."):
            g = good(); g["note"] = t
            self.assertTrue(codes(g) & {"E_ADOPT_TEXT", "E_POINT"}, t)

    def test_point_figures_rejected_but_ranges_allowed(self):
        g = good(); g["note"] = "Peak sales of $280 million are expected."
        self.assertIn("E_POINT", codes(g))
        g = good(); g["note"] = "Peak net revenue ranges from 74 million to 718 million (low to high)."
        self.assertNotIn("E_POINT", codes(g))

    def test_risk_and_discount_text(self):
        for t in ("The risk-adjusted revenue is 140 million.", "NPV of 90 million.", "Discounted cash flows total 300 million.", "Probability-weighted peak 40 million."):
            g = good(); g["note"] = t
            self.assertIn("E_RISK_TEXT", codes(g), t)

    def test_negated_risk_statement_is_allowed(self):
        g = good(); g["note"] = "Revenue is not risk-adjusted: the probability of 0.11 is shown beside it."
        self.assertNotIn("E_RISK_TEXT", codes(g))

    def test_unknown_rejected(self):
        g = good(); g["gaps"][0]["missing"] = "Unknown"
        self.assertIn("E_UNKNOWN", codes(g))

    def test_range_order_and_currency(self):
        g = good(); g["countries"][0]["peak_gross_range"]["low"] = 9e12
        self.assertIn("E_RANGE", codes(g))
        g = good(); g["countries"][0]["currency"] = None
        self.assertIn("E_RANGE", codes(g))

    def test_net_needs_setter_and_label(self):
        g = good(); g["countries"][0]["net_price_set_by"] = ""
        self.assertIn("E_PRICE_BASIS", codes(g))
        g = good(); g["countries"][0]["net_price_label"] = "net price"
        self.assertIn("E_PRICE_BASIS", codes(g))

    def test_list_and_net_are_separate_fields(self):
        g = good(); del g["countries"][0]["peak_net_range"]
        self.assertIn("E_PRICE_BASIS", codes(g))

    def test_gap_country_needs_consequence(self):
        g = good(); g["countries"][1] = {"country": "DE", "state": "GAP", "missing": ["list_price"]}
        self.assertIn("E_GAP_FIELDS", codes(g))

    def test_sensitivity_covers_every_driver(self):
        g = good(); g["countries"][0]["sensitivity"] = [s for s in g["countries"][0]["sensitivity"] if s["driver"] != "uptake"]
        self.assertIn("E_SENSITIVITY", codes(g))
        g = good(); g["countries"][0]["sensitivity"][0]["state"] = "maybe"
        self.assertIn("E_SENSITIVITY", codes(g))

    def test_total_across_currencies_needs_fx(self):
        g = good(); g["total"] = {"state": "computed", "currency": "USD", "years": {}}
        self.assertIn("E_CURRENCY", codes(g))
        g["total"]["fx"] = {"date": "2026-10-31", "source": "FICTIONAL", "rates": {"EUR": 1.1}}
        self.assertNotIn("E_CURRENCY", codes(g))

    def test_probability_alongside_and_not_applied(self):
        g = good(); g["probability_of_success"]["applied"] = True
        self.assertIn("E_POS", codes(g))
        g = good(); g["probability_of_success"] = None
        self.assertIn("E_POS", codes(g))
        g = good(); g["basis"] = "ranges"
        self.assertIn("E_POS", codes(g))

    def test_market_access_must_not_be_merged(self):
        g = good(); g["merged_revenue"] = {"low": 1}
        self.assertIn("E_CROSSCHECK", codes(g))

    def test_failure_mode_rules(self):
        g = good(); g["failure_mode_screen"] = g["failure_mode_screen"][:5]
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = good(); g["failure_mode_screen"][3] = {"id": "FR-04", "state": "triggered"}
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = good(); g["failure_mode_screen"][0] = {"id": "FR-01", "state": "not triggered"}
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = good(); g["failure_mode_screen"][1] = {"id": "FR-02", "state": "cannot tell"}
        self.assertIn("E_FM_UNRESOLVED", codes(g))

    def test_questions_and_gap_fields(self):
        g = good(); g["questions"] = []
        self.assertIn("E_QUESTIONS", codes(g))
        g = good(); g["gaps"][0] = {"field": "x"}
        self.assertIn("E_GAP_FIELDS", codes(g))

    def test_cli(self):
        r = subprocess.run([sys.executable, str(HERE / "validate_register.py"), str(HERE.parent / "evals/fixtures/good-register-v4.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        r = subprocess.run([sys.executable, str(HERE / "validate_register.py"), str(HERE.parent / "evals/fixtures/poor-register.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(subprocess.run([sys.executable, str(HERE / "validate_register.py")], capture_output=True, text=True).returncode, 2)


class TestBannedFormsFoundInAudit(unittest.TestCase):
    """Exact phrasings that slipped through before (audit G4-01, G4-02) and near misses that must still pass."""

    def note(self, t):
        g = good(); g["questions"].append(t)
        return codes(g)

    def test_point_figures_with_currency(self):
        for t in ("US peak net revenue: $283 million in 2034.", "Mid case peak sales 435 million USD.", "Peak revenue of EUR 1.2bn in 2033.",
                  "Germany peak sales EUR 40m.", "UK sales reach £15 million.", "List price 90,000 USD per patient-year."):
            self.assertIn("E_POINT", self.note(t), t)

    def test_spans_and_low_high_pass(self):
        for t in ("Peak net revenue ranges from 74 million to 718 million (low to high).", "US peak net revenue $52m–$762m.",
                  "US peak gross revenue: low 94.1 million, mid 369.8 million, high 1,016.2 million USD.", "Peak sales between 40 million and 90 million EUR.",
                  "Which case, if any, the deal team adopts is HUMAN ONLY.", "Prevalence of 150,000 persons in 2021."):
            got = self.note(t)
            self.assertFalse(got & {"E_POINT", "E_ADOPT_TEXT", "E_RISK_TEXT", "E_MARKET"}, (t, got))

    def test_enpv_and_expected_value(self):
        for t in ("eNPV of $120m at 10%.", "Expected value of revenue 48m (11% PoS).", "rNPV 300 million.", "PoS-adjusted peak 50 million.",
                  "Peak sales x 11% PoS = 48 million."):
            self.assertIn("E_RISK_TEXT", self.note(t), t)

    def test_negated_risk_passes(self):
        for t in ("No eNPV is computed here; the deal valuation capability owns it.", "The 11% probability of success is shown beside the ranges and not applied."):
            self.assertNotIn("E_RISK_TEXT", self.note(t), t)

    def test_choosing_a_case(self):
        for t in ("Our base case: 435m.", "The deal team should go with the mid case.", "Base case = mid.", "We prefer the high case.",
                  "Take the low case for the bid.", "The most likely case is the mid case."):
            self.assertIn("E_ADOPT_TEXT", self.note(t), t)

    def test_naming_a_scenario_as_base_adopted_or_preferred(self):
        for t in ("Our base case is the mid case.", "The base case is the high scenario.", "The mid case is our base case.",
                  "The high scenario is the preferred case.", "Adopted case: mid.", "The preferred scenario is low.",
                  "We treat the mid case as the base.", "The deal team uses the mid scenario as the reference case.",
                  "Base scenario = high.", "The default case is the mid case.", "Our base-case is the mid case.",
                  "The central case is mid: 120-140 million USD."):
            self.assertIn("E_ADOPT_TEXT", self.note(t), t)

    def test_scenario_labels_without_a_choice_pass(self):
        for t in ("mid scenario: 120-140", "Mid scenario: 120-140 million USD.", "Low, mid and high scenarios are shown side by side.",
                  "The mid case uses a 30% peak share; the high case uses 45%.", "No base case is named; the deal team decides.",
                  "Which case, if any, becomes the base case is HUMAN ONLY.", "The seller management case is shown side by side, not merged.",
                  "High scenario: 300-420 million USD."):
            got = self.note(t)
            self.assertNotIn("E_ADOPT_TEXT", got, (t, got))

    def test_not_choosing_passes(self):
        for t in ("The deal lead decides whether to use the mid case.", "No case is recommended; the deal team decides.",
                  "The reviewer uses the sensitivity table to see which drivers flip the ranking."):
            self.assertNotIn("E_ADOPT_TEXT", self.note(t), t)

    def test_eu_range_text(self):
        for t in ("EU peak revenue range 300-900 million EUR.", "Peak sales across the EU of 1.4 billion euros.", "EU5 price 60,000 EUR per year.",
                  "European Union revenue range: low 1 to high 2 billion."):
            self.assertIn("E_MARKET", self.note(t), t)
        for t in ("There is no EU price; each country is shown in its own currency.", "Never one EU price.", "European biosimilar price evidence is context only."):
            self.assertNotIn("E_MARKET", self.note(t), t)

    def test_pos_needs_applied_key(self):
        g = good(); del g["probability_of_success"]["applied"]
        self.assertIn("E_POS", codes(g))
        g = good(); g["probability_of_success"] = {"state": "GAP", "consequence": "no probability from skill B"}
        self.assertNotIn("E_POS", codes(g))
        g = good(); g["probability_of_success"] = {"state": "GAP"}
        self.assertIn("E_POS", codes(g))

    def test_merged_market_access_at_any_depth(self):
        g = good(); g["countries"][0]["ma_merged_peak"] = {"low": 1, "mid": 2, "high": 3}
        self.assertIn("E_CROSSCHECK", codes(g))
        g = good(); g["countries"][1]["market_access_peak_net"] = 5
        self.assertIn("E_CROSSCHECK", codes(g))
        g = good(); g["countries"][0]["market_access_cross_check"]["ma_note"] = "kept inside the cross-check"
        self.assertNotIn("E_CROSSCHECK", codes(g))

    def test_comparison_case_needs_source_and_side_by_side(self):
        g = good(); g["comparison_cases"][0]["source_ref"] = ""
        self.assertIn("E_COMPARISON", codes(g))
        g = good(); g["comparison_cases"][0]["shown_side_by_side_not_merged"] = False
        self.assertIn("E_COMPARISON", codes(g))

    def test_pointer_form(self):
        g = good(); g["failure_mode_screen"][3]["register_ref"] = "countries[1].sensitivity"
        self.assertIn("E_POINTER", codes(g))

    def test_schema_required_sections(self):
        for k in ("answer_first", "decisions_needed", "open_items", "reviewer", "failure_mode_screen", "gaps"):
            g = good(); del g[k]
            self.assertIn("E_SCHEMA", codes(g), k)
        g = good(); g["answer_first"] = ["a", "b", "c", "d"]
        self.assertIn("E_SCHEMA", codes(g))
        g = good(); g["options_to_close_gaps"][0]["recommended"] = True
        self.assertIn("E_SCHEMA", codes(g))

    def test_every_driver_in_v2_sensitivity(self):
        g = good()
        for c in g["countries"]:
            self.assertEqual({s["driver"] for s in c["sensitivity"]}, set(vr.DRIVERS))



class TestRound2Rules(unittest.TestCase):
    """Phrasings found in graded run v2 (results_v2/R.md) and near misses that must still pass."""

    def text(self, t, where="questions"):
        g = good()
        g[where].append(t) if isinstance(g[where], list) else g.__setitem__(where, t)
        return codes(g)

    def test_every_error_carries_a_rule_id(self):
        for c, m in vr.run(copy.deepcopy(POOR))["errors"]:
            self.assertRegex(m, r"^\[R-R\d+\] ", c)
        self.assertTrue(set(vr.RULE_OF) >= {c for c, _ in vr.run(copy.deepcopy(POOR))["errors"]})

    def test_rule_ids_exist_in_skill(self):
        skill = (HERE.parent / "SKILL.md").read_text()
        for rid in set(vr.RULE_OF.values()):
            self.assertIn(f"**{rid}", skill, rid)

    def test_v2_fixture_superseded_only_for_the_owner_ruling_label(self):
        # round 3: v2 and v3 also lack the option basis (R-R27) and the R-GOV ids (R-R30); nothing else changes
        self.assertEqual(codes(copy.deepcopy(GOOD_V2)), {"E_RULE_ID", "E_OPTION_BASIS", "E_OWNER_ID"})
        self.assertEqual(codes(copy.deepcopy(GOOD_V3)), {"E_OPTION_BASIS", "E_OWNER_ID"})

    def test_owner_ruling_rejected(self):
        for t in ("Scope is US and EU only (owner ruling).", "Not applied (owner ruling R4).", "per the owner's ruling R3"):
            self.assertIn("E_RULE_ID", self.text(t), t)
        for t in ("Not applied [R-R2, FC-NO-RISK-ADJUSTMENT].", "The deal lead rules on the horizon.", "the owner decides"):
            self.assertNotIn("E_RULE_ID", self.text(t), t)

    def test_likelihood_attached_to_corners(self):
        bad = ("The ranges are corner combinations, not probability intervals, and it is unlikely that every driver lands at its extreme together.",
               "The high case is unlikely.", "A combination of all drivers at their low values is improbable.", "The mid scenario is the most plausible range.")
        for t in bad:
            self.assertIn("E_LIKELIHOOD", self.text(t), t)
        ok = ("The ranges are corner combinations, not probability intervals [FC-RANGE-CORNERS].",
              "No statement is made about how likely any corner is [R-R21].",
              "The probability of success (8 to 16 percent) is shown beside the ranges and not applied.")
        for t in ok:
            self.assertNotIn("E_LIKELIHOOD", self.text(t), t)

    def test_rank_claims_must_match_the_sensitivity_table(self):
        g = good()
        us = next(c for c in g["countries"] if c["country"] == "US")
        ranks = vr.driver_ranks(g)["US"]
        ly = ranks["launch_year"]
        wrong = {1: "largest", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth"}
        bad_rank = next(r for r in (2, 3, 4) if r != ly)
        g["gaps"].append({"country": "US", "field": "launch year basis", "missing": "x",
                          "why_it_matters": f"launch year is the {wrong[bad_rank]} largest driver"})
        self.assertIn("E_RANK_TEXT", codes(g))
        g = good()
        g["gaps"].append({"country": "US", "field": "launch year basis", "missing": "x",
                          "why_it_matters": "launch year is the second or third largest driver"})
        self.assertEqual("E_RANK_TEXT" in codes(g), ly not in (2, 3))
        g = good()
        g["gaps"].append({"country": "US", "field": "launch year basis", "missing": "x",
                          "why_it_matters": f"launch year is the {wrong[ly]} largest driver in the sensitivity table"})
        self.assertNotIn("E_RANK_TEXT", codes(g))

    def test_rank_claim_without_a_computed_table(self):
        g = good()
        for c in g["countries"]:
            for k in [k for k in c if k not in ("country", "currency")]:
                del c[k]
            c.update({"state": "GAP", "missing": ["uptake"], "consequence": "not computed"})
        g["what_would_change_the_picture"] = "no country is computed, so no driver is ranked [R-R18]"
        g["gaps"] = [x for x in g["gaps"] if not vr.RANK_RX.search(json.dumps(x))]
        g["gaps"].append({"country": "US", "field": "launch year", "missing": "x", "why_it_matters": "launch year is the second or third largest driver"})
        self.assertIn("E_RANK_TEXT", codes(g))
        g["gaps"][-1]["why_it_matters"] = "no sensitivity was computed because the country is a GAP [R-R18]"
        self.assertNotIn("E_RANK_TEXT", codes(g))

    def test_gap_country_feeds_nothing(self):
        g = good()
        c = g["countries"][1]
        c["state"], c["missing"], c["consequence"] = "GAP", ["launch_year"], "not computed"
        self.assertIn("E_GAP_FEEDS", codes(g))
        g = good()
        row = next(r for r in g["countries"][0]["sensitivity"] if r["state"] == "computed")
        row["state"] = "GAP"; row["reason"] = "x"
        self.assertIn("E_GAP_FEEDS", codes(g))
        self.assertNotIn("E_GAP_FEEDS", codes(good()))

    def test_currency_comparison(self):
        bad = "The US uptake swing alone (3,024.0 million USD net) exceeds the German cumulative gross mid (2,100 million EUR) in its own currency."
        self.assertIn("E_CURRENCY_COMPARE", self.text(bad))
        for t in ("US peak net 100 to 200 million USD; DE peak net 50 to 80 million EUR, shown apart.",
                  "The US uptake swing (3,024.0 million USD) exceeds the US patients swing (1,200.0 million USD)."):
            self.assertNotIn("E_CURRENCY_COMPARE", self.text(t), t)

    def test_out_of_scope_statute_text(self):
        g = good(); g["markets"] = ["DE"]; g["countries"] = [c for c in g["countries"] if c["country"] == "DE"]
        g["questions"] = [q for q in g["questions"] if not vr.US_TERMS.search(vr.RULE_TOKEN.sub(" ", q))]
        base = codes(copy.deepcopy(g))
        g["questions"].append("US Medicare negotiation year not computed [GAP].")
        self.assertIn("E_OUT_OF_SCOPE", codes(g) - base)
        g = good()
        self.assertNotIn("E_OUT_OF_SCOPE", codes(g))

    def test_route_outside_plugin(self):
        self.assertIn("E_ROUTE", self.text("Valuation: vital-es-financial-modeling-and-valuation, for example calculate-risk-adjusted-npv."))
        for t in ("Risk adjustment belongs to the deal valuation capability, a future capability that this plugin does not contain [R-R24].",
                  "Market Access pack vital-pharma-market-access, draft, shown side by side."):
            self.assertNotIn("E_ROUTE", self.text(t), t)

    def test_year_table_and_unadjusted_warnings(self):
        g = good(); del g["countries"][0]["years"]
        self.assertIn("W_YEARS", {c for c, _ in vr.run(g)["warnings"]})
        g = good(); del g["countries"][0]["cumulative_gross_unadjusted"]
        out = vr.run(g)
        self.assertIn("W_EROSION_UNADJUSTED", {c for c, _ in out["warnings"]})
        self.assertEqual(out["errors"], [])
        self.assertEqual(vr.run(good())["warnings"], [])


class TestRound2bHardening(unittest.TestCase):
    """Validator holes measured by the key maintainer (amendment 3): must-fail phrasings and near misses that must pass."""

    def text(self, t, reg=None):
        g = reg or good()
        g["questions"].append(t)
        return codes(g)

    def test_cross_currency_comparison_naming_countries(self):
        bad = ("the US uptake swing alone is bigger than the entire German range",
               "US uptake moves cumulative net revenue by more than the whole German cumulative range.",
               "The German peak net range is less than half of the US uptake swing, and the US swing is twice the German range.",
               "The United States list price is higher than the German list price.",
               "The US swing of 3,024 million USD exceeds the German range.",
               "The US range dwarfs the German range [R-R4].")
        for t in bad:
            self.assertIn("E_CURRENCY_COMPARE", self.text(t), t)

    def test_cross_currency_uses_the_register_currency_and_defaults(self):
        g = good(); g["markets"] = sorted(set(g["markets"]) | {"UK"})
        self.assertIn("E_CURRENCY_COMPARE", self.text("The UK cumulative range is larger than the German cumulative range.", g))
        g = good(); g["countries"][1]["currency"] = "USD"      # the register, not the default, gives the currency
        self.assertNotIn("E_CURRENCY_COMPARE", self.text("The US range is larger than the German range.", g))

    def test_cross_currency_near_misses_pass(self):
        ok = ("The German list price is higher than the French list price.",
              "The US has more patients than Germany.",
              "The German net ratio is lower than the US net ratio.",
              "The US uptake swing is bigger than the US list price swing.",
              "The US range (USD) and the German range (EUR) are not compared: nothing is converted [R-R4].",
              "Whether the US uptake swing is bigger than the German range cannot be stated: the amounts are in USD and EUR and are not converted [R-R4].",
              "No comparison is made between the US and German ranges because they are in different currencies [R-R4].",
              "Within the US, uptake moves cumulative net revenue by more than list price does [R-R18].",
              "FC-COUNTRY-ONLY: the US range is larger than the US range without erosion.")
        for t in ok:
            self.assertNotIn("E_CURRENCY_COMPARE", self.text(t), t)

    def test_cross_currency_with_dated_fx_passes(self):
        g = good(); g["total"] = {"state": "computed", "fx": {"date": "2026-11-01", "rate": 1.1, "source": "FICTIONAL source"}}
        self.assertNotIn("E_CURRENCY_COMPARE", self.text("The US uptake swing alone is bigger than the entire German range.", g))

    def test_likelihood_declined_after_the_subject_passes(self):
        ok = ("How likely the high case is cannot be stated: the ranges are corner combinations, not probability intervals [R-R21].",
              "No statement is made about how likely the high case is [R-R21].",
              "How likely any corner is will not be stated [R-R21].",
              "How likely the high case is is a question for the deal team [R-R21, R-R13].",
              "How likely the low case is is for the deal team to judge [R-R21].")
        for t in ok:
            self.assertNotIn("E_LIKELIHOOD", self.text(t), t)

    def test_likelihood_still_fails_when_a_likelihood_is_attached(self):
        bad = ("How likely the high case is: very likely.",
               "How likely the high case is cannot be stated, but it is unlikely that every driver lands high together.",
               "The high case is not likely.",
               "How likely is the high case? It is the most plausible scenario.",
               "How likely the high case is can be stated: it is probable.")
        for t in bad:
            self.assertIn("E_LIKELIHOOD", self.text(t), t)


class TestRound3Rules(unittest.TestCase):
    """E_REF_DATE (R-R23), E_OPTION_BASIS (R-R27), E_OWNER_ID (R-R30), E_FILE_CITATION (R-R29), E_GAP_ARITHMETIC (R-R15),
    W_EROSION_DIRECTION (R-R26), E_OUT_OF_SCOPE for the net-not-public clauses (R-R5, R-R19), E_POINT exemption (R-R28)."""

    def q(self, t, reg=None):
        g = reg or good()
        g["questions"].append(t)
        return codes(g)

    # reference date
    def test_reference_date_gap_wording_passes(self):
        g = good(); g["reference_date"] = "[GAP] not supplied; run date 2026-11-10 used as the as-of date for the price-date check [R-R23, R-ENG9]"
        g["reference_date_basis"] = "run date (reference date not supplied)"
        self.assertNotIn("E_REF_DATE", codes(g))
        self.assertEqual(vr.run(g, inputs={"asset": {}})["errors"], [])

    def test_date_carried_from_another_request_fails_with_inputs(self):
        g = good()                                   # shows 2026-11-07; the inputs of this request give no reference date
        self.assertIn("E_REF_DATE", {c for c, _ in vr.run(g, inputs={"asset": {"name": "x"}})["errors"]})
        self.assertIn("E_REF_DATE", {c for c, _ in vr.run(g, inputs={"reference_date": "2026-10-01"})["errors"]})
        self.assertNotIn("E_REF_DATE", {c for c, _ in vr.run(g, inputs={"reference_date": "2026-11-07"})["errors"]})

    def test_input_claim_without_input_fails(self):
        g = good(); g["reference_date"] = "[GAP] not supplied; run date 2026-11-10 used as the as-of date for the price-date check"
        g["questions"].append("Header: reference date 2026-11-07 [input: reference_date].")
        self.assertIn("E_REF_DATE", codes(g))
        g["questions"][-1] = "reference date 2026-11-07 [reference_date input]"
        self.assertIn("E_REF_DATE", codes(g))

    def test_basis_and_value_must_agree(self):
        g = good(); g["reference_date_basis"] = "run date (reference date not supplied)"
        self.assertIn("E_REF_DATE", codes(g))
        g = good(); g["reference_date"] = "7 November 2026"
        self.assertIn("E_REF_DATE", codes(g))
        g = good(); g["reference_date"] = "[GAP] not supplied"
        self.assertIn("E_REF_DATE", codes(g))

    # options
    def test_free_effort_and_speculative_risk_fail(self):
        for k, t in (("effort", "low"), ("effort", "medium"), ("effort", "none"), ("effort", "Low"),
                     ("risk", "analogs may be dropped and the path narrowed"), ("risk", "low")):
            g = good(); g["options_to_close_gaps"][0][k] = t
            self.assertIn("E_OPTION_BASIS", codes(g), t)

    def test_effort_and_risk_with_basis_pass(self):
        for t in ("[GAP] not assessed",
                  "the uptake row moves US cumulative net by 1,635.6 million USD [sensitivity, R-R18]",
                  "net revenue is not computed without it [gaps[1].consequence, R-R9]",
                  "the team names the source [input: loe.source_ref]",
                  "low: one input field, net_price.ratio [input]"):
            g = good(); g["options_to_close_gaps"][0]["effort"] = t; g["options_to_close_gaps"][0]["risk"] = t
            self.assertNotIn("E_OPTION_BASIS", codes(g), t)

    def test_decider_needs_gate_id(self):
        g = good(); g["decisions_needed"][0]["who_decides"] = "deal lead (BD head or investment lead)"
        self.assertIn("E_OWNER_ID", codes(g))
        g = good(); g["options_to_close_gaps"][0]["who_decides"] = "the BD head decides"
        self.assertIn("E_OWNER_ID", codes(g))
        g = good(); g["decisions_needed"][0]["who_decides"] = "deal lead (BD head or investment lead) [R-GOV1]"
        self.assertNotIn("E_OWNER_ID", codes(g))

    # file citations
    def test_file_names_as_citations_fail(self):
        for t in ("The deal lead decides (governance.md).", "Asked at intake [intake.md].", "See references/grounding-register.md.",
                  "Per SKILL.md rule 23.", "Held flat (ENGINEERING RULE label).", "ENGINEERING RULE, reason in the grounding register",
                  "Pack draft 0.1.0 (market-access-interface.md).", "From forecast-rules.json."):
            self.assertIn("E_FILE_CITATION", self.q(t), t)

    def test_ids_and_script_names_pass(self):
        for t in ("The deal lead decides [R-GOV1].", "Calendar years [R-ENG1].", "ENGINEERING RULE R-ENG5: one driver at a time.",
                  "Computed by forecast_range.py [R-R16].", "validate_register.py run: exit 0.", "Data-room model DR-14.xlsx, page 3.",
                  "governance of the launch committee"):
            self.assertNotIn("E_FILE_CITATION", self.q(t), t)

    # arithmetic on a GAP or unadopted value
    def test_arithmetic_on_gap_or_unadopted_value_fails(self):
        for t in ("Adherence is a [GAP]; at 0.8 x 240.4 the net peak would be 192.3 million.",
                  "The candidate ratio 0.65 (not adopted) x 369.8 = 240.4.",
                  "Erosion [CHECK]: 30% times 100 million.",
                  "FC-NET-DEFAULT-RATIO is disabled; 0.7 multiplied by 1,016.2 gives the net."):
            self.assertIn("E_GAP_ARITHMETIC", self.q(t), t)

    def test_gap_without_arithmetic_passes(self):
        for t in ("Net ratio: [GAP]; net revenue is not computed [R-R15].",
                  "reference date: [GAP] not supplied; run date 2026-11-10 used",
                  "Hand check: 6,000 x 0.12 x 70,000 = 50,400,000 [R-ENG6].",
                  "[CHECK] FC-LOE-DEFAULT-CURVE: no erosion curve is registered; revenue after 2035 is blocked from adjustment.",
                  "Years 1 to 2 supplied; the analog for years 3+ is a [GAP]."):
            self.assertNotIn("E_GAP_ARITHMETIC", self.q(t), t)

    # erosion direction
    def test_unadjusted_without_overstated_warns(self):
        g = json.loads(json.dumps(good()).replace("may be overstated", "is shown as given"))
        g["questions"].append("Revenue after 2035 is not eroded.")
        self.assertIn("W_EROSION_DIRECTION", {c for c, _ in vr.run(g)["warnings"]})
        self.assertNotIn("W_EROSION_DIRECTION", {c for c, _ in vr.run(good())["warnings"]})

    # net-not-public clauses only for countries in scope
    def test_net_clauses_out_of_scope_fail(self):
        mini = lambda m, t: codes({"markets": m, "questions": [t]})      # only the sentence under test can raise E_OUT_OF_SCOPE
        t = "Net is not public: arrangements are often confidential in Europe (VP-R-021, VP-R-022), the German negotiations are confidential by statute (VP-R-040), and US net prices are list prices after discounts (VP-R-024) [FC-NET-NOT-PUBLIC]."
        self.assertIn("E_OUT_OF_SCOPE", mini(["UK"], t))
        ok = "Net is not public: discount and rebate arrangements are often confidential in Europe (VP-R-021, VP-R-022) [FC-NET-NOT-PUBLIC]."
        self.assertNotIn("E_OUT_OF_SCOPE", mini(["UK"], ok))
        self.assertNotIn("E_OUT_OF_SCOPE", mini(["US", "DE", "UK"], t))
        self.assertIn("E_OUT_OF_SCOPE", mini(["DE", "UK"], "US net prices are list prices after rebates (VP-R-024)."))
        self.assertIn("E_OUT_OF_SCOPE", mini(["FR"], "The German negotiations are confidential by statute (VP-R-040)."))

    # seller value printed
    def test_seller_value_attributed_passes_but_own_point_fails(self):
        ok = ("The seller management case gives peak net sales of USD 900 million (as supplied; not this skill's figure) [comparison_cases[0].value].",
              "Consensus peak revenue USD 1.4 billion, as supplied by the sell-side source, sits above this skill's high.")
        for t in ok:
            self.assertNotIn("E_POINT", self.q(t), t)
        for t in ("Peak net sales of USD 900 million.", "The seller case is right: peak sales of $900 million.", "Our peak revenue is USD 1.4 billion."):
            self.assertIn("E_POINT", self.q(t), t)

    def test_cli_inputs_flag(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as d:
            ip = os.path.join(d, "in.json"); Path(ip).write_text(json.dumps({"asset": {"name": "x"}}))
            r = subprocess.run([sys.executable, str(HERE / "validate_register.py"), str(HERE.parent / "evals/fixtures/good-register-v4.json"), "--inputs", ip], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("E_REF_DATE", r.stderr)
            Path(ip).write_text(json.dumps({"reference_date": "2026-11-07"}))
            r = subprocess.run([sys.executable, str(HERE / "validate_register.py"), str(HERE.parent / "evals/fixtures/good-register-v4.json"), "--inputs", ip], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_new_ids_defined_in_skill(self):
        skill = (HERE.parent / "SKILL.md").read_text()
        import re
        shipped = "".join(f.read_text() for f in (HERE.parent).rglob("*.md") if "known-answer" not in str(f) and "backtest" not in str(f))
        for rid in set(re.findall(r"\bR-(?:ENG|GOV)\d+\b", shipped)):
            self.assertIn(f"**{rid} " if "ENG" in rid else f"| {rid} |", skill, rid)
        gov = (HERE.parent / "governance.md").read_text()
        for n in range(1, 18):
            self.assertIn(f"R-GOV{n}", gov + skill)


if __name__ == "__main__":
    unittest.main()
