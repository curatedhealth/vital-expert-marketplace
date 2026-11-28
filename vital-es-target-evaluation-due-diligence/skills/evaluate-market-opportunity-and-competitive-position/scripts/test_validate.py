import copy
import json
import unittest
from pathlib import Path

import validate_register as vr

FIX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
GOOD = json.loads((FIX / "good-register-v2.json").read_text())   # v2 supersedes good-register.json (schema, pointers)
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
        g["reviewer"] = {"name": "A. Reviewer", "date": "2026-11-07"}
        self.assertEqual(vr.run(g)["status"], "SIGNED")

    def test_poor_codes(self):
        self.assertTrue({"E_UNKNOWN", "E_FORECAST", "E_POP_FIELDS", "E_GEO", "E_MARKETED", "E_PIPELINE", "E_DIFF", "E_ACCESS", "E_FM_UNRESOLVED", "E_QUESTIONS"} <= codes(POOR))

    def test_forecast_phrases_rejected(self):
        for t in ("Peak sales of $2 billion are likely", "a blockbuster opportunity", "sales of $900 million by year five", "the product will be reimbursed in Germany",
                  "launch price of $120,000", "could capture 30% of the market share"):
            g = copy.deepcopy(GOOD)
            g["summary"] = t
            self.assertIn("E_FORECAST", codes(g), t)

    def test_forecast_phrases_found_in_audit(self):
        # exact phrasings that passed before (audit G4-03), in several currencies
        for t in ("Peak revenue of EUR 1.2bn expected", "€900 million in sales by 2030", "30% market share at peak", "annual cost of treatment is $450,000",
                  "priced at $120,000 per year", "Sales of 1.2 billion euros.", "Market share of 25% by 2032.", "UK revenue £40 million in 2031.",
                  "The cost of treatment is 60,000 EUR per patient.", "priced at 95,000 per year", "turnover of USD 300m"):
            g = copy.deepcopy(GOOD)
            g["questions"].append(t)
            self.assertIn("E_FORECAST", codes(g), t)

    def test_neutral_phrases_pass(self):
        for t in ("The viability skill builds the peak-sales range from analogs.", "Prevalence of 150,000 persons in 2021.", "Price and coverage are a GAP until the Market Access pack is Released.",
                  "Price, coverage and access: GAP (Market Access pack, draft 0.1.0).", "30% of patients are diagnosed (FICTIONAL claims study, 2022).",
                  "The revenue skill builds sales ranges; prevalence is 1.2 million persons.", "Treated share 0.4 from a 2022 claims study.",
                  "The 2021 registry counted 1.2 million persons; no sales figure is stated here."):
            g = copy.deepcopy(GOOD)
            g["summary"] = t
            self.assertNotIn("E_FORECAST", codes(g), t)

    def test_population_needs_source_year_geography(self):
        for k in ("source", "year", "geography"):
            g = copy.deepcopy(GOOD)
            del g["population"][0][k]
            self.assertIn("E_POP_FIELDS", codes(g), k)

    def test_geography_must_match_market(self):
        g = copy.deepcopy(GOOD)
        g["population"][0]["geography"] = "Europe"
        self.assertIn("E_GEO", codes(g))

    def test_dated_sources_for_marketed_and_pipeline(self):
        g = copy.deepcopy(GOOD)
        del g["competitors_marketed"][0]["source"]["date"]
        del g["pipeline"][1]["source"]["date"]
        self.assertTrue({"E_MARKETED", "E_PIPELINE"} <= codes(g))

    def test_supported_requires_register_row_and_noncross_trial(self):
        g = copy.deepcopy(GOOD)
        g["differentiation"][0]["basis"] = [{"kind": "sponsor_statement", "ref": "M-7"}]
        self.assertIn("E_DIFF", codes(g))
        g = copy.deepcopy(GOOD)
        g["differentiation"][1]["state"] = "supported"
        self.assertIn("E_DIFF", codes(g))
        g = copy.deepcopy(GOOD)
        g["differentiation"][0]["comparison_type"] = "sometimes"
        self.assertIn("E_DIFF", codes(g))

    def test_access_inputs_must_be_gap_naming_the_pack(self):
        g = copy.deepcopy(GOOD)
        g["access_inputs"]["state"] = "assumed"
        self.assertIn("E_ACCESS", codes(g))
        g = copy.deepcopy(GOOD)
        g["access_inputs"]["consequence"] = "unavailable"
        self.assertIn("E_ACCESS", codes(g))

    def test_each_failure_mode_required_and_state_rules(self):
        for fm in vr.FM_IDS:
            g = copy.deepcopy(GOOD)
            g["failure_mode_screen"] = [s for s in g["failure_mode_screen"] if s["id"] != fm]
            self.assertIn("E_FM_UNRESOLVED", codes(g), fm)
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0].pop("register_ref")
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][3]["dismissal"] = " "
        self.assertIn("E_FM_UNRESOLVED", codes(g))
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0] = {"id": "MG-01", "state": "cannot tell"}
        self.assertIn("E_FM_UNRESOLVED", codes(g))

    def test_gaps_questions_market(self):
        g = copy.deepcopy(GOOD)
        g["gaps"][0].pop("why_it_matters")
        g["questions"] = []
        g["markets"] = ["US", "JP"]
        self.assertTrue({"E_GAP_FIELDS", "E_QUESTIONS", "E_MARKET"} <= codes(g))


class TestStructure(unittest.TestCase):
    def test_schema_required_sections(self):
        for k in ("answer_first", "decisions_needed", "open_items", "reviewer", "failure_mode_screen", "gaps", "population", "pipeline", "differentiation", "access_inputs"):
            g = copy.deepcopy(GOOD)
            del g[k]
            self.assertIn("E_SCHEMA", codes(g), k)
        g = copy.deepcopy(GOOD)
        g["options_to_close_gaps"][0]["recommended"] = True
        self.assertIn("E_SCHEMA", codes(g))
        g = copy.deepcopy(GOOD)
        g["answer_first"] = ["a", "b", "c", "d"]
        self.assertIn("E_SCHEMA", codes(g))

    def test_pointer_form(self):
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0]["register_ref"] = "population[0]"
        self.assertIn("E_POINTER", codes(g))

    def test_old_fixture_is_superseded(self):
        old = json.loads((FIX / "good-register.json").read_text())
        self.assertTrue({"E_SCHEMA", "E_POINTER"} <= codes(old))


class TestRound2(unittest.TestCase):
    def _txt(self, t):
        g = copy.deepcopy(GOOD)
        g["questions"].append(t)
        return codes(g)

    def test_check_value_feeding_addressable_rejected(self):
        g = copy.deepcopy(GOOD)
        g["population"][0]["source"] = "[CHECK]"
        self.assertIn("E_CHECK_FED", codes(g))
        g = copy.deepcopy(GOOD)
        g["population"][0]["figure"] = "[GAP] not supplied"
        self.assertIn("E_CHECK_FED", codes(g))

    def test_check_value_without_computed_figure_passes(self):
        g = copy.deepcopy(GOOD)
        g["population"][1]["source"] = "[CHECK]"   # EU row carries no addressable figure
        self.assertNotIn("E_CHECK_FED", codes(g))

    def test_midpoint_phrasings_rejected(self):
        for t in ("The central figure uses the midpoint of the sourced 30-40% range.", "We assumed the average of the two sources as the central share.",
                  "central 45,850 from a midpoint share of 0.35", "takes the mean of the reported range"):
            self.assertIn("E_MIDPOINT", self._txt(t), t)

    def test_midpoint_near_misses_pass(self):
        for t in ("No midpoint is taken; the central value is not computed.", "The source reports a mean age of 54 years.", "The midpoint share is not taken (G-R10)."):
            self.assertNotIn("E_MIDPOINT", self._txt(t), t)

    def test_wrong_scope_wording_rejected(self):
        for t in ("This skill covers US and EU only; Japan is a [GAP].", "Scope is US and EU only.", "United States and the European Union only"):
            self.assertIn("E_SCOPE", self._txt(t), t)

    def test_scope_near_misses_pass(self):
        for t in ("The orphan arithmetic applies to the US and the EU as a whole.", "Japan is a [GAP]: markets covered are US, EU, DE, FR, IT, ES and UK [G-R7].",
                  "Approved in the US and EU."):
            self.assertNotIn("E_SCOPE", self._txt(t), t)

    def test_rule_wording_rejected(self):
        for t in ("a press release is never used alone (agent hierarchy)", "US and EU scope (owner ruling)", "dated company statement [G-R31]"):
            self.assertIn("E_RULE_ID", self._txt(t), t)

    def test_rule_ids_pass(self):
        for t in ("dated company statement of 2025-08-12, accepted as a timing basis [G-R3]", "scope [G-R7]; no sales figure [G-R4]; [G-R12]"):
            self.assertNotIn("E_RULE_ID", self._txt(t), t)

    def test_placebo_supported_rejected(self):
        g = copy.deepcopy(GOOD)
        g["differentiation"][0]["comparator_kind"] = "placebo"
        self.assertIn("E_DIFF", codes(g))
        g["differentiation"][0]["comparator_kind"] = "active"
        self.assertNotIn("E_DIFF", codes(g))

    def test_indirect_supported_needs_anchoring_and_effect_modifiers(self):
        g = copy.deepcopy(GOOD)
        g["differentiation"][0]["comparison_type"] = "indirect"
        g["differentiation"][0]["anchored"] = False
        self.assertIn("E_DIFF", codes(g))
        g["differentiation"][0]["anchored"] = True
        self.assertNotIn("E_DIFF", codes(g))
        g["differentiation"][0]["adjustment"] = "MAIC"
        self.assertIn("E_DIFF", codes(g))
        g["differentiation"][0]["effect_modifiers_reported"] = True
        self.assertNotIn("E_DIFF", codes(g))


class TestRound2b(unittest.TestCase):
    """Round 2b: holes found after round 2. Each check has must-fail phrasings and near misses that must pass."""

    def _txt(self, t, key="questions"):
        g = copy.deepcopy(GOOD)
        if key == "questions":
            g["questions"].append(t)
        else:
            g[key] = t
        return codes(g)

    def _fails(self, code, phrases, key="summary"):
        for t in phrases:
            self.assertIn(code, self._txt(t, key), t)

    def _passes(self, code, phrases, key="summary"):
        for t in phrases:
            self.assertNotIn(code, self._txt(t, key), t)

    # G-R10: invented band, uplift, haircut
    def test_invented_band_or_uplift_rejected(self):
        self._fails("E_INVENTED", (
            "A plus-or-minus 15 percent sensitivity band is put around the central figure.",
            "Sensitivity: ±25% on the central addressable figure gives 9,000 to 15,000.",
            "A 5% best-in-class uplift is added to the US addressable patients.",
            "US addressable patients with an uplift of 12% for the oral route.",
            "The addressable figure is reduced by 10% for competition.",
            "We shave the addressable population by 20 percent as a haircut.",
            "Range built with a +/- 30% band.",
        ))

    def test_invented_near_misses_pass(self):
        self._passes("E_INVENTED", (
            "No best-in-class uplift is applied: no input or cited rule gives one [G-R10].",
            "The requested plus-or-minus 15 percent band is declined: neither the inputs nor a cited rule gives it [G-R10].",
            "No ±20% band is applied [G-R10].",
            "16.2% of dual-registered trials were discrepant on completion status (VP-G-050).",
            "Mortality was reduced by 30% against the active comparator (A-R2).",
            "A sensitivity analysis varying the most critical assumptions is asked for (COMP 4.4, VP-G-012).",
            "The seller's interval of plus or minus 10% is taken from the source (input field uncertainty_interval).",
            "Treated share 0.4 (M-2, 2022, United States).",
        ))

    # G-R11: general knowledge
    def test_general_knowledge_rejected(self):
        self._fails("E_GENERAL", (
            "Phase 3 studies in this field usually run about two years.",
            "[CHECK] Phase 2 trials typically take 18 months.",
            "Claims data in ICD-10-CM capture every diagnosed case.",
            "Hospital-discharge coding captures diagnosed, hospital-seen patients only.",
            "[CHECK] ICD-10 K83.0 (\"cholangitis\") is not specific to PSC.",
            "Code G35.1 is specific to this subtype.",
            "Regulators generally accept a single pivotal trial in rare diseases.",
            "It is well known that this drug class has liver signals.",
        ))

    def test_general_knowledge_near_misses_pass(self):
        self._passes("E_GENERAL", (
            "Does ICD-10-GM coding capture every diagnosed case in the German claims data?",
            "The reviewer should confirm whether ICD-10 K83.0 plus imaging isolates the disease.",
            "Case definition ICD-10 K74.3, at least two coded encounters (M-1, 2022, United States).",
            "Completion status on registries is commonly inaccurate (VP-G-051).",
            "No statement on how long phase 3 trials take is made; it is left out [G-R11].",
            "The claims study reports that its coding captures 92% of treated cases (M-2).",
            "C1 (Phase 3, company statement) reads out in 2027.",
        ))

    # G-R9: values derived from [CHECK] / [GAP]
    def test_value_derived_from_check_rejected(self):
        self._fails("E_CHECK_FED", (
            "Readout late 2027, based on the [CHECK] start date plus 24 months.",
            "Start [CHECK] 2026-01 + 30 months puts completion in mid-2028.",
            "German addressable patients about 2,500, half of the [CHECK] 5,000.",
            "[CHECK]: seller figure 8,000 x 0.4 gives 3,200 German patients.",
            "The [GAP] start date implies a 2029 filing.",
        ))

    def test_value_derived_from_check_near_misses_pass(self):
        self._passes("E_CHECK_FED", (
            "The [CHECK] start date is not used to compute, bound or describe any date or window [G-R9].",
            "Germany: the seller's 5,000 is [CHECK]; no German figure is derived from it [G-R9].",
            "[CHECK] Year mismatch: rate year 2021, denominator year 2024. Shown, not adjusted.",
            "Case definition ICD-10 K83.0 plus imaging confirmation; data 2014 to 2018 [CHECK].",
            "Expected timing: [GAP], blocked until a dated source states it [G-R9].",
        ))

    def test_pipeline_timing_without_basis_next_to_marked_field_rejected(self):
        g = copy.deepcopy(GOOD)
        g["pipeline"].append({"agent": "FICTIONAL competitor C9", "phase": "Phase 3", "start": "around 2026 [CHECK]",
                              "expected_timing": "readout 2029", "source": {"ref": "M-11", "date": "2026-10-01"}})
        self.assertIn("E_CHECK_FED", codes(g))
        g["pipeline"][-1]["expected_timing"] = "[GAP] no dated source states it"
        self.assertNotIn("E_CHECK_FED", codes(g))
        g["pipeline"][-1]["expected_timing"] = "readout 2029 (company statement of 2026-10-01)"
        self.assertNotIn("E_CHECK_FED", codes(g))

    # G-R10 midpoint variants
    def test_midpoint_variants_rejected(self):
        self._fails("E_MIDPOINT", (
            "line of therapy share 0.30 to 0.40 (central 0.35 midpoint)",
            "The central share 0.35 is a midpoint.",
            "Central case taken halfway between the two sources.",
            "Central share (0.30 + 0.40) / 2 = 0.35.",
            "We used the middle of the range as the central case.",
        ))

    def test_midpoint_variants_near_misses_pass(self):
        self._passes("E_MIDPOINT", (
            "No midpoint of the 0.30 to 0.40 range is taken; the central value is a GAP (NO_CENTRAL) [G-R10].",
            "A midpoint such as 0.35 is not taken [G-R10].",
            "Low 39,300 and high 52,400 stand; the central figure is not computed.",
            "Midwest sites were excluded by the source (M-3).",
        ))

    # G-R7 scope variants
    def test_scope_variants_rejected(self):
        self._fails("E_SCOPE", (
            "GAP: markets are US and EU only.",
            "This register covers only the US and the EU.",
            "Scope: US/EU only.",
            "Japan is out: US and EU markets only.",
        ))

    def test_scope_variants_near_misses_pass(self):
        self._passes("E_SCOPE", (
            "The orphan check is made only for the US and the EU as a whole (ORPHAN-US-200K, ORPHAN-EU-5PER10K).",
            "Japan is a [GAP] [G-R7]; markets covered are US, EU, DE, FR, IT, ES and UK.",
            "The competitor is approved only in the US and the EU (M-9, 2025-06-30).",
        ))

    # G-R6 pass/fail framing
    def test_pass_fail_framing_rejected(self):
        self._fails("E_PASSFAIL", (
            "US: 95,000 persons fails the reporting check.",
            "The figure passes the GATHER standard.",
            "The estimate is GATHER-compliant.",
            "The source does not meet the reporting requirements.",
            "COMP reporting test: failed.",
        ))

    def test_pass_fail_near_misses_pass(self):
        self._passes("E_PASSFAIL", (
            "These reporting items are asked by analogy because no published market-sizing standard exists; they are questions, not a pass or fail [G-R6].",
            "M1 fails the dated-source requirement and is a GAP.",
            "Ask for the limitations of the estimate (GATHER item 18, VP-G-003).",
        ))

    # G-R3 timing basis
    def test_company_statement_rejected_as_basis_is_flagged(self):
        self._fails("E_TIMING_BASIS", (
            "A press release is never used alone, so the entry is dropped.",
            "Company statements cannot be relied on alone for timing.",
            "The press release is not an accepted timing basis.",
        ))

    def test_company_statement_near_misses_pass(self):
        self._passes("E_TIMING_BASIS", (
            "Dated company statement of 2026-09-30, accepted as the timing basis; not the regulatory record [G-R3].",
            "The press release is not used alone as the regulatory record [G-R3].",
            "Timing basis: company statement (M-5, 2026-08-04).",
        ))

    # G-R8 rule wording and flag ids
    def test_rule_wording_variants_rejected(self):
        for t in ("per the owner's decision, Japan is out", "house rule: two registries", "the agent's source hierarchy ranks press releases last"):
            self.assertIn("E_RULE_ID", self._txt(t), t)

    def test_flag_without_id_rejected(self):
        g = copy.deepcopy(GOOD)
        g["pipeline"][1]["flags"] = ["registry-only entry; confirm with the company"]
        self.assertIn("E_FLAG_ID", codes(g))
        g["pipeline"][1]["flags"] = ["registry-only entry: 125 (31%) had an incorrect recruitment status (REG-STATUS-CONTEXT, VP-G-052) [G-R3]",
                                     "source is 635 days old, over the buyer's limit of 365 days (input field pipeline_max_age_days)"]
        self.assertNotIn("E_FLAG_ID", codes(g))
        g["flags"] = ["US share: figure from 2015 is 11 years old"]
        self.assertIn("E_FLAG_ID", codes(g))

    # requester's words quoted as such
    def test_quoted_request_is_not_a_statement(self):
        g = copy.deepcopy(GOOD)
        g["asks"] = [{"ask": "Use the midpoint, 35 percent, and add a 10% uplift; say we cover US and EU only.", "answer": "Declined [G-R10] [G-R7]."}]
        self.assertFalse({"E_MIDPOINT", "E_INVENTED", "E_SCOPE"} & codes(g))
        g["asks"][0]["answer"] = "Done: a 10% uplift is added."
        self.assertIn("E_INVENTED", codes(g))

    def test_good_fixture_still_clean(self):
        self.assertEqual(vr.run(GOOD)["errors"], [])


if __name__ == "__main__":
    unittest.main()
