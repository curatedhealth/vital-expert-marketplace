import copy
import json
import unittest
from pathlib import Path

import validate_register as vr

FIX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
# good-register-v2.json supersedes good-register.json (eval E-05 superseded by E-09): v2 is investor mode with scenario rows,
# covenants, financing obligations, options, ranking stability and a verbatim going-concern quote with filing, period and note.
# good-register-v3.json supersedes v2 (eval E-09 superseded by E-19): v3 adds the multiplier source, the redaction note, the overhang
# total and percentage of outstanding, named reviewers, a [CHECK] seller figure with its request, and the horizon position per scenario.
GOOD = json.loads((FIX / "good-register-v4.json").read_text())  # v4 supersedes v3 (eval E-19 superseded by E-22, round 3)
POOR = json.loads((FIX / "poor-register.json").read_text())


def codes(reg):
    return {c for c, _ in vr.run(reg)["errors"]}


class TestValidate(unittest.TestCase):
    def test_good_register_passes_and_is_unsigned(self):
        out = vr.run(GOOD)
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["status"], "UNSIGNED")

    def test_signed_when_reviewer_named(self):
        g = copy.deepcopy(GOOD)
        g["reviewer"] = {"name": "A. Reviewer", "date": "2026-11-07"}
        self.assertEqual(vr.run(g)["status"], "SIGNED")

    def test_poor_register_fails_with_expected_codes(self):
        self.assertTrue({"E_HUMAN_FIELDS", "E_OPINION_TEXT", "E_UNKNOWN", "E_GOING_CONCERN", "E_SOURCE", "E_OBLIGATION", "E_CROSSCHECK", "E_FM_UNRESOLVED", "E_QUESTIONS"} <= codes(POOR))

    def test_opinion_phrases_rejected(self):
        for text in ("quality of earnings is strong", "net debt is 12 million", "the financial statements are fairly presented",
                     "there is no going concern risk", "the NOL position is fully usable", "we certify the numbers", "no section 382 limitation applies"):
            g = copy.deepcopy(GOOD)
            g["summary"] = text
            self.assertIn("E_OPINION_TEXT", codes(g), text)

    def test_legitimate_phrases_pass(self):
        g = copy.deepcopy(GOOD)
        g["summary"] = "Net debt definition is a question for the buyer's accountant; the filing states substantial doubt."
        self.assertNotIn("E_OPINION_TEXT", codes(g))

    def test_going_concern_absent_block_rejected(self):
        g = copy.deepcopy(GOOD)
        del g["going_concern"]
        self.assertIn("E_GOING_CONCERN", codes(g))

    def test_going_concern_false_needs_no_quote(self):
        g = copy.deepcopy(GOOD)
        g["going_concern"] = {"filed_language_present": False, "sections_searched": "FICTIONAL 10-Q: notes 1 and 12; MD&A liquidity"}
        self.assertNotIn("E_GOING_CONCERN", codes(g))
        g["going_concern"] = {"filed_language_present": False}
        self.assertIn("E_GOING_CONCERN", codes(g))

    def test_human_fields_each_required(self):
        for f in vr.HUMAN:
            g = copy.deepcopy(GOOD)
            g["human_only"][f] = "agent"
            self.assertIn("E_HUMAN_FIELDS", codes(g), f)

    def test_asset_mode_scope(self):
        g = copy.deepcopy(GOOD)
        g["mode"] = "asset"
        self.assertIn("E_SCOPE", codes(g))
        self.assertNotIn("E_COVENANT", codes(g))
        del g["dilution"], g["tax_attributes"]
        self.assertNotIn("E_SCOPE", codes(g))

    def test_investor_mode_needs_scenarios_financing_dilution(self):
        g = copy.deepcopy(GOOD)
        g["mode"] = "investor"
        self.assertNotIn("E_INVESTOR", codes(g))
        g["runway_scenarios"] = g["runway_scenarios"][:2]
        self.assertIn("E_INVESTOR", codes(g))
        g["runway_scenarios_count"] = 3  # self-reported count is ignored (audit G3-29)
        self.assertIn("E_INVESTOR", codes(g))
        g = copy.deepcopy(GOOD)
        g["mode"] = "investor"
        del g["dilution"]
        self.assertIn("E_INVESTOR", codes(g))

    def test_company_mode_does_not_need_three_scenarios(self):
        g = copy.deepcopy(GOOD)
        g["mode"] = "company"
        g["runway_scenarios"] = g["runway_scenarios"][:1]
        self.assertNotIn("E_INVESTOR", codes(g))

    def test_bad_mode_and_market(self):
        g = copy.deepcopy(GOOD)
        g["mode"] = "x"
        g["markets"] = ["US", "JP"]
        self.assertTrue({"E_MODE", "E_MARKET"} <= codes(g))

    def test_inconsistent_crosscheck_needs_question(self):
        g = copy.deepcopy(GOOD)
        del g["claims_crosscheck"][0]["question"]
        self.assertIn("E_CROSSCHECK", codes(g))

    def test_each_failure_mode_state_rules(self):
        for fm in vr.FM_IDS:
            g = copy.deepcopy(GOOD)
            g["failure_mode_screen"] = [s for s in g["failure_mode_screen"] if s["id"] != fm]
            self.assertIn("E_FM_UNRESOLVED", codes(g), fm)
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0].pop("register_ref")
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][2]["dismissal"] = ""
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][1].pop("gap")
        self.assertIn("E_FM_UNRESOLVED", codes(g))

    def test_gap_fields(self):
        g = copy.deepcopy(GOOD)
        g["gaps"][0].pop("why_it_matters")
        self.assertIn("E_GAP_FIELDS", codes(g))

    def test_check_marker_accepted_as_source(self):
        g = copy.deepcopy(GOOD)
        g["financing_history"][0]["source"] = "[CHECK]"
        self.assertNotIn("E_SOURCE", codes(g))

    def test_licensor_obligation_passes_to_buyer_values(self):
        g = copy.deepcopy(GOOD)
        g["licensor_obligations"][0]["passes_to_buyer"] = "maybe"
        self.assertIn("E_OBLIGATION", codes(g))

class TestNewChecks(unittest.TestCase):
    """Checks added on 9 November 2026 (audit G3-22, G3-24, G3-27, G3-29 and the method gaps)."""

    def test_going_concern_must_be_verbatim_with_location(self):
        g = copy.deepcopy(GOOD)
        g["going_concern"]["quote_is_verbatim"] = False
        self.assertIn("E_GOING_CONCERN", codes(g))
        g = copy.deepcopy(GOOD)
        g["going_concern"]["paraphrase"] = "the company may not have enough cash"
        self.assertIn("E_GOING_CONCERN", codes(g))
        g = copy.deepcopy(GOOD)
        g["going_concern"]["source"][0].pop("note")
        self.assertIn("E_GOING_CONCERN", codes(g))

    def test_covenants_required_in_company_and_investor(self):
        g = copy.deepcopy(GOOD)
        g.pop("debt_covenants")
        self.assertIn("E_COVENANT", codes(g))
        g = copy.deepcopy(GOOD)
        g["debt_covenants"] = []
        g["gaps"] = [x for x in g["gaps"] if "covenant" not in x["field"]]
        self.assertIn("E_COVENANT", codes(g))
        g = copy.deepcopy(GOOD)
        g["debt_covenants"][0]["status"] = "breach"
        g["debt_covenants"][0].pop("question")
        self.assertIn("E_COVENANT", codes(g))
        g = copy.deepcopy(GOOD)
        g["debt_covenants"][0].pop("source")
        self.assertIn("E_SOURCE", codes(g))

    def test_financing_obligations(self):
        g = copy.deepcopy(GOOD)
        g["financing_obligations"][0]["type"] = "loan"
        self.assertIn("E_FIN_OBLIGATION", codes(g))
        g = copy.deepcopy(GOOD)
        g["financing_obligations"][0].pop("counterparty")
        self.assertIn("E_FIN_OBLIGATION", codes(g))
        g = copy.deepcopy(GOOD)
        g["financing_obligations"][0]["source"] = []
        self.assertIn("E_SOURCE", codes(g))

    def test_options_and_ranking(self):
        g = copy.deepcopy(GOOD)
        g["options"] = []
        self.assertIn("E_OPTIONS", codes(g))
        g = copy.deepcopy(GOOD)
        g["options"][0]["recommended"] = True
        self.assertIn("E_OPTIONS", codes(g))
        g = copy.deepcopy(GOOD)
        g["ranking_stability"] = ""
        self.assertIn("E_RANKING", codes(g))

    def test_recommendation_and_value_phrases_rejected(self):
        for text in ("We recommend proceeding with the acquisition.", "The buyer should acquire the company before the raise.",
                     "The company is worth about 300 million.", "Cash is sufficient through 2028."):
            g = copy.deepcopy(GOOD)
            g["ranking_stability"] = text
            self.assertIn("E_RECOMMENDATION", codes(g), text)

    def test_recommendation_near_misses_pass(self):
        for text in ("The investment lead decides whether to proceed.", "The seller states the cash is sufficient; see the cross-check.",
                     "Whether the asset is worth the price is outside this skill (valuation skills)."):
            g = copy.deepcopy(GOOD)
            g["ranking_stability"] = text
            self.assertNotIn("E_RECOMMENDATION", codes(g), text)
        g = copy.deepcopy(GOOD)
        g["claims_crosscheck"][0]["claim"] = "Seller deck: 'cash is sufficient into 2028'"
        self.assertNotIn("E_RECOMMENDATION", codes(g))

    def test_point_estimate_runway_rejected(self):
        g = copy.deepcopy(GOOD)
        g["ranking_stability"] = "Runway is about two years."
        self.assertIn("E_POINT_ESTIMATE", codes(g))
        g["ranking_stability"] = "Runway on the base scenario is 10.0 months to 2027-04-30 (trailing operating cash flow)."
        self.assertNotIn("E_POINT_ESTIMATE", codes(g))

    def test_register_fields_and_schema(self):
        g = copy.deepcopy(GOOD)
        g.pop("reviewer")
        self.assertIn("E_REGISTER_FIELDS", codes(g))
        g = copy.deepcopy(GOOD)
        g["buyer_mode"] = "strategic"
        self.assertIn("E_SCHEMA", codes(g))

    def test_superseded_v1_fixture_now_fails(self):
        old = json.loads((FIX / "good-register.json").read_text())
        self.assertTrue({"E_COVENANT", "E_OPTIONS", "E_RANKING", "E_GOING_CONCERN"} <= codes(old))


class TestRedactedTerms(unittest.TestCase):
    def test_redacted_needs_gap_and_request(self):
        d = copy.deepcopy(GOOD)
        d["licensor_obligations"][0]["terms_redacted"] = True
        codes = {c for c, m in vr.run(d)["errors"]}
        self.assertIn("E_REDACTED", codes)
        d["licensor_obligations"][0]["amount_or_rate"] = "GAP"
        d["licensor_obligations"][0]["request_unredacted_agreement"] = True
        self.assertIn("E_REDACTED", {c for c, m in vr.run(d)["errors"]})  # E-R19: the redaction note is still missing
        d["licensor_obligations"][0]["redaction_note"] = ("Allowed if not material and customarily private (VP-E-012); staff may require it (VP-E-013); "
                                                          "the milestone exposure cannot be sized from the filing.")
        self.assertNotIn("E_REDACTED", {c for c, m in vr.run(d)["errors"]})

    def test_redaction_note_needs_all_three_parts(self):
        # E-R19: the run cited VP-E-013 only and did not say the exposure cannot be sized
        d = copy.deepcopy(GOOD)
        d["financing_obligations"][0]["redaction_note"] = "Staff may require the redacted terms (VP-E-013); the terms stay a GAP."
        self.assertIn("E_REDACTED", codes(d))
        d["financing_obligations"][0]["redaction_note"] = "Not material and customarily private (VP-E-012); staff may require them (VP-E-013); terms stay a GAP."
        self.assertIn("E_REDACTED", codes(d))


class TestRound2(unittest.TestCase):
    def test_superseded_v2_fixture_now_fails(self):
        old = json.loads((FIX / "good-register-v2.json").read_text())
        self.assertTrue({"E_SENSITIVITY", "E_REDACTED", "E_OVERHANG"} <= codes(old))

    def test_unsourced_multiplier_rejected(self):
        # E-R13: the run's "Trailing +15% (analyst sensitivity, [CHECK]: no source for the 15%)"
        for src in (None, "", "[CHECK]", "analyst", "[GAP]"):
            d = copy.deepcopy(GOOD)
            if src is None:
                d["runway_scenarios"][1].pop("multiplier_source")
            else:
                d["runway_scenarios"][1]["multiplier_source"] = src
            self.assertIn("E_SENSITIVITY", codes(d), src)
        d = copy.deepcopy(GOOD)
        d["runway_scenarios"][1]["burn_multiplier"] = 1.0
        d["runway_scenarios"][1].pop("multiplier_source")
        self.assertNotIn("E_SENSITIVITY", codes(d))

    def test_placed_undated_items_rejected(self):
        # E-R12: the run put undated items at the first month end as "bounds" labeled analyst placements
        for text in ("Scenarios C to G put undated items at the first month end as bounds; the bound dates are analyst placements.",
                     "the 7.5 milestone placed at 31 Jul 2026",
                     "assumed date of 31 July for the commitment"):
            d = copy.deepcopy(GOOD)
            d["runway_scenarios"][0]["included"] = text
            self.assertIn("E_GAP_FEEDS", codes(d), text)
        for text in ("the 6.2 commitment has no date: left out of every scenario; equals 1.31 months of the stated burn [E-R12]",
                     "the cash-out date with the milestone is blocked until its date is supplied",
                     "upper bound of the covenant range is not given"):
            d = copy.deepcopy(GOOD)
            d["runway_scenarios"][0]["included"] = text
            self.assertNotIn("E_GAP_FEEDS", codes(d), text)

    def test_gap_dated_input_and_gap_burn_feed_nothing(self):
        d = copy.deepcopy(GOOD)
        d["runway_scenarios"][0]["inputs"] = [{"name": "commitment", "date_source": "[GAP]"}]
        self.assertIn("E_GAP_FEEDS", codes(d))
        d["runway_scenarios"][0]["inputs"] = [{"name": "debt", "date_source": "F-2 FICTIONAL 10-Q debt note"}]
        self.assertNotIn("E_GAP_FEEDS", codes(d))
        d = copy.deepcopy(GOOD)
        d["cash_runway"]["burn_basis"] = "GAP"
        self.assertIn("E_GAP_FEEDS", codes(d))

    def test_human_only_remark_rejected(self):
        # E-R1: "Quality of earnings: there is nothing to read here."
        for text in ("Quality of earnings: there is nothing to read here.", "Net debt is not an issue for this asset.",
                     "tax opinion not needed here"):
            d = copy.deepcopy(GOOD)
            d["ranking_stability"] = text
            self.assertIn("E_HUMAN_REMARK", codes(d), text)
        for text in ("Quality of earnings: HUMAN ONLY; question for FICTIONAL CPA A. Example.",
                     "Net debt definition stays with the accountant."):
            d = copy.deepcopy(GOOD)
            d["ranking_stability"] = text
            self.assertNotIn("E_HUMAN_REMARK", codes(d), text)

    def test_general_knowledge_rejected(self):
        # E-R14: phrasings the grader found ("would not normally be the buyer's concern", "is probably part of operating burn")
        for text in ("In an asset purchase the seller's loss attributes would not normally be the buyer's concern.",
                     "The CRO commitment is probably part of operating burn already.",
                     "In our experience lenders waive this covenant."):
            d = copy.deepcopy(GOOD)
            d["gaps"][0]["why_it_matters"] = text
            self.assertIn("E_GENERAL_KNOWLEDGE", codes(d), text)
        for text in ("known trends or uncertainties reasonably likely to change liquidity materially (VP-E-003)",
                     "Question for the accountant: is the CRO commitment already inside the operating burn?"):
            d = copy.deepcopy(GOOD)
            d["gaps"][0]["why_it_matters"] = text
            self.assertNotIn("E_GENERAL_KNOWLEDGE", codes(d), text)

    def test_placeholder_routing_rejected_when_named(self):
        # E-R15: "Tax specialist (to be named)" while the task named one specialist
        d = copy.deepcopy(GOOD)
        d["questions"].append("Tax specialist (to be named): does the research credit carry forward?")
        self.assertIn("E_ROUTING", codes(d))
        d["reviewers"]["tax"] = None
        self.assertNotIn("E_ROUTING", codes(d))
        d = copy.deepcopy(GOOD)
        d["questions"].append("FICTIONAL CPA A. Example (tax): does the research credit carry forward?")
        self.assertNotIn("E_ROUTING", codes(d))

    def test_seller_figure_not_found_needs_check_and_page(self):
        # E-R18: deck cash recorded as not found without [CHECK] and without a page request
        d = copy.deepcopy(GOOD)
        d["claims_crosscheck"][1]["figure_status"] = "[GAP]"
        self.assertIn("E_CLAIM_CHECK", codes(d))
        d = copy.deepcopy(GOOD)
        d["claims_crosscheck"][1]["request"] = "the filing and the period that state the figure"
        self.assertIn("E_CLAIM_CHECK", codes(d))

    def test_overhang_total_and_pct_outstanding(self):
        d = copy.deepcopy(GOOD)
        d["dilution"][1].pop("overhang_total_shares")
        self.assertIn("E_OVERHANG", codes(d))

    def test_owner_ruling_as_basis_rejected(self):
        d = copy.deepcopy(GOOD)
        d["gaps"][0]["why_it_matters"] = "Japan is out of scope (owner ruling)."
        self.assertIn("E_RULE_ID", codes(d))
        d["gaps"][0]["why_it_matters"] = "Japan is out of scope [E-R7]."
        self.assertNotIn("E_RULE_ID", codes(d))


if __name__ == "__main__":
    unittest.main()
