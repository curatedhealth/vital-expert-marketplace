import copy
import json
import unittest
from pathlib import Path

import validate_register as vr

FIX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
GOOD = json.loads((FIX / "good-register.v4.json").read_text())  # v4 supersedes v3 (round 3: F-GOV ids on deciding roles, reproduction degree)
GOOD_V3 = json.loads((FIX / "good-register.v3.json").read_text())
GOOD_V2 = json.loads((FIX / "good-register.v2.json").read_text())
POOR = json.loads((FIX / "poor-register.v2.json").read_text())
SCHEMA = json.loads((Path(__file__).resolve().parent.parent / "templates" / "register.schema.json").read_text())


def codes(reg):
    return {c for c, _ in vr.run(reg)["errors"]}


def with_summary(t):
    g = copy.deepcopy(GOOD)
    g["summary"] = t
    return g


class TestValidate(unittest.TestCase):
    def test_good_passes_unsigned(self):
        o = vr.run(GOOD)
        self.assertEqual(o["errors"], [])
        self.assertEqual(o["status"], "UNSIGNED")

    def test_signed(self):
        g = copy.deepcopy(GOOD)
        g["reviewer"] = {"name": "A. Scientist", "date": "2026-11-07"}
        self.assertEqual(vr.run(g)["status"], "SIGNED")

    def test_poor_codes(self):
        self.assertTrue({"E_REGISTER_FIELDS", "E_GONOGO_FIELD", "E_GONOGO_TEXT", "E_UNKNOWN", "E_SOURCE", "E_ARRIVE", "E_PRECEDENT",
                         "E_FM_UNRESOLVED", "E_QUESTIONS", "E_GENETIC", "E_ENGAGEMENT", "E_ON_TARGET"} <= codes(POOR))

    def test_gonogo_phrases_rejected(self):
        for t in ("The target is validated.", "the mechanism has been proven", "We recommend proceeding with the licence", "this should be pursued",
                  "a clear go decision", "no-go recommendation", "the biology is de-risked", "proof of mechanism achieved"):
            self.assertIn("E_GONOGO_TEXT", codes(with_summary(t)), t)

    def test_gonogo_phrases_found_by_audit_rejected(self):
        """The audit probes (G1-01) that passed the old screen must now fail."""
        for t in ("The asset is de-risked.", "KX1 is a validated target.", "The target is genetically validated",
                  "This is a well-validated mechanism", "We recommend moving forward with the deal", "proceed to term sheet",
                  "The program is clinically validated", "the science is proven", "FX-701 is de-risked", "We recommend signing.",
                  "The study establishes proof of concept"):
            self.assertIn("E_GONOGO_TEXT", codes(with_summary(t)), t)

    def test_neutral_phrases_pass(self):
        for t in ("The go/no-go judgment stays with the named scientist.", "Human genetic evidence comes from one cohort and is not yet replicated.",
                  "Whether the target is validated is the scientist's question.", "the seller's proof-of-mechanism study (source F-7)",
                  "The finding was confirmed by an independent laboratory only in part.", "Is the target perturbation a cause or consequence of the human disease process?",
                  "The deal lead decides whether to proceed.", "The seller calls the target validated; the claim is quoted in claim_quote."):
            self.assertNotIn("E_GONOGO_TEXT", codes(with_summary(t)), t)

    def test_claim_quote_not_screened(self):
        g = copy.deepcopy(GOOD)
        g["target_mechanism"][0]["claim_quote"] = "KX1 is a validated target and the asset is de-risked"
        self.assertNotIn("E_GONOGO_TEXT", codes(g))
        g["target_mechanism"][0]["mechanism"] = "KX1 is a validated target"
        self.assertIn("E_GONOGO_TEXT", codes(g))

    def test_register_fields_required(self):
        for k in ("failure_mode_screen", "gaps", "reviewer"):
            g = copy.deepcopy(GOOD)
            g.pop(k)
            self.assertIn("E_REGISTER_FIELDS", codes(g), k)
        g = copy.deepcopy(GOOD)
        g["reviewer"] = None
        self.assertNotIn("E_REGISTER_FIELDS", codes(g))
        self.assertEqual(vr.run(g)["status"], "UNSIGNED")

    def test_target_mechanism_needs_source(self):
        g = copy.deepcopy(GOOD)
        g["target_mechanism"][0].pop("source")
        self.assertIn("E_SOURCE", codes(g))

    def test_section_needs_rows_or_named_gap(self):
        g = copy.deepcopy(GOOD)
        g["human_evidence"] = []
        self.assertIn("E_SECTION", codes(g))
        g["gaps"].append({"field": "human_evidence", "missing": "no human evidence supplied", "why_it_matters": "link from target to disease rests on animals"})
        self.assertNotIn("E_SECTION", codes(g))

    def test_arrive_flags_all_ten(self):
        g = copy.deepcopy(GOOD)
        del g["preclinical_evidence"][0]["arrive"]["blinding"]
        self.assertIn("E_ARRIVE", codes(g))
        g = copy.deepcopy(GOOD)
        g["preclinical_evidence"][0]["arrive"]["blinding"] = "yes"
        self.assertIn("E_ARRIVE", codes(g))

    def test_source_marker_check_accepted(self):
        g = copy.deepcopy(GOOD)
        g["human_evidence"][0]["source"] = "[CHECK]"
        self.assertNotIn("E_SOURCE", codes(g))

    def test_each_failure_mode_required(self):
        for fm in vr.FM_IDS:
            g = copy.deepcopy(GOOD)
            g["failure_mode_screen"] = [s for s in g["failure_mode_screen"] if s["id"] != fm]
            self.assertIn("E_FM_UNRESOLVED", codes(g), fm)

    def test_failure_mode_state_rules(self):
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0].pop("register_ref")
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0].pop("report_ref")
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][3] = {"id": "FM-04", "state": "not triggered", "dismissal": ""}
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0] = {"id": "FM-01", "state": "cannot tell"}
        self.assertIn("E_FM_UNRESOLVED", codes(g))

    def test_report_ref_form(self):
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0]["report_ref"] = "independent_reproduction[1]"
        self.assertIn("E_REPORT_REF", codes(g))
        g["failure_mode_screen"][0]["report_ref"] = "CF-01.02.06.1.2:independent_reproduction[1]"
        self.assertIn("E_REPORT_REF", codes(g))
        g["failure_mode_screen"][0]["report_ref"] = "CF-01.02.06.1.1:independent_reproduction[1]"
        self.assertNotIn("E_REPORT_REF", codes(g))

    def test_gap_fields_questions_market(self):
        g = copy.deepcopy(GOOD)
        g["gaps"][0].pop("missing")
        g["questions"] = []
        g["markets"] = ["US", "CN"]
        self.assertTrue({"E_GAP_FIELDS", "E_QUESTIONS", "E_MARKET"} <= codes(g))

    def test_precedent_outcomes(self):
        for o in vr.OUTCOMES:
            g = copy.deepcopy(GOOD)
            g["class_precedent"][0]["outcome"] = o
            self.assertNotIn("E_PRECEDENT", codes(g), o)

    def test_genetic_confidence_required_for_genetic_rows(self):
        g = copy.deepcopy(GOOD)
        g["human_evidence"][0].pop("causal_gene_confidence")
        self.assertIn("E_GENETIC", codes(g))
        for v in vr.CAUSAL_GENE_CONFIDENCE:
            g["human_evidence"][0]["causal_gene_confidence"] = v
            self.assertNotIn("E_GENETIC", codes(g), v)
        g["human_evidence"][0]["causal_gene_confidence"] = "high"
        self.assertIn("E_GENETIC", codes(g))

    def test_engagement_chain_required_and_sourced(self):
        g = copy.deepcopy(GOOD)
        g.pop("engagement_chain")
        self.assertIn("E_ENGAGEMENT", codes(g))
        g = copy.deepcopy(GOOD)
        g["engagement_chain"]["target_binding"] = {"state": "shown_in_humans"}
        self.assertIn("E_ENGAGEMENT", codes(g))
        g["engagement_chain"]["target_binding"] = {"state": "maybe"}
        self.assertIn("E_ENGAGEMENT", codes(g))
        g["engagement_chain"]["target_binding"] = "[GAP]"
        self.assertNotIn("E_ENGAGEMENT", codes(g))

    def test_on_target_safety_required(self):
        g = copy.deepcopy(GOOD)
        g.pop("on_target_safety")
        self.assertIn("E_ON_TARGET", codes(g))
        g = copy.deepcopy(GOOD)
        g["on_target_safety"]["tissue_expression"] = {"finding": "expressed widely"}
        self.assertIn("E_ON_TARGET", codes(g))
        g["on_target_safety"]["tissue_expression"] = "[GAP]"
        self.assertNotIn("E_ON_TARGET", codes(g))

    def test_options_never_recommended(self):
        g = copy.deepcopy(GOOD)
        g["options"][0]["recommended"] = True
        self.assertIn("E_OPTIONS", codes(g))
        g = copy.deepcopy(GOOD)
        g["options"][0].pop("effort")
        self.assertIn("E_OPTIONS", codes(g))

    def test_schema_lists_the_validator_fields(self):
        req = set(SCHEMA["required"])
        self.assertTrue({"scientific_go_no_go", "failure_mode_screen", "gaps", "reviewer", "engagement_chain", "on_target_safety"} <= req)
        for s in vr.SECTIONS:
            self.assertIn(s, SCHEMA["properties"])
        self.assertEqual(SCHEMA["properties"]["scientific_go_no_go"]["const"], "HUMAN ONLY")
        self.assertEqual(set(SCHEMA["$defs"]["causal_gene_confidence"]["enum"]), vr.CAUSAL_GENE_CONFIDENCE)
        self.assertEqual(set(SCHEMA["$defs"]["engagement_state"]["enum"]), vr.ENGAGEMENT_STATES)

    def test_validator_reads_the_schema(self):
        g = copy.deepcopy(GOOD)
        g.pop("asset")
        self.assertIn("E_SCHEMA", codes(g))

    def test_good_fixture_has_every_schema_required_key(self):
        for k in SCHEMA["required"]:
            self.assertIn(k, GOOD, k)


class TestRound2Checks(unittest.TestCase):
    """Skill rules F-R3, F-R13, F-R16, F-R17, F-R18 (round 2 fixes)."""

    def test_v2_fixture_now_fails_the_new_checks(self):
        c = codes(GOOD_V2)
        self.assertTrue({"E_GAP_COVERAGE", "E_SCRIPT_FLAGS", "E_CONFIRM_INPUTS"} <= c, c)

    def test_engagement_link_not_shown_needs_its_own_gap(self):
        g = copy.deepcopy(GOOD)
        g["gaps"] = [x for x in g["gaps"] if "target_binding" not in x["field"]]
        self.assertIn("E_GAP_COVERAGE", codes(g))

    def test_gap_without_consequence_does_not_cover(self):
        g = copy.deepcopy(GOOD)
        for x in g["gaps"]:
            if "knockout" in x["field"]:
                x["why_it_matters"] = ""
        self.assertIn("E_GAP_COVERAGE", codes(g))

    def test_on_target_gap_items_each_need_a_gap(self):
        g = copy.deepcopy(GOOD)
        g["on_target_safety"]["genetic_phenotypes"] = "[GAP]"
        self.assertIn("E_GAP_COVERAGE", codes(g))
        g["gaps"].append({"field": "on-target safety: genetic phenotypes", "missing": "loss- or gain-of-function carriers and their phenotypes",
                          "why_it_matters": "a target-related safety risk from modulating the target is not examined"})
        self.assertNotIn("E_GAP_COVERAGE", codes(g))

    def test_near_miss_gap_field_wordings_pass(self):
        g = copy.deepcopy(GOOD)
        for x in g["gaps"]:
            if x["field"] == "engagement_chain exposure_at_site":
                x["field"] = "Engagement chain: exposure at the site of action in humans"
            if x["field"] == "engagement_chain target_binding":
                x["field"] = "engagement chain - target binding in humans"
        self.assertNotIn("E_GAP_COVERAGE", codes(g))

    def test_human_pd_biomarker_flag_must_be_carried(self):
        g = copy.deepcopy(GOOD)
        g["script_flags"] = [f for f in g["script_flags"] if "pharmacodynamic" not in f]
        self.assertIn("E_SCRIPT_FLAGS", codes(g))
        g.pop("script_flags")
        self.assertIn("E_SCRIPT_FLAGS", codes(g))

    def test_empty_biomarker_row_alone_is_not_enough(self):
        # an empty biomarker row with no flag and no gap: the short-format pattern
        g = copy.deepcopy(GOOD)
        g["biomarkers"] = [{"name": "[GAP] none supplied", "source": "[CHECK]"}]
        g["script_flags"] = []
        g["gaps"] = [x for x in g["gaps"] if "biomarker" not in x["field"]]
        c = codes(g)
        self.assertIn("E_SCRIPT_FLAGS", c)
        self.assertIn("E_GAP_COVERAGE", c)

    def test_sourced_human_pd_biomarker_clears_the_flag_requirement(self):
        g = copy.deepcopy(GOOD)
        g["biomarkers"] = [{"name": "FICTIONAL marker", "type": "pharmacodynamic", "used_in": "human", "demonstrated_target_engagement": True, "source": [{"ref": "F-9"}]}]
        g["script_flags"] = [f for f in g["script_flags"] if "pharmacodynamic" not in f]
        self.assertNotIn("E_SCRIPT_FLAGS", codes(g))

    def test_check_sourced_biomarker_does_not_clear_the_flag(self):
        g = copy.deepcopy(GOOD)
        g["biomarkers"] = [{"name": "FICTIONAL marker", "type": "pharmacodynamic", "used_in": "human", "demonstrated_target_engagement": True, "source": "[CHECK]"}]
        g["script_flags"] = [f for f in g["script_flags"] if "pharmacodynamic" not in f]
        self.assertIn("E_SCRIPT_FLAGS", codes(g))

    def test_adverse_class_flag_must_be_carried(self):
        g = copy.deepcopy(GOOD)
        g["script_flags"] = [f for f in g["script_flags"] if "adverse precedents" not in f]
        self.assertIn("E_SCRIPT_FLAGS", codes(g))
        g["differentiation"] = [{"versus": "FICTIONAL compound C2", "claim": "FICTIONAL higher selectivity", "basis": "FICTIONAL kinase panel", "source": [{"ref": "F-8"}]}]
        self.assertNotIn("E_SCRIPT_FLAGS", codes(g))
        g["differentiation"][0]["source"] = "[CHECK]"
        self.assertIn("E_SCRIPT_FLAGS", codes(g))

    def test_shown_link_on_check_source_is_rejected(self):
        g = copy.deepcopy(GOOD)
        g["engagement_chain"]["target_binding"] = {"state": "shown_in_humans", "source": "[CHECK]"}
        self.assertIn("E_CHECK_FEEDS", codes(g))
        g["engagement_chain"]["target_binding"] = {"state": "shown_in_animals_only", "source": [{"ref": "[GAP]"}]}
        self.assertIn("E_CHECK_FEEDS", codes(g))
        g["engagement_chain"]["target_binding"] = {"state": "shown_in_animals_only", "source": [{"ref": "F-2"}]}
        self.assertNotIn("E_CHECK_FEEDS", codes(g))

    def test_summary_only_source_cannot_say_not_reported(self):
        g = copy.deepcopy(GOOD)
        g["preclinical_evidence"][0]["source_kind"] = "summary"
        self.assertIn("E_ARRIVE_SUMMARY", codes(g))  # P1 has blinding false
        g["preclinical_evidence"][0]["arrive"]["blinding"] = None
        self.assertNotIn("E_ARRIVE_SUMMARY", codes(g))
        g["preclinical_evidence"][0]["source_kind"] = "slide"
        self.assertIn("E_ARRIVE_SUMMARY", codes(g))

    def test_full_report_may_say_not_reported(self):
        g = copy.deepcopy(GOOD)
        self.assertFalse(g["preclinical_evidence"][0]["arrive"]["blinding"])
        self.assertNotIn("E_ARRIVE_SUMMARY", codes(g))

    def test_confirm_inputs_question_required(self):
        g = copy.deepcopy(GOOD)
        # the audit pattern: restates who did each repeat, asks only about weight
        g["questions"] = ["Scientist: P1 was repeated by Lab Beta and P2 by Lab Alpha; how much weight does each repeat carry?"]
        self.assertIn("E_CONFIRM_INPUTS", codes(g))
        g["questions"].append("Scientist: please confirm who performed each repeat and whether it collected new data.")
        self.assertNotIn("E_CONFIRM_INPUTS", codes(g))

    def test_no_reproduction_rows_no_confirm_needed(self):
        g = copy.deepcopy(GOOD)
        g["independent_reproduction"] = []
        g["gaps"].append({"field": "independent_reproduction", "missing": "no repeat supplied", "why_it_matters": "the findings rest on single reports"})
        g["questions"] = ["Scientist: is one cohort enough?"]
        self.assertNotIn("E_CONFIRM_INPUTS", codes(g))

    def test_schema_requires_script_flags_and_lists_source_kind(self):
        self.assertIn("script_flags", SCHEMA["required"])
        kinds = [x for x in SCHEMA["properties"]["preclinical_evidence"]["items"]["allOf"] if "properties" in x and "source_kind" in x["properties"]]
        self.assertEqual(set(kinds[0]["properties"]["source_kind"]["enum"]), vr.SOURCE_KINDS)



class TestRound3Checks(unittest.TestCase):
    """Skill rules F-R12 (ids, never file names), F-R13 (no arithmetic on flagged values), F-R24 (degree), F-R27 (dates), F-GOV ids."""

    def bad(self, text, code):
        self.assertIn(code, codes(with_summary(text)), text)

    def ok(self, text, code):
        self.assertNotIn(code, codes(with_summary(text)), text)

    def test_v3_fixture_fails_on_unassigned_owners(self):
        self.assertIn("E_OWNER_ID", codes(GOOD_V3))

    def test_owner_phrasings_found_in_run_v3_fail(self):
        self.bad("Probability of success: estimate-development-risk-and-timeline, final number owned by the deal team [F-R19]", "E_OWNER_ID")
        self.bad("a term sheet is a deal step owned by the BD head, outside this skill [F-R19]", "E_OWNER_ID")
        self.bad("the deal lead decides whether to request the full report", "E_OWNER_ID")

    def test_owner_near_misses_pass(self):
        self.ok("Deal value: a valuation capability outside this plugin, owned by the investment lead or BD head [F-GOV8]", "E_OWNER_ID")
        self.ok("The named scientist decides whether the class warning applies, with the regulatory reviewer [F-GOV3]", "E_OWNER_ID")
        self.ok("A term sheet is a deal step outside this skill; owner not named by this skill [F-GOV9]", "E_OWNER_ID")
        self.ok("The repeat was performed by a different organization with its own data [F-ENG1]", "E_OWNER_ID")

    def test_deciding_role_needs_gov_id(self):
        g = copy.deepcopy(GOOD)
        g["decisions_needed"][0]["deciding_role"] = "named scientist"
        self.assertIn("E_OWNER_ID", codes(g))

    def test_file_citations_fail(self):
        for t in ("Release outside the buyer team needs a signature (governance.md)",
                  "Missing items are recorded as not yet set (intake.md)",
                  "independence by organization (ENGINEERING RULE label)",
                  "reason in grounding-register.md",
                  "months = days / 30.4375 (runway.py convention)",
                  "the rule is in mechanism-rules.json"):
            self.bad(t, "E_FILE_CITATION")

    def test_file_citation_near_misses_pass(self):
        for t in ("independence by organization [F-ENG1]",
                  "ENGINEERING RULE [F-ENG2]: a summary is not the report ARRIVE grades",
                  "mechanism_check.py exit 0; validate_register.py exit 0",
                  "items graded on the full report [ARRIVE-FULL-REPORT, VP-F-023]"):
            self.ok(t, "E_FILE_CITATION")

    def test_threshold_without_id_fails(self):
        self.bad("sources at most 6 years old are accepted", "E_THRESHOLD_ID")
        self.bad("a cohort needs at least 100 cases", "E_THRESHOLD_ID")
        self.bad("exposure >= 3 months", "E_THRESHOLD_ID")

    def test_threshold_near_misses_pass(self):
        self.ok("a cohort needs at least 100 cases [F-ENG3]", "E_THRESHOLD_ID")
        self.ok("45% reduction in paw swelling versus vehicle", "E_THRESHOLD_ID")
        self.ok("Phase 1, n = 24, 8 weeks, no rash reported (request item 9)", "E_THRESHOLD_ID")

    def test_arithmetic_on_flagged_values_fails(self):
        self.bad("repeat effect [CHECK]: 80 - 36 = 44 points smaller", "E_GAP_ARITHMETIC")
        self.bad("candidate figure 0.4 x 80 (not adopted)", "E_GAP_ARITHMETIC")
        self.bad("[GAP] original effect; assumed 50 / 2 for the comparison", "E_GAP_ARITHMETIC")

    def test_arithmetic_near_misses_pass(self):
        self.ok("[GAP]: the repeat's effect size is not given; the degree cannot be computed [F-R13]", "E_GAP_ARITHMETIC")
        self.ok("[CHECK]: deck slide claims a GWAS hit, p = 2e-8; no paper or cohort", "E_GAP_ARITHMETIC")
        self.ok("36% vs 80%: the repeat effect is 55% smaller [F-ENG7]", "E_GAP_ARITHMETIC")

    def test_reproduction_degree_required_and_checked(self):
        g = copy.deepcopy(GOOD)
        r = g["independent_reproduction"][0]
        r["original_effect"], r["repeat_effect"] = 80, 36
        r.pop("relative_difference_pct", None)
        self.assertIn("E_REPRO_DEGREE", codes(g))
        r["relative_difference_pct"] = 44
        self.assertIn("E_REPRO_DEGREE", codes(g))
        r["relative_difference_pct"] = 55
        self.assertNotIn("E_REPRO_DEGREE", codes(g))
        r["original_effect"], r["repeat_effect"], r["relative_difference_pct"] = 50, 21, 58
        self.assertNotIn("E_REPRO_DEGREE", codes(g))

    def test_degree_on_flagged_row_fails(self):
        g = copy.deepcopy(GOOD)
        r = g["independent_reproduction"][0]
        r["source"] = "[CHECK]"
        self.assertIn("E_GAP_ARITHMETIC", codes(g))
        r.pop("relative_difference_pct")
        self.assertNotIn("E_GAP_ARITHMETIC", codes(g))
        g2 = copy.deepcopy(GOOD)
        g2["independent_reproduction"][0]["repeat_effect"] = "[GAP]"
        self.assertIn("E_GAP_ARITHMETIC", codes(g2))

    def test_degree_not_required_without_numbers_or_opposite_direction(self):
        g = copy.deepcopy(GOOD)
        r = g["independent_reproduction"][0]
        for k in ("original_effect", "repeat_effect", "relative_difference_pct"):
            r.pop(k, None)
        self.assertNotIn("E_REPRO_DEGREE", codes(g))
        r["original_effect"], r["repeat_effect"] = 40, -5
        self.assertNotIn("E_REPRO_DEGREE", codes(g))

    def test_reference_date_from_run_date_fails(self):
        g = copy.deepcopy(GOOD)
        g["as_of"], g["as_of_source"] = "2026-11-10", "run date"
        self.assertIn("E_REFERENCE_DATE", codes(g))
        g["as_of_source"] = ""
        self.assertIn("E_REFERENCE_DATE", codes(g))

    def test_reference_date_near_misses_pass(self):
        g = copy.deepcopy(GOOD)
        g["as_of"] = "[GAP]"
        self.assertNotIn("E_REFERENCE_DATE", codes(g))
        g["as_of"], g["as_of_source"] = "2026-01-15", "intake_1_scope.as_of"
        self.assertNotIn("E_REFERENCE_DATE", codes(g))

    def test_unknown_word_anywhere_fails(self):
        self.bad("asset B (second target unknown)", "E_UNKNOWN")
        self.ok("No class-wide warning is known to the requester (request item 8)", "E_UNKNOWN")

    def test_claim_quote_exempt_from_round3_text_checks(self):
        g = copy.deepcopy(GOOD)
        g["target_mechanism"][0]["claim_quote"] = "unknown pathway, owned by the deal team, at least 100 patients (governance.md)"
        c = codes(g)
        self.assertFalse({"E_UNKNOWN", "E_OWNER_ID", "E_THRESHOLD_ID", "E_FILE_CITATION"} & c, c)

    def test_template_has_no_file_citations(self):
        t = (Path(__file__).resolve().parent.parent / "templates" / "mechanism-register.md").read_text()
        self.assertIsNone(vr.FILE_CITE_RX.search(t))
        for line in t.splitlines():
            if vr.ENG_LABEL_RX.search(line):
                self.assertRegex(line, r"F-ENG\d", line)


    def test_skill_lists_round3_ids_and_grounding_has_rows(self):
        root = Path(__file__).resolve().parent.parent
        skill = (root / "SKILL.md").read_text()
        gr = (root / "references" / "grounding-register.md").read_text()
        gov = (root / "governance.md").read_text()
        for n in range(22, 28):
            self.assertIn(f"**F-R{n} ", skill)
            self.assertIn(f"F-R{n} ", gr)
        for n in range(1, 11):
            self.assertIn(f"**F-ENG{n}**", skill)
            self.assertIn(f"F-ENG{n} ", gr)
        for n in range(1, 10):
            self.assertIn(f"**F-GOV{n}**", skill)
            self.assertIn(f"F-GOV{n} ", gov)

    def test_schema_deciding_role_pattern_matches_validator(self):
        import re
        pat = SCHEMA["properties"]["decisions_needed"]["items"]["properties"]["deciding_role"]["pattern"]
        for d in GOOD["decisions_needed"]:
            self.assertRegex(d["deciding_role"], pat)


if __name__ == "__main__":
    unittest.main()
