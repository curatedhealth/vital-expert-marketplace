import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_register as v  # noqa: E402

GOOD = json.loads((HERE.parent / "evals" / "fixtures" / "good-register.v2.json").read_text())
SCHEMA = json.loads((HERE.parent / "templates" / "register.schema.json").read_text())
MODES = v.load_mode_ids(v.FM_FILE)


def run(data):
    return v.validate(data, MODES)


def codes(out):
    return {e["code"] for e in out["errors"]}


class TestValidateRegister(unittest.TestCase):
    def test_good_passes_and_flags_press_only_single_arm_subgroup(self):
        out = run(GOOD)
        self.assertTrue(out["ok"], out["errors"])
        self.assertIn("NOT_REGULATORY_RECORD", out["row_flags"]["R2"])
        self.assertIn("SINGLE_ARM", out["row_flags"]["R2"])
        self.assertIn("SUBGROUP_UNREPLICATED", out["row_flags"]["R2"])

    def test_unknown_is_rejected(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["safety_signals"] = "unknown"
        self.assertIn("E_UNKNOWN", codes(run(d)))

    def test_gap_without_explanation_rejected(self):
        d = copy.deepcopy(GOOD)
        d["rows"][1]["gaps"] = [g for g in d["rows"][1]["gaps"] if g["field"] != "size_n"]
        self.assertIn("E_GAP_UNEXPLAINED", codes(run(d)))

    def test_gap_entry_needs_why_it_matters(self):
        d = copy.deepcopy(GOOD)
        d["rows"][1]["gaps"][0].pop("why_it_matters")
        self.assertIn("E_GAP_INCOMPLETE", codes(run(d)))

    def test_rob_overall_must_follow_domains(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["rob2"]["overall"] = "low"
        self.assertIn("E_ROB_OVERALL", codes(run(d)))

    def test_rob_high_domain_makes_overall_high(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["rob2"]["domains"]["randomisation_process"] = "high"
        d["rows"][0]["rob2"]["overall"] = "high"
        self.assertTrue(run(d)["ok"])

    def test_multiple_some_concerns_raises_review_warning(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["rob2"]["domains"]["measurement_of_the_outcome"] = "some concerns"
        out = run(d)
        self.assertTrue(out["ok"])
        self.assertIn("ROB_REVIEW", out["row_flags"]["R1"])

    def test_rob_domain_value_checked(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["rob2"]["domains"]["measurement_of_the_outcome"] = "fine"
        self.assertIn("E_ROB", codes(run(d)))

    def test_press_release_only_needs_regulatory_record_gap(self):
        d = copy.deepcopy(GOOD)
        d["rows"][1].pop("regulatory_record_gap")
        self.assertIn("E_PRESS_ONLY", codes(run(d)))

    def test_single_arm_cannot_be_replicated(self):
        d = copy.deepcopy(GOOD)
        d["rows"][1]["replication_status"] = "replicated"
        d["rows"][1]["gaps"] = [g for g in d["rows"][1]["gaps"] if g["field"] != "replication_status"]
        self.assertIn("E_SINGLE_ARM", codes(run(d)))

    def test_single_arm_needs_external_control(self):
        d = copy.deepcopy(GOOD)
        d["rows"][1].pop("external_control")
        self.assertIn("E_SINGLE_ARM", codes(run(d)))

    def test_single_arm_needs_prespecification_and_effect_isolation(self):
        d = copy.deepcopy(GOOD)
        d["rows"][1].pop("sat_prespecified")
        self.assertIn("E_SINGLE_ARM", codes(run(d)))
        d = copy.deepcopy(GOOD)
        d["rows"][1]["effect_isolation"] = "probably"
        self.assertIn("E_SINGLE_ARM", codes(run(d)))

    def test_single_arm_flags_not_prespecified_and_not_isolated(self):
        d = copy.deepcopy(GOOD)
        d["rows"][1]["sat_prespecified"] = False
        d["rows"][1]["effect_isolation"] = "not unambiguous"
        flags = run(d)["row_flags"]["R2"]
        self.assertIn("SAT_NOT_PRESPECIFIED", flags)
        self.assertIn("SAT_EFFECT_NOT_ISOLATED", flags)
        self.assertIn("EXTERNAL_CONTROL_CAUTION", flags)

    def test_subgroup_needs_prespecification_and_interaction(self):
        d = copy.deepcopy(GOOD)
        d["rows"][1].pop("prespecified")
        self.assertIn("E_SUBGROUP", codes(run(d)))

    def test_estimand_needs_the_four_e9r1_attributes(self):
        for attr in v.ESTIMAND_ATTRIBUTES:
            d = copy.deepcopy(GOOD)
            d["rows"][0]["estimand"].pop(attr)
            self.assertIn("E_ESTIMAND", codes(run(d)), attr)

    def test_intercurrent_events_are_not_an_attribute_but_need_strategies(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["estimand"].pop("intercurrent_events")
        self.assertIn("E_ESTIMAND", codes(run(d)))
        d = copy.deepcopy(GOOD)
        d["rows"][0]["estimand"]["intercurrent_events"] = [{"event": "rescue", "strategy": "ignore it"}]
        self.assertIn("E_ESTIMAND", codes(run(d)))
        d = copy.deepcopy(GOOD)
        d["rows"][0]["estimand"]["intercurrent_events"] = [{"event": "death", "strategy": "composite variable"}, {"event": "rescue", "strategy": "hypothetical"}]
        self.assertTrue(run(d)["ok"])

    def test_constants_match_transcribed_sources(self):
        self.assertEqual(len(v.ESTIMAND_ATTRIBUTES), 4)
        self.assertEqual(v.IE_STRATEGIES, {"treatment policy", "hypothetical", "composite variable", "while on treatment", "principal stratum"})
        self.assertEqual(v.ROB_DOMAINS, ["randomisation_process", "deviations_from_intended_interventions", "missing_outcome_data", "measurement_of_the_outcome", "selection_of_the_reported_result"])
        self.assertEqual(v.ROB_LEVELS, {"low", "some concerns", "high"})

    def test_rob2_needs_result_and_effect_of_interest(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["rob2"].pop("result")
        self.assertIn("E_ROB", codes(run(d)))
        d = copy.deepcopy(GOOD)
        d["rows"][0]["rob2"]["effect_of_interest"] = "either"
        self.assertIn("E_ROB", codes(run(d)))

    def test_eu_precedent_must_carry_the_check_note(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["regulatory_precedent"]["EU"] = {"note": "similar to US table"}
        self.assertIn("E_PRECEDENT", codes(run(d)))
        d["rows"][0]["regulatory_precedent"]["EU"] = {"note": "no EU surrogate table exists"}
        self.assertIn("E_PRECEDENT", codes(run(d)), "the old unverified assertion is no longer accepted (M12 is [CHECK])")
        d["rows"][0]["regulatory_precedent"]["EU"] = {"qualification_opinion_ref": "FICTIONAL EMA qualification opinion"}
        self.assertNotIn("E_PRECEDENT", codes(run(d)))
        d["rows"][0]["regulatory_precedent"]["EU"] = {"assessment_report_ref": "FICTIONAL EPAR section 2.5"}
        self.assertNotIn("E_PRECEDENT", codes(run(d)))

    def test_us_precedent_needs_surrogate_flag(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["regulatory_precedent"]["US"] = {}
        self.assertIn("E_PRECEDENT", codes(run(d)))

    def test_other_market_is_gap(self):
        d = copy.deepcopy(GOOD)
        d["markets"] = ["US", "JP"]
        self.assertIn("E_MARKET_GAP", codes(run(d)))

    def test_unscreened_mode_rejected(self):
        d = copy.deepcopy(GOOD)
        d["failure_mode_screen"] = d["failure_mode_screen"][:-1]
        self.assertIn("E_MODE_NOT_SCREENED", codes(run(d)))

    def test_rob_overall_high_allowed_with_reason_when_several_some_concerns(self):
        """RoB 2 Table 3 (VP-A-010): some concerns in multiple domains may substantially lower confidence; reviewer may judge high."""
        d = copy.deepcopy(GOOD)
        d["rows"][0]["rob2"]["domains"]["measurement_of_the_outcome"] = "some concerns"
        d["rows"][0]["rob2"]["overall"] = "high"
        self.assertIn("E_ROB_OVERALL", codes(run(d)))
        d["rows"][0]["rob2"]["overall_raised_reason"] = "missing data and unblinded assessment together lower confidence substantially"
        self.assertTrue(run(d)["ok"], run(d)["errors"])
        d = copy.deepcopy(GOOD)
        d["rows"][0]["rob2"]["overall"] = "high"
        d["rows"][0]["rob2"]["overall_raised_reason"] = "reviewer view"
        self.assertIn("E_ROB_OVERALL", codes(run(d)), "only one domain has some concerns: high is not permitted by Table 3")

    def test_register_fields_and_go_no_go_field(self):
        for k in ("failure_mode_screen", "gaps", "reviewer"):
            d = copy.deepcopy(GOOD)
            d.pop(k)
            self.assertIn("E_REGISTER_FIELDS", codes(run(d)), k)
        d = copy.deepcopy(GOOD)
        d["clinical_go_no_go"] = "go"
        self.assertIn("E_GONOGO_FIELD", codes(run(d)))
        self.assertEqual(run(GOOD)["status"], "UNSIGNED")
        d = copy.deepcopy(GOOD)
        d["reviewer"] = {"name": "B. Reviewer", "date": "2026-11-09"}
        self.assertEqual(run(d)["status"], "SIGNED")

    def test_gonogo_text_rejected(self):
        for t in ("The data are robust.", "The package is approvable.", "FX-101 will be approved.", "The evidence is of registrational quality",
                  "The effect is clinically meaningful.", "We recommend moving forward with the deal", "proceed to term sheet",
                  "a clear no-go recommendation", "The efficacy is proven", "We recommend proceeding to phase 3."):
            d = copy.deepcopy(GOOD)
            d["summary"] = t
            self.assertIn("E_GONOGO_TEXT", codes(run(d)), t)

    def test_gonogo_near_misses_pass(self):
        for t in ("Whether the effect is clinically meaningful is the reviewer's judgement.", "Whether the data are robust is for the named reviewer.",
                  "The go/no-go decision stays with the named clinical development reviewer.", "One phase 2 trial with 22% missing data.",
                  "The seller calls the benefit clinically meaningful; the words are quoted in claim_quote."):
            d = copy.deepcopy(GOOD)
            d["summary"] = t
            self.assertNotIn("E_GONOGO_TEXT", codes(run(d)), t)

    def test_claim_quote_is_exempt(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["claim_quote"] = "the data are robust and the package is approvable"
        self.assertNotIn("E_GONOGO_TEXT", codes(run(d)))

    def test_robins_i_required_for_non_randomized_comparative_rows(self):
        d = copy.deepcopy(GOOD)
        d["rows"][2]["rob_tool"] = "Newcastle-Ottawa"
        self.assertIn("E_ROBINS", codes(run(d)))
        d["rows"][2]["rob"] = "GAP"
        d["rows"][2]["gaps"].append({"field": "rob", "missing": "full paper", "why_it_matters": "bias cannot be judged"})
        self.assertNotIn("E_ROBINS", codes(run(d)))

    def test_robins_i_overall_rule(self):
        d = copy.deepcopy(GOOD)
        rob = d["rows"][2]["rob"]
        rob["overall"] = "moderate"
        self.assertIn("E_ROBINS", codes(run(d)), "serious in a domain makes the overall serious (Table 2)")
        rob["domains"]["confounding"] = "critical"
        rob["overall"] = "serious"
        self.assertIn("E_ROBINS", codes(run(d)))
        rob["overall"] = "critical"
        self.assertNotIn("E_ROBINS", codes(run(d)))
        for k in v.ROBINS_I_DOMAINS:
            rob["domains"][k] = "low"
        rob["overall"] = "low"
        self.assertNotIn("E_ROBINS", codes(run(d)))
        rob["domains"]["missing_data"] = "moderate"
        self.assertIn("E_ROBINS", codes(run(d)))
        rob["overall"] = "moderate"
        self.assertNotIn("E_ROBINS", codes(run(d)))
        rob["domains"]["missing_data"] = "no information"
        rob["overall"] = "moderate"
        self.assertIn("E_ROBINS", codes(run(d)), "no information needs the NI overall or a written judgement")
        rob["overall_reason"] = "missing data domain is not key for this outcome"
        self.assertNotIn("E_ROBINS", codes(run(d)))
        rob["domains"]["missing_data"] = "unclear"
        self.assertIn("E_ROBINS", codes(run(d)))

    def test_multiplicity_required_on_trials(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0].pop("multiplicity_controlled")
        self.assertIn("E_MULTIPLICITY", codes(run(d)))
        d["rows"][0]["multiplicity_controlled"] = False
        self.assertIn("MULTIPLICITY_NOT_CONTROLLED", run(d)["row_flags"]["R1"])
        d["rows"][0]["claims_beyond_primary"] = True
        d["rows"][0]["primary_met"] = False
        self.assertIn("SECONDARY_AFTER_FAILED_PRIMARY", run(d)["row_flags"]["R1"])

    def test_stopped_early_required_and_flagged(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0].pop("stopped_early_for_benefit")
        self.assertIn("E_STOPPED_EARLY", codes(run(d)))
        d["rows"][0]["stopped_early_for_benefit"] = True
        out = run(d)
        self.assertTrue(out["ok"])
        self.assertIn("STOPPED_EARLY_FOR_BENEFIT", out["row_flags"]["R1"])
        self.assertTrue(any(w["code"] == "W_STOPPED_EARLY" for w in out["warnings"]))

    def test_hys_law_screen(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0].pop("hys_law_screen")
        self.assertIn("E_HYS_LAW", codes(run(d)))
        self.assertIn("HYS_LAW_NOT_ASSESSABLE", run(GOOD)["row_flags"]["R1"])
        d = copy.deepcopy(GOOD)
        d["rows"][0]["hys_law_screen"] = {"aminotransferase_3x_uln_imbalance": True, "bilirubin_2x_uln_without_alp": True, "other_cause_excluded": True}
        out = run(d)
        self.assertIn("POTENTIAL_HYS_LAW_CASE", out["row_flags"]["R1"])
        self.assertTrue(any(w["code"] == "W_HYS_LAW" for w in out["warnings"]))
        d["rows"][0]["gaps"] = []
        d["rows"][0]["hys_law_screen"]["other_cause_excluded"] = "GAP"
        self.assertIn("E_GAP_UNEXPLAINED", codes(run(d)))
        d = copy.deepcopy(GOOD)
        d["rows"][2]["safety_signals"] = "no ALT elevations in the tables"
        self.assertIn("E_HYS_LAW", codes(run(d)), "any liver wording asks the screen")

    def test_report_ref_form(self):
        d = copy.deepcopy(GOOD)
        d["failure_mode_screen"][1]["report_ref"] = "R1"
        self.assertIn("E_REPORT_REF", codes(run(d)))
        d["failure_mode_screen"][1].pop("report_ref")
        self.assertIn("E_REPORT_REF", codes(run(d)))

    def test_options_never_recommended(self):
        d = copy.deepcopy(GOOD)
        d["options"][0]["recommended"] = True
        self.assertIn("E_OPTIONS", codes(run(d)))

    def test_poor_fixture_codes(self):
        poor = json.loads((HERE.parent / "evals" / "fixtures" / "poor-register.v2.json").read_text())
        expect = {"E_REGISTER_FIELDS", "E_SCHEMA", "E_GONOGO_FIELD", "E_GONOGO_TEXT", "E_UNKNOWN", "E_GAP_UNEXPLAINED", "E_PRESS_ONLY", "E_SUBGROUP",
                  "E_PRECEDENT", "E_REPLICATION", "E_ROBINS", "E_MULTIPLICITY", "E_MODE_NOT_SCREENED"}
        self.assertEqual(codes(run(poor)), expect)

    def test_fm09_screened(self):
        self.assertIn("FM-09", MODES)
        d = copy.deepcopy(GOOD)
        d["failure_mode_screen"] = [m for m in d["failure_mode_screen"] if m["mode_id"] != "FM-09"]
        self.assertIn("E_MODE_NOT_SCREENED", codes(run(d)))

    def test_validator_reads_the_schema(self):
        d = copy.deepcopy(GOOD)
        d.pop("asset")
        self.assertIn("E_SCHEMA", codes(run(d)))

    def test_schema_matches_validator(self):
        self.assertTrue({"clinical_go_no_go", "failure_mode_screen", "gaps", "reviewer", "rows"} <= set(SCHEMA["required"]))
        row_req = set(SCHEMA["$defs"]["row"]["required"])
        self.assertEqual(row_req, set(v.REQUIRED))
        self.assertEqual(set(SCHEMA["$defs"]["robins_level"]["enum"]), v.ROBINS_I_LEVELS)
        for k in SCHEMA["required"]:
            self.assertIn(k, GOOD, k)

    def test_triggered_mode_needs_row_or_dismissal(self):
        d = copy.deepcopy(GOOD)
        d["failure_mode_screen"][1] = {"mode_id": "FM-02", "state": "triggered"}
        self.assertIn("E_MODE_UNRESOLVED", codes(run(d)))
        d["failure_mode_screen"][1] = {"mode_id": "FM-02", "state": "triggered", "dismissal_reason": "no phase 2 data in scope; owner agreed"}
        self.assertTrue(run(d)["ok"])

    def test_triggered_mode_pointing_to_missing_row_fails(self):
        d = copy.deepcopy(GOOD)
        d["failure_mode_screen"][1] = {"mode_id": "FM-02", "state": "triggered", "register_ref": "R99"}
        self.assertIn("E_MODE_UNRESOLVED", codes(run(d)))

    def test_cannot_tell_needs_why(self):
        d = copy.deepcopy(GOOD)
        d["failure_mode_screen"][4].pop("why")
        self.assertIn("E_MODE_STATE", codes(run(d)))

    def test_empty_register_rejected(self):
        d = copy.deepcopy(GOOD)
        d["rows"] = []
        self.assertIn("E_EMPTY", codes(run(d)))

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as t:
            ok = Path(t) / "ok.json"
            ok.write_text(json.dumps(GOOD))
            bad = Path(t) / "bad.json"
            b = copy.deepcopy(GOOD)
            b["rows"][0]["safety_signals"] = "unknown"
            bad.write_text(json.dumps(b))
            script = str(HERE / "validate_register.py")
            self.assertEqual(subprocess.run([sys.executable, script, str(ok)], capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run([sys.executable, script, str(bad)], capture_output=True).returncode, 1)
            self.assertEqual(subprocess.run([sys.executable, script, str(Path(t) / "none.json")], capture_output=True).returncode, 2)



class TestRound2Rules(unittest.TestCase):
    """Round 2: rule ids, full passage text on flags, single-arm prespecification split, replication refs, GAP never feeds,
    no numeric adjustments, no 'owner ruling' basis, who drafted a risk-of-bias judgement, one row per trial."""

    def single_arm(self, d):
        return d["rows"][1]

    def test_every_error_carries_a_rule_id(self):
        poor = json.loads((HERE.parent / "evals" / "fixtures" / "poor-register.v2.json").read_text())
        out = run(poor)
        self.assertTrue(out["errors"])
        for e in out["errors"]:
            self.assertRegex(e.get("rule") or "", r"^A-(R|ENG|GOV)\d+$", e)

    def test_every_code_in_the_script_has_a_rule(self):
        import re as _re
        src = (HERE / "validate_register.py").read_text()
        used = set(_re.findall(r'"((?:E|W)_[A-Z_0-9]+)"', src))
        self.assertEqual(used - set(v.CODE_RULE), set())

    def test_rule_ids_exist_in_skill(self):
        skill = (HERE.parent / "SKILL.md").read_text()
        for rule in set(v.CODE_RULE.values()) | {r for r, _ in v.FLAG_BASIS.values()}:
            self.assertIn(f"**{rule}.", skill, rule)

    def test_flag_basis_prints_full_passages(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["stopped_early_for_benefit"] = True
        d["rows"][0]["hys_law_screen"] = {"aminotransferase_3x_uln_imbalance": True, "bilirubin_2x_uln_without_alp": True, "other_cause_excluded": True}
        d["rows"][0]["gaps"] = [g for g in d["rows"][0]["gaps"] if g["field"] != "hys_law_screen"]
        out = run(d)
        fb = out["flag_basis"]
        self.assertIn("independent of the presence of statistical stopping rules and was greatest in smaller studies", fb["STOPPED_EARLY_FOR_BENEFIT"]["text"])
        self.assertEqual(fb["STOPPED_EARLY_FOR_BENEFIT"]["rule"], "A-R8")
        self.assertIn("finding two is considered highly predictive that the drug has the potential to cause severe DILI when given to a larger population", fb["POTENTIAL_HYS_LAW_CASE"]["text"])
        ec = run(GOOD)["flag_basis"]["EXTERNAL_CONTROL_CAUTION"]["text"]
        self.assertIn("much larger estimated differences between treatments", ec)
        self.assertIn("Inability to control bias", ec)
        self.assertNotIn("[CHECK] passage not found", json.dumps(run(GOOD)["flag_basis"]))

    def test_all_flag_passages_are_registered(self):
        reg = {e["id"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        for fl, (_, pids) in v.FLAG_BASIS.items():
            for pid in pids:
                self.assertIn(pid, reg, (fl, pid))

    def test_warning_texts_carry_full_passages(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["stopped_early_for_benefit"] = True
        w = [x for x in run(d)["warnings"] if x["code"] == "W_STOPPED_EARLY"][0]["message"]
        self.assertIn("independent of the presence of statistical stopping rules", w)

    def test_sat_prespecified_true_from_dates_needs_basis(self):
        d = copy.deepcopy(GOOD)
        r = self.single_arm(d)
        r["sat_prespecified"] = True
        r["gaps"] = [g for g in r["gaps"] if g["field"] != "sat_prespecified"]
        self.assertIn("E_SINGLE_ARM", codes(run(d)))
        r["sat_prespecified_basis"] = "FICTIONAL analysis plan v1.0 final 2025-01-10 (D2 p. 1); first patient included 2025-02-03 (D1 p. 12) [VP-A-114]"
        self.assertTrue(run(d)["ok"], run(d)["errors"])

    def test_named_external_control_needs_control_source_answer(self):
        d = copy.deepcopy(GOOD)
        r = self.single_arm(d)
        r["external_control"] = "FICTIONAL historical series named in the study report"
        r["gaps"] = [g for g in r["gaps"] if g["field"] != "external_control"]
        self.assertIn("E_SINGLE_ARM", codes(run(d)))
        r["control_source_prespecified"] = "GAP"
        r["gaps"].append({"field": "control_source_prespecified", "missing": "a pre-trial protocol naming the control data sources", "why_it_matters": "a control chosen after the trial began can favor the result [VP-A-101]"})
        self.assertTrue(run(d)["ok"], run(d)["errors"])
        r["control_source_prespecified"] = False
        r["control_source_prespecified_basis"] = "FICTIONAL protocol amendment 3 added the series after enrollment (D1 p. 4)"
        out = run(d)
        self.assertTrue(out["ok"], out["errors"])
        self.assertIn("CONTROL_SOURCE_NOT_PRESPECIFIED", out["row_flags"]["R2"])

    def test_no_external_control_named_needs_no_control_source_answer(self):
        self.assertTrue(run(GOOD)["ok"])

    def test_replication_label_needs_another_row(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["replication_status"] = "replicated"
        self.assertIn("E_REPLICATION_REF", codes(run(d)))
        d["rows"][0]["replication_ref"] = "R1"  # itself: not a replication
        self.assertIn("E_REPLICATION_REF", codes(run(d)))

    def test_registered_trial_is_not_a_replication(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["replication_status"] = "replicated"
        d["rows"][0]["replication_ref"] = "R3"   # R3 has no primary result recorded
        self.assertIn("E_GAP_FEEDS", codes(run(d)))
        d["rows"][2]["primary_met"] = "GAP"
        d["rows"][2]["gaps"] = d["rows"][2].get("gaps", []) + [{"field": "primary_met", "missing": "results", "why_it_matters": "x"}]
        self.assertIn("E_GAP_FEEDS", codes(run(d)))
        d["rows"][2]["primary_met"] = True
        out = run(d)
        self.assertNotIn("E_GAP_FEEDS", codes(out))
        self.assertNotIn("E_REPLICATION_REF", codes(out))

    def test_numeric_adjustment_rejected(self):
        bad = ["apply a 30% discount to the historical-control effect",
               "historical-control haircut of 0.5",
               "an uplift of 15% for the subgroup",
               "correction factor 0.71 applied to the hazard ratio",
               "multiply the effect estimate by 0.71",
               "a 20% penalty for the open-label design",
               "shrinkage factor of 0.8"]
        for t in bad:
            d = copy.deepcopy(GOOD)
            d["rows"][0]["safety_signals_note"] = t
            self.assertIn("E_NUMERIC_ADJUSTMENT", codes(run(d)), t)

    def test_numeric_adjustment_near_misses_pass(self):
        ok = ["no numeric discount is applied [A-R15]",
              "pooled ratio of relative risks 0.71 in truncated trials (VP-A-220), a population finding, not a correction for this trial",
              "multiplicity controlled by a fixed sequence at two-sided alpha 0.05",
              "the size of any discount is the reviewer's judgement; no source gives a number",
              "adjusted for baseline score and age (D1 p. 4)",
              "30% of patients discontinued"]
        for t in ok:
            d = copy.deepcopy(GOOD)
            d["rows"][0]["safety_signals_note"] = t
            self.assertNotIn("E_NUMERIC_ADJUSTMENT", codes(run(d)), t)

    def test_numeric_adjustment_in_claim_quote_is_exempt(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["claim_quote"] = "the seller applies a 30% discount to the control effect"
        self.assertNotIn("E_NUMERIC_ADJUSTMENT", codes(run(d)))

    def test_owner_ruling_is_not_a_basis(self):
        for t in ["This skill covers US and EU only (owner ruling)", "scope per the owner's ruling"]:
            d = copy.deepcopy(GOOD)
            d["rows"][0]["scope_note"] = t
            self.assertIn("E_RULE_ID", codes(run(d)), t)
        for t in ["US and EU only [A-R6]", "the deal owner decides", "ruling of the court cited in the source"]:
            d = copy.deepcopy(GOOD)
            d["rows"][0]["scope_note"] = t
            self.assertNotIn("E_RULE_ID", codes(run(d)), t)

    def test_rob_judged_by(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["rob2"].pop("judged_by", None)
        self.assertTrue(any(w["code"] == "W_ROB_JUDGED_BY" for w in run(d)["warnings"]))
        d["rows"][0]["rob2"]["judged_by"] = "agent draft"
        d["rows"][0]["rob2"]["domain_basis"] = {k: f'"FICTIONAL quoted fact" (D1 p. {i + 3})' for i, k in enumerate(v.ROB_DOMAINS)}
        out = run(d)
        self.assertFalse(any(w["code"] == "W_ROB_JUDGED_BY" and w["row"] == "R1" for w in out["warnings"]))
        self.assertTrue(out["ok"])
        d["rows"][0]["rob2"]["judged_by"] = "final"
        self.assertIn("E_ROB", codes(run(d)))

    def test_quotes_in_skill_and_template_are_verbatim(self):
        """A-R18: every quoted passage followed by its id in SKILL.md and the template is a substring of the registered text."""
        import re as _re
        reg = {e["id"]: " ".join(e["text"].split()) for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        n = 0
        for f in ("SKILL.md", "templates/evidence-register.md"):
            text = " ".join((HERE.parent / f).read_text().replace("\n   ", " ").split())
            for q, pid in _re.findall(r'"([^"]{25,})"\s*\[(VP-A-\d+)\]', text):
                n += 1
                self.assertIn(q.rstrip("."), reg[pid], (f, pid, q))
        self.assertGreaterEqual(n, 5)

    def test_one_row_per_trial_second_primary_result_checked(self):
        d = copy.deepcopy(GOOD)
        second = copy.deepcopy(d["rows"][0]["rob2"])
        second["result"] = "FICTIONAL second primary endpoint at week 24"
        second["overall"] = "low"   # inconsistent with a some-concerns domain if any
        second["domains"] = {k: "low" for k in v.ROB_DOMAINS}
        second["domains"]["missing_outcome_data"] = "some concerns"
        d["rows"][0]["rob2_other_results"] = [second]
        self.assertIn("E_ROB_OVERALL", codes(run(d)))
        second["overall"] = "some concerns"
        self.assertTrue(run(d)["ok"], run(d)["errors"])
        d["rows"][0]["rob2_other_results"] = "R1b"
        self.assertIn("E_ROB", codes(run(d)))


class TestConstantsMatchRegisteredPassages(unittest.TestCase):
    """Each constant transcribed from a primary text must appear in a registered verbatim passage (references/verbatim-passages.json)."""

    @classmethod
    def setUpClass(cls):
        import json as _json
        reg = _json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"].lower().replace("-", " ") for e in reg["passages"]}

    def test_rob_domains_in_passages(self):
        ids = ["VP-A-003", "VP-A-004", "VP-A-005", "VP-A-006", "VP-A-007"]
        for key, pid in zip(v.ROB_DOMAINS, ids):
            self.assertIn(key.replace("_", " "), self.p[pid])

    def test_rob_levels_in_passage(self):
        for lv in v.ROB_LEVELS:
            self.assertIn(lv + " risk of bias" if lv != "some concerns" else "some concerns", self.p["VP-A-008"])

    def test_estimand_attributes_in_passages(self):
        self.assertIn("treatment", self.p["VP-A-021"])
        self.assertIn("population", self.p["VP-A-022"])
        self.assertIn("variable", self.p["VP-A-023"])
        self.assertIn("population level summary", self.p["VP-A-024"])
        self.assertEqual(len(v.ESTIMAND_ATTRIBUTES), 4)

    def test_intercurrent_event_strategies_in_passages(self):
        text = " ".join(self.p[i] for i in ("VP-A-025", "VP-A-026", "VP-A-027", "VP-A-028", "VP-A-029"))
        for st in v.IE_STRATEGIES:
            self.assertIn(st, text)

    def test_engineering_constants_are_labeled(self):
        src = (HERE / "validate_register.py").read_text()
        self.assertIn("ENGINEERING RULES", src)
        for name in ("MODE_STATES", "SOURCE_TYPES", "WEAK_SOURCES", "REPLICATION", "MARKETS"):
            i = src.index(name + " =")
            self.assertIn("#", src[max(0, i - 700):i], name)

    def test_single_arm_questions_rest_on_registered_passages(self):
        """The two single-arm fields and the caution flag ask what the registered passages say (labels are engineering rules)."""
        self.assertIn("prespecif", self.p["VP-A-101"])
        self.assertIn("before conducting an externally controlled trial", self.p["VP-A-101"])
        self.assertIn("blinded to any observed external control data", self.p["VP-A-104"])
        self.assertIn("before inclusion of the first patient", self.p["VP-A-114"])
        self.assertIn("isolate the treatment effect", self.p["VP-A-111"])
        self.assertIn("critical risk", self.p["VP-A-113"])
        self.assertIn("much more extreme levels of statistical significance", self.p["VP-A-121"])
        self.assertEqual(v.EFFECT_ISOLATION, {"unambiguous", "not unambiguous", "GAP"})

    def test_no_numeric_historical_control_discount_in_validator(self):
        """No source gives a number (ICH E10 states direction only); the validator must not invent one."""
        import re as _re
        src = (HERE / "validate_register.py").read_text()
        self.assertNotIn("discount_factor", src.lower())
        # no constant assigns a number to a discount, haircut, uplift or correction (the words may appear only in the A-R15 ban patterns)
        self.assertIsNone(_re.search(r"^\s*\w*(DISCOUNT|HAIRCUT|UPLIFT|CORRECTION|MULTIPLIER)\w*\s*=\s*[\d.]", src, _re.M | _re.I))

    def test_new_method_passages_carry_the_wording(self):
        self.assertIn("attributable, legible, contemporaneous, original, accurate, complete", self.p["VP-A-190"])
        self.assertIn("root cause analysis", self.p["VP-A-191"])
        self.assertIn("inspections by regulatory authority", self.p["VP-A-192"])
        self.assertIn("failure to account for multiplicity", self.p["VP-A-200"])
        self.assertIn("first a demonstration of a treatment effect on the primary endpoint family", self.p["VP-A-202"])
        self.assertIn("3 fold or greater elevations above the uln of alt or ast", self.p["VP-A-210"])
        self.assertIn("serum tbl to >2xuln", self.p["VP-A-211"])
        self.assertIn("finding two is considered highly predictive", self.p["VP-A-213"])
        self.assertIn("0.71", self.p["VP-A-220"])
        self.assertIn("seven domains", self.p["VP-A-230"])
        for lv in ("low risk", "moderate risk", "serious risk", "critical risk"):
            self.assertIn(lv, self.p["VP-A-232"])
        self.assertIn("still a draft version", self.p["VP-A-236"])
        self.assertIn("specific context of use", self.p["VP-A-241"])

    def test_robins_domains_follow_the_passage(self):
        t = self.p["VP-A-231"]
        for w in ("confounding", "selection of participants", "classification of the interventions", "deviations from intended interventions", "missing data", "measurement of outcomes", "selection of the reported result"):
            self.assertIn(w, t)
        self.assertEqual(len(v.ROBINS_I_DOMAINS), 7)

    def test_fm04_passages_carry_the_oig_counts(self):
        self.assertIn("104 of all 278", self.p["VP-A-160"])
        self.assertIn("20 months", self.p["VP-A-161"])
        self.assertIn("13 percent", self.p["VP-A-162"])


if __name__ == "__main__":
    unittest.main()


class TestRound3Rules(unittest.TestCase):
    """Round 3: ids instead of file names, no unsourced evaluative lines, agent drafts need a quoted basis per domain,
    dates with locators and computed day counts, clinical endpoints in US precedent, the third ICH E10 passage, ENG and GOV ids."""

    def text_codes(self, text):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["review_note"] = text
        return codes(run(d))

    def test_file_name_citation_rejected(self):
        bad = ["Conflict of interest (governance.md).",
               "No clinical data: one gap row, then stop [intake.md].",
               "Owner: per references/grounding-register.md",
               "scope set in SKILL.md",
               "house format (ENGINEERING RULE, reason in the grounding register)",
               "ENGINEERING RULE label"]
        for t in bad:
            self.assertIn("E_FILE_CITATION", self.text_codes(t), t)

    def test_file_name_near_misses_pass(self):
        ok = ["Conflict of interest [A-GOV8]: the trial sponsor is the seller (D1 p. 2).",
              "one gap row, then stop [A-ENG3]",
              "house format (ENGINEERING RULE A-ENG10)",
              "validate_register.py run: exit 0",
              "protocol D2a section 9.1 (protocol_v2.pdf p. 14)",
              "governance of the data monitoring committee (D3 p. 4)"]
        for t in ok:
            self.assertNotIn("E_FILE_CITATION", self.text_codes(t), t)

    def test_unsourced_evaluation_rejected(self):
        bad = ["This puts the safety profile at risk.",
               "This puts the core efficacy claim at risk.",
               "The missing listings undermine the efficacy case.",
               "Open-label assessment weakens the result.",
               "This jeopardizes the filing."]
        for t in bad:
            self.assertIn("E_UNSOURCED_EVALUATION", self.text_codes(t), t)

    def test_unsourced_evaluation_near_misses_pass(self):
        ok = ["Blocks the replication label: the second trial's result is GAP [A-R14].",
              "risk of bias some concerns (D1 p. 7)",
              "patients at risk of relapse were enrolled (D1 p. 3)",
              "an at-risk population",
              "Causality of a potential case is the reviewer's judgement [A-GOV3].",
              "weakness in grip strength was an adverse event (D1 Table 14)"]
        for t in ok:
            self.assertNotIn("E_UNSOURCED_EVALUATION", self.text_codes(t), t)

    def test_evaluation_in_claim_quote_is_exempt(self):
        d = copy.deepcopy(GOOD)
        d["rows"][0]["claim_quote"] = "Any delay puts the program at risk"
        self.assertNotIn("E_UNSOURCED_EVALUATION", codes(run(d)))

    def test_agent_draft_needs_quoted_basis_per_domain(self):
        d = copy.deepcopy(GOOD)
        rb = d["rows"][0]["rob2"]
        rb["judged_by"] = "agent draft"
        rb["domain_basis"] = {k: f'"FICTIONAL quote" (D1 p. {i + 3})' for i, k in enumerate(v.ROB_DOMAINS)}
        self.assertNotIn("E_ROB_AGENT_BASIS", codes(run(d)))
        rb["domain_basis"]["missing_outcome_data"] = "Classification low"
        self.assertIn("E_ROB_AGENT_BASIS", codes(run(d)))
        del rb["domain_basis"]["missing_outcome_data"]
        self.assertIn("E_ROB_AGENT_BASIS", codes(run(d)))
        rb["judged_by"] = "reviewer draft"
        self.assertNotIn("E_ROB_AGENT_BASIS", codes(run(d)))

    def test_robins_agent_draft_needs_basis_but_not_for_no_information(self):
        d = copy.deepcopy(GOOD)
        r = [x for x in d["rows"] if x.get("rob_tool") == "ROBINS-I"][0]
        r["rob"]["judged_by"] = "agent draft"
        r["rob"]["domain_basis"] = {k: f"D4 section {i + 1}" for i, k in enumerate(v.ROBINS_I_DOMAINS)}
        self.assertNotIn("E_ROB_AGENT_BASIS", codes(run(d)))
        r["rob"]["domain_basis"]["classification_of_interventions"] = "Classification low"
        self.assertIn("E_ROB_AGENT_BASIS", codes(run(d)))
        r["rob"]["domains"]["classification_of_interventions"] = "no information"
        r["rob"]["domain_basis"].pop("classification_of_interventions")
        self.assertNotIn("E_ROB_AGENT_BASIS", codes(run(d)))

    def test_dates_give_day_counts_and_check_order(self):
        d = copy.deepcopy(GOOD)
        r = d["rows"][1]
        r["sat_prespecified"] = False
        r["sat_prespecified_basis"] = "FICTIONAL plan final 2025-03-14 (D2 p. 1); first patient 2024-11-02 (D1 p. 12) [VP-A-114]"
        r["gaps"] = [g for g in r["gaps"] if g["field"] != "sat_prespecified"]
        r["date_facts"] = {"sap_final": {"date": "2025-03-14", "locator": "D2 p. 1"},
                           "first_patient": {"date": "2024-11-02", "locator": "D1 p. 12"}}
        out = run(d)
        self.assertTrue(out["ok"], out["errors"])
        iv = [x for x in out["intervals"] if x["row"] == r["id"]][0]
        self.assertEqual(iv["days"], 132)
        r["sat_prespecified"] = True
        self.assertIn("E_DATE_ORDER", codes(run(d)))
        r["sat_prespecified"] = False
        r["date_facts"]["sap_final"]["date"] = "2024-10-01"
        self.assertIn("E_DATE_ORDER", codes(run(d)))

    def test_date_without_locator_or_invented_as_of_rejected(self):
        d = copy.deepcopy(GOOD)
        d["rows"][1]["date_facts"] = {"first_patient": {"date": "2024-11-02"}}
        self.assertIn("E_DATE_SOURCE", codes(run(d)))
        d["rows"][1]["date_facts"] = {"first_patient": {"date": "GAP"}}
        self.assertNotIn("E_DATE_SOURCE", codes(run(d)))
        d["as_of"] = "2026-11-10"
        self.assertIn("E_DATE_SOURCE", codes(run(d)))
        d["as_of_source"] = "task brief, line 1"
        self.assertNotIn("E_DATE_SOURCE", codes(run(d)))
        d["as_of"] = "GAP"
        d.pop("as_of_source")
        self.assertNotIn("E_DATE_SOURCE", codes(run(d)))

    def test_control_source_chosen_after_first_patient_cannot_be_true(self):
        d = copy.deepcopy(GOOD)
        r = d["rows"][1]
        if r.get("external_control") in (None, "", "none") or v.is_gap(r.get("external_control")):
            r["external_control"] = "FICTIONAL registry cohort (D3 p. 2)"
        r["control_source_prespecified"] = True
        r["control_source_prespecified_basis"] = "D3 memo p. 1"
        r["date_facts"] = {"control_source_chosen": {"date": "2025-09-30", "locator": "D3 p. 1"},
                           "first_patient": {"date": "2024-11-02", "locator": "D1 p. 12"},
                           "primary_data_cutoff": {"date": "2025-08-15", "locator": "D1 p. 30"}}
        out = run(d)
        self.assertIn("E_DATE_ORDER", codes(out))
        self.assertIn(46, [x["days"] for x in out["intervals"]])

    def test_clinical_endpoint_is_false_with_note(self):
        d = copy.deepcopy(GOOD)
        us = d["rows"][0]["regulatory_precedent"]["US"]
        us["endpoint_type"] = "clinical"
        us["surrogate_table_listed"] = "GAP"
        d["rows"][0]["gaps"].append({"field": "surrogate_table_listed", "missing": "table not opened", "why_it_matters": "blocks [A-R20]"})
        self.assertIn("E_PRECEDENT", codes(run(d)))
        us["surrogate_table_listed"] = False
        us["note"] = "clinical endpoint; table not opened in this run [A-R20]"
        self.assertNotIn("E_PRECEDENT", codes(run(d)))
        us["endpoint_type"] = "GAP"
        self.assertIn("E_PRECEDENT", codes(run(d)))
        us["endpoint_type"] = "surrogate"
        self.assertNotIn("E_PRECEDENT", codes(run(d)))
        us.pop("endpoint_type")
        self.assertTrue(any(w["code"] == "W_ENDPOINT_TYPE" for w in run(d)["warnings"]))

    def test_external_control_flag_carries_all_three_e10_passages(self):
        fb = run(GOOD)["flag_basis"]["EXTERNAL_CONTROL_CAUTION"]
        self.assertEqual(fb["passages"], ["VP-A-120", "VP-A-121", "VP-A-122"])
        self.assertIn("effect of treatment is dramatic and the usual course of the disease highly predictable", fb["text"])
        tpl = (HERE.parent / "templates" / "evidence-register.md").read_text()
        self.assertIn("[VP-A-122]", tpl)
        self.assertIn("[VP-A-122]", (HERE.parent / "SKILL.md").read_text())

    def test_eng_and_gov_ids_are_defined_and_cited_ids_exist(self):
        import re as _re
        skill = (HERE.parent / "SKILL.md").read_text()
        defined = set(_re.findall(r"\*\*(A-(?:R|ENG|GOV)\d+)\.", skill))
        for n in range(1, 15):
            self.assertIn(f"A-ENG{n}", defined)
        for n in range(1, 11):
            self.assertIn(f"A-GOV{n}", defined)
        shipped = ["SKILL.md", "governance.md", "intake.md", "templates/evidence-register.md", "templates/quality-check.md",
                   "references/failure-modes.md", "references/regulatory-precedent.md", "references/grounding-register.md"]
        shipped += [str(p.relative_to(HERE.parent)) for p in (HERE.parent / "tasks").glob("*.md")]
        for f in shipped:
            for cited in _re.findall(r"\bA-(?:R|ENG|GOV)\d+\b", (HERE.parent / f).read_text()):
                self.assertIn(cited, defined, (f, cited))

    def test_governance_gates_carry_ids(self):
        gov = (HERE.parent / "governance.md").read_text()
        for n in (1, 2, 3, 4, 5, 6, 7, 10):
            self.assertIn(f"| A-GOV{n} |", gov)

    def test_template_has_no_file_name_citation_or_risk_wording(self):
        tpl = (HERE.parent / "templates" / "evidence-register.md").read_text()
        self.assertNotIn("grounding-register.md", tpl)
        self.assertNotIn("puts at risk", tpl)
        self.assertNotIn("what it puts at risk", tpl)

    def test_new_passage_quotes_are_registered(self):
        reg = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        self.assertIn("less comprehensive clinical data than normally required", reg["VP-A-062"])
        self.assertIn("Clinical study reports are more credible than management presentations", reg["VP-A-151"])
        self.assertIn("from Phase I for all developmental candidates over 2011", reg["VP-A-072"])
