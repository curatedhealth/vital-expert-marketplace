"""Round 2b hardening: must-fail phrasings the round 2 validator missed, and near misses that must still pass.

Each banned phrasing is fictional and general; none names or mirrors a test case.
"""
import copy
import json
import unittest
from pathlib import Path

import runway as rw
import validate_register as vr

FIX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
GOOD = json.loads((FIX / "good-register-v4.json").read_text())  # v4 supersedes v3 (eval E-19 superseded by E-22, round 3)
GOOD_IN = json.loads((FIX / "good-runway-input-v3.json").read_text())


def codes_with(text, key="summary"):
    g = copy.deepcopy(GOOD)
    g[key] = text
    return {c for c, _ in vr.run(g)["errors"]}


class TextChecks(unittest.TestCase):
    def assert_fails(self, code, phrases):
        for t in phrases:
            self.assertIn(code, codes_with(t), t)

    def assert_passes(self, code, phrases):
        for t in phrases:
            self.assertNotIn(code, codes_with(t), t)

    def test_good_register_still_clean(self):
        self.assertEqual(vr.run(GOOD)["errors"], [])

    # E-R1, E-R5: certification phrasings
    def test_opinion_must_fail(self):
        self.assert_fails("E_OPINION_TEXT", [
            "The NOLs are fully usable by the buyer.", "Loss carryforwards remain fully available after closing.",
            "Tax losses will be preserved.", "There is no going-concern doubt.", "Going concern is not in question.",
            "Net debt stands at EUR 12 million.", "Earnings quality is high.", "The accounts give a true and fair view.",
            "Section 382 will not apply to this deal.", "No ownership change has occurred."])

    def test_opinion_near_miss_passes(self):
        self.assert_passes("E_OPINION_TEXT", [
            "Whether the losses are usable after the deal is a question for the named tax specialist [E-R5].",
            "The filing states substantial doubt (F-2, note 1).", "Warrants are carried at fair value (note 9).",
            "Net debt definition: HUMAN ONLY; question to the accountant."])

    def test_opinion_in_quoted_seller_claim_is_a_claim_not_a_view(self):
        g = copy.deepcopy(GOOD)
        g["claims_crosscheck"][0]["claim"] = "Seller deck: the NOLs are fully usable"
        self.assertNotIn("E_OPINION_TEXT", {c for c, _ in vr.run(g)["errors"]})

    # E-R1: remarks on human-only fields
    def test_human_remark_must_fail(self):
        self.assert_fails("E_HUMAN_REMARK", [
            "Quality of earnings: n/a", "QoE: nothing to read here.", "Nothing to read here on quality of earnings.",
            "Tax opinion - not applicable.", "Net debt definition: clean", "QoE looks fine."])

    def test_human_remark_near_miss_passes(self):
        self.assert_passes("E_HUMAN_REMARK", [
            "Quality of earnings: HUMAN ONLY.", "QoE: HUMAN ONLY; the named accountant reviews.",
            "Net debt definition is a question for the accountant."])

    # E-R14: general-knowledge statements
    def test_general_knowledge_must_fail(self):
        self.assert_fails("E_GENERAL_KNOWLEDGE", [
            "Such contracts typically include a termination fee.", "Royalty financings usually carry a cap of 2x.",
            "In general, regulators accept this.", "It is common for licensors to require consent.",
            "We would expect the CRO costs to be in operating burn.", "Market practice is a 3x cap.",
            "This is standard for synthetic royalties.", "Generally the licensor consents."])

    def test_general_knowledge_near_miss_passes(self):
        self.assert_passes("E_GENERAL_KNOWLEDGE", [
            "Financial statements prepared under generally accepted accounting principles (F-2).",
            "Common stock outstanding 41,200,000 shares; general and administrative costs per the 10-Q.",
            "Redaction is allowed when the information is not material and is customarily treated as private or confidential (VP-E-012).",
            "Expected inflow, undated, left out of every scenario [E-R12]."])

    def test_general_knowledge_as_question_to_named_person_passes(self):
        g = copy.deepcopy(GOOD)
        g["questions"].append("FICTIONAL CPA A. Example (accountant): is a 3x cap usual for this kind of royalty financing, and what does the agreement say?")
        self.assertNotIn("E_GENERAL_KNOWLEDGE", {c for c, _ in vr.run(g)["errors"]})
        g["questions"].append("Royalty financings usually carry a cap of 2x.")
        self.assertIn("E_GENERAL_KNOWLEDGE", {c for c, _ in vr.run(g)["errors"]})

    # E-R12: placement of undated items
    def test_placement_must_fail(self):
        self.assert_fails("E_GAP_FEEDS", [
            "The placement is treated as received at month 1.", "We assume the payment lands at the first month end.",
            "The milestone is slotted into month 3.", "Pinned to 2027-06-30 for illustration.",
            "Placed at the first month end as an upper bound.", "Not shown at month 1 but placed at month 2 as a bound.",
            "Placed in month 1 of the base case."])

    def test_placement_negated_rule_statement_passes(self):
        self.assert_passes("E_GAP_FEEDS", [
            "The undated placement is never placed at an assumed date [E-R12].",
            "The inflow is not treated as received in any scenario [E-R12].",
            "Scheduled debt repayment of 20 on 2027-03-31 is included (F-6)."])

    # E-R10, E-R16: recommendations, value, sufficiency
    def test_recommendation_must_fail(self):
        self.assert_fails("E_RECOMMENDATION", [
            "We suggest the buyer proceeds.", "We advise walking away.", "The asset is valued at USD 40 million.",
            "A fair price would be EUR 3.00 per share.", "Cash suffices to reach data readout.",
            "There is enough cash to fund operations into 2028.", "The company has sufficient cash to reach the readout.",
            "The investor should not pay more than the last round."])

    def test_recommendation_near_miss_passes(self):
        self.assert_passes("E_RECOMMENDATION", [
            "The filing states the company has sufficient cash to fund operations for at least 12 months (F-2).",
            "Management believes cash is sufficient into 2028; recorded as a seller claim to cross-check.",
            "Ask the accountant whether cash is sufficient to fund the next 12 months.",
            "The placement at EUR 3.00 per share is from the announcement (F-4).",
            "Price and deal value are a decision of the BD head or investment lead [AG-13]."])

    # E-R3, E-R8: single-figure runway
    def test_point_estimate_must_fail(self):
        self.assert_fails("E_POINT_ESTIMATE", [
            "Runway of ~18 months.", "About 18 months of runway.", "Runway: c. 18 months.", "Runway is nearly two years."])

    def test_point_estimate_near_miss_passes(self):
        self.assert_passes("E_POINT_ESTIMATE", [
            "Runway 10.0 months in the base scenario (runway.py; burn basis operating_cash_flow_trailing, F-2).",
            "Months from the filing date to cash-out: 8.64 (runway.py)."])

    # E-R22: derived figures
    def test_derived_must_fail(self):
        self.assert_fails("E_DERIVED", ["2.3 to 2.7 months at risk if the CRO extension is paid.", "About 3 months lost under the covenant."])

    def test_derived_near_miss_passes(self):
        self.assert_passes("E_DERIVED", [
            "Base minus covenant scenario: 14.39 - 11.74 = 2.65 months shorter [E-R22].",
            "The covenant scenario is 0.67 months shorter than the base (10.0 minus 9.33) [E-R22]."])

    # E-R11: owner ruling as a basis
    def test_rule_id_must_fail(self):
        self.assert_fails("E_RULE_ID", ["Scope per the owner's ruling.", "As the owner decided, US and EU only.", "US and EU only (owner decision)."])

    def test_rule_id_near_miss_passes(self):
        self.assert_passes("E_RULE_ID", ["US and EU only [E-R7].", "The decision owner signs the register."])


class StructuredChecks(unittest.TestCase):
    def errs(self, g):
        return {c for c, _ in vr.run(g)["errors"]}

    # E-R13: sensitivity source must name where the step comes from
    def test_sensitivity_agent_choice_rejected(self):
        for src in ("analyst assumption (15 percent)", "sensible stress step", "our judgment", "illustrative downside", "typical stress"):
            g = copy.deepcopy(GOOD)
            g["runway_scenarios"][1]["multiplier_source"] = src
            self.assertIn("E_SENSITIVITY", self.errs(g), src)

    def test_sensitivity_real_sources_pass(self):
        for src in ("requested by the buyer at intake (task: 'a scenario with burn 25 percent higher')",
                    "input field supplied with the request, set by the buyer, not by the agent",
                    "FICTIONAL management budget downside case, data-room item 4.2 (input)",
                    "requested by the investor at intake: a conservative case"):
            g = copy.deepcopy(GOOD)
            g["runway_scenarios"][1]["multiplier_source"] = src
            self.assertNotIn("E_SENSITIVITY", self.errs(g), src)

    # E-R3, E-R12: a GAP burn feeds no runway, numeric or as text
    def test_gap_burn_numeric_string_rejected(self):
        g = copy.deepcopy(GOOD)
        g["cash_runway"]["burn_basis"] = "GAP"
        for r in g["runway_scenarios"]:
            r["runway_months"] = "about 10"
        self.assertIn("E_GAP_FEEDS", self.errs(g))
        for r in g["runway_scenarios"]:
            r["runway_months"] = "GAP: blocked; no comparison with the 12-month horizon until a sourced monthly burn is supplied [E-R3]"
        self.assertNotIn("E_GAP_FEEDS", self.errs(g))

    # E-R15: routing
    def test_routing_new_placeholders_rejected(self):
        for q in ("Ask the tax specialist (TBD) about Section 382.", "Tax specialist (to be appointed): Section 172 years?",
                  "[name] (tax): has an ownership change occurred?"):
            g = copy.deepcopy(GOOD)
            g["questions"].append(q)
            self.assertIn("E_ROUTING", self.errs(g), q)

    def test_routing_tax_topic_without_word_tax(self):
        g = copy.deepcopy(GOOD)
        g["reviewers"] = {"accountant": None, "tax": "FICTIONAL B. Example", "counsel": None}
        g["questions"].append("Specialist (to be named): has a Section 382 ownership change occurred?")
        self.assertIn("E_ROUTING", self.errs(g))

    def test_routing_counsel_placeholder(self):
        g = copy.deepcopy(GOOD)
        g["reviewers"]["counsel"] = "FICTIONAL C. Example"
        g["questions"].append("Counsel (TBD): does the change-of-control clause apply?")
        self.assertIn("E_ROUTING", self.errs(g))

    def test_routing_unnamed_role_placeholder_is_allowed(self):
        g = copy.deepcopy(GOOD)
        g["reviewers"] = {"accountant": "FICTIONAL A. Example", "tax": "to be named", "counsel": None}
        g["questions"].append("Tax specialist (to be named; a [GAP] in open items): Section 382 ownership change?")
        self.assertNotIn("E_ROUTING", self.errs(g))
        g["questions"].append("Counsel (unassigned): does the change-of-control clause apply?")
        self.assertNotIn("E_ROUTING", self.errs(g))

    # E-R9, E-R19: redacted financing terms
    def test_redacted_financing_rate_must_be_gap(self):
        g = copy.deepcopy(GOOD)
        g["financing_obligations"][0]["rate_or_cap"] = "9 percent of net sales"
        self.assertIn("E_REDACTED", self.errs(g))
        g = copy.deepcopy(GOOD)
        g["financing_obligations"][0]["request_unredacted_agreement"] = False
        self.assertIn("E_REDACTED", self.errs(g))

    def test_redacted_financing_gap_passes(self):
        g = copy.deepcopy(GOOD)
        g["financing_obligations"][0]["rate_or_cap"] = "[GAP] rate redacted in Exhibit 10.4"
        self.assertNotIn("E_REDACTED", self.errs(g))


class RunwayChecks(unittest.TestCase):
    def tax_input(self, framework, jurisdiction=None):
        inp = copy.deepcopy(GOOD_IN)
        inp["mode"] = "company"
        inp["reporting_framework"] = framework
        inp["tax"] = {"net_operating_losses_present": True, "ownership_shift_points_3y": 30, "transaction_shift_points": 30}
        if jurisdiction is not None:
            inp["tax"]["jurisdiction"] = jurisdiction
        return rw.run(inp)["tax"]

    def rule_ids(self, tax):
        return {f.get("rule") for f in tax["flags"] if isinstance(f, dict)}

    def test_ifrs_reporter_gets_no_us_tax_flags(self):
        tax = self.tax_input("IFRS")
        self.assertFalse({"TAX-382-OWNERSHIP-50PT", "TAX-172-NOL-80PCT"} & self.rule_ids(tax))
        self.assertTrue(any(g["field"] == "tax.jurisdiction" and g["rule"] == "E-R7" for g in tax["gaps"]))

    def test_eu_member_state_jurisdiction_gets_no_us_tax_flags(self):
        tax = self.tax_input("US", "Netherlands")
        self.assertFalse(self.rule_ids(tax) & {"TAX-382-OWNERSHIP-50PT", "TAX-172-NOL-80PCT"})

    def test_us_flags_kept_for_us_filer_and_for_ifrs_with_us_jurisdiction(self):
        for fw, j in (("US", None), ("IFRS", "US")):
            ids = self.rule_ids(self.tax_input(fw, j))
            self.assertTrue({"TAX-382-OWNERSHIP-50PT", "TAX-172-NOL-80PCT"} <= ids, (fw, j))

    def test_investor_padding_with_repeated_definition_rejected(self):
        inp = copy.deepcopy(GOOD_IN)
        inp["mode"] = "investor"
        inp.pop("tax", None)
        inp["scenarios"] = [{"name": "base"}, {"name": "base again"}, {"name": "trailing"}]
        with self.assertRaises(rw.InputError) as cm:
            rw.run(inp)
        self.assertEqual(cm.exception.code, "E_INVESTOR")

    def test_investor_three_distinct_definitions_pass(self):
        inp = copy.deepcopy(GOOD_IN)
        inp["mode"] = "investor"
        inp["scenarios"] = [{"name": "base"}, {"name": "with expected inflows", "include_expected_inflows": True},
                            {"name": "budget", "burn_multiplier": 0.8, "multiplier_source": "requested by the investor at intake"}]
        self.assertEqual(len(rw.run(inp)["runway"]["scenarios"]), 3)


if __name__ == "__main__":
    unittest.main()
