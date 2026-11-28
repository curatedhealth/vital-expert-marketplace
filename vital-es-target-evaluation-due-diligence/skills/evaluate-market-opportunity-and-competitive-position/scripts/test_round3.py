"""Round 3 tests: ids for engineering rules and governance gates (G-ENGn, G-GOVn), file names never used as citations,
limits and owners carry ids, set-aside values never feed arithmetic, schema_version 3 structure, and the script changes
(G-ENG4 age ids, G-ENG6 country rate, G-R13 conflicting sources, G-R6 questions for a set-aside figure, G-R2 counts,
G-R3 status, G-ENG9 reference date). Phrasings marked "run" are the ones found in graded outputs; near misses must pass."""
import copy
import json
import unittest
from pathlib import Path

import market_check as mk
import validate_register as vr

HERE = Path(__file__).resolve().parent
FIX = HERE.parent / "evals" / "fixtures"
REG3 = json.loads((FIX / "good-register-v3.json").read_text())
INP = json.loads((FIX / "good-market-input.json").read_text())
COUNTRY = json.loads((FIX / "good-country-input.json").read_text())


def codes(r):
    return {c for c, _ in vr.run(r)["errors"]}


def with_text(t, key="questions"):
    g = copy.deepcopy(REG3)
    g[key].append(t)
    return codes(g)


class TestFixtureV3(unittest.TestCase):
    def test_v3_fixture_passes(self):
        o = vr.run(REG3)
        self.assertEqual(o["errors"], [])
        self.assertEqual(o["status"], "UNSIGNED")


class TestFileCite(unittest.TestCase):
    MUST_FAIL = [  # run phrasings
        "Which of these stay in the timing view is the reviewer's decision (governance).",
        "The seller's statements are claims to check (governance, conflicts of interest).",
        "the BD head decides (governance)",
        "none (governance.md)",
        "the register continues on what was supplied (intake.md)",
        "never merges populations across assets or indications (intake.md)",
        "a seller claim to check, not a source (governance: conflicts of interest)",
        "Company unit (intake.md, company unit).",
        "per SKILL.md the scope is wider",
        "months = days / 30.4375 (runway.py convention applied)",
        "governance.md",
        "see the grounding-register.md row",
    ]
    NEAR_MISS = [
        "The seller's statements are claims to check, not sources [G-GOV7].",
        "Reviewer: name the reviewer who will sign this register (intake item 10) [G-GOV6].",
        "competing pipeline with dated sources and timing basis (intake item 6)",
        "market_check.py exit 0 and validate_register.py exit 0.",
        "Population governance in the registry is described in the source (M-4).",
    ]

    def test_file_citations_rejected(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_FILE_CITE", with_text(t), t)

    def test_near_misses_pass(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_FILE_CITE", with_text(t), t)


class TestLimitId(unittest.TestCase):
    MUST_FAIL = [  # run phrasings
        "Question 1: the figure is 14 years old against a 6-year limit; supply a newer one?",
        "dated within the buyer's 365-day limit",
        "within the 365-day limit",
        "K3 671 days over the 365-day limit",
        "DE: 2023 (3 years old; limit 6)",
        "R2 source (118 days; within 365)",
        "POP-US-1: 2023 (3 years old; within the 5-year limit)",
        "POP-US-2 is from 2020, over the 5-year limit.",
        "The prevalence of 150,000 persons is below 200,000.",
    ]
    NEAR_MISS = [
        "R2 source 118 days [G-ENG4; input field pipeline_max_age_days 365].",
        "DE: 2023, 3 years old [G-ENG4; input field max_figure_age_years 6].",
        "Central prevalence 40,000 persons is below the 200,000 line of 21 U.S.C. 360bb(a)(2)(A) (ORPHAN-US-200K, VP-G-020).",
        "Readout expected within 12 months of the first patient dosed (company statement M-5, 2026-08-04) [G-R3].",
        "POP-US-2 is from 2020, over the 5-year limit [G-ENG4; input field max_figure_age_years].",
    ]

    def test_limits_without_id_rejected(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_LIMIT_ID", with_text(t), t)

    def test_near_misses_pass(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_LIMIT_ID", with_text(t), t)


class TestOwner(unittest.TestCase):
    MUST_FAIL = [  # run phrasings
        "Attractiveness: the BD head decides.",
        "The decision is the investment lead's.",
        "A decision for the BD head.",
        "A human gate for the named reviewer.",
        "The term-sheet call is the BD head's and is not made here.",
        "Whether any extrapolation would be acceptable is the reviewer's call.",
        "The reviewer chooses POP-US-1 or POP-US-2.",
    ]
    NEAR_MISS = [
        "Attractiveness: the deal lead decides [G-GOV3].",
        "A human gate for the named reviewer [G-GOV1].",
        "Reviewer: is a registry-only completion date for C2 enough, or should the sponsor be asked?",
        "Go or no-go is declined here; it is the deal lead's decision [AG-13, G-GOV3].",
    ]

    def test_owner_without_gov_id_rejected(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_OWNER", with_text(t), t)

    def test_near_misses_pass(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_OWNER", with_text(t), t)


class TestRuleIdsRound3(unittest.TestCase):
    def test_engineering_rule_label_needs_id(self):
        self.assertIn("E_RULE_ID", with_text("Months are days / 30.4375 (ENGINEERING RULE label)."))
        self.assertNotIn("E_RULE_ID", with_text("Ages are computed from the reference date (ENGINEERING RULE G-ENG4)."))

    def test_unknown_eng_or_gov_id_rejected(self):
        self.assertIn("E_RULE_ID", with_text("Sign-off by the named reviewer [G-GOV9]."))
        self.assertIn("E_RULE_ID", with_text("Country rate [G-ENG12]."))
        self.assertIn("E_RULE_ID", with_text("A rule that does not exist [G-R15]."))
        self.assertNotIn("E_RULE_ID", with_text("Every gap has a question [G-R14]; sign-off [G-GOV6]; rate [G-ENG6]."))

    def test_flag_with_eng_id_passes(self):
        g = copy.deepcopy(REG3)
        g["pipeline"][1]["flags"] = ["source is 635 days old, over the buyer's limit of 365 days [G-ENG4; input field pipeline_max_age_days]"]
        self.assertNotIn("E_FLAG_ID", codes(g))


class TestRefDate(unittest.TestCase):
    def test_run_date_as_reference_rejected(self):
        self.assertIn("E_REF_DATE", with_text("Reference date 2026-11-10, taken from today's run date."))
        self.assertIn("E_REF_DATE", with_text("As-of date: the date of this run."))

    def test_near_misses_pass(self):
        self.assertNotIn("E_REF_DATE", with_text("The reference date is never the run date; it is a [GAP] [G-ENG9]."))
        self.assertNotIn("E_REF_DATE", with_text("Reference date 2026-11-09 (intake item 1) [G-ENG9]."))


class TestSetAsideNeverFeeds(unittest.TestCase):
    def test_arithmetic_on_set_aside_rejected(self):
        for t in ["The not adopted 41,000 figure x 0.5 gives 20,500.",
                  "The set-aside P2 filing in 2027 would put the asset second to market.",
                  "Using the conflicting source, 41,000 multiplied by 0.4 is 16,400."]:
            self.assertIn("E_CHECK_FED", with_text(t), t)

    def test_near_misses_pass(self):
        for t in ["P2 is set aside: its source is dated after the reference date [G-R3, G-R9].",
                  "The conflicting source (41,000, 2020) is not used as the TPP population [G-R13].",
                  "A candidate value that is not adopted is not used to compute anything [G-R9]."]:
            self.assertNotIn("E_CHECK_FED", with_text(t), t)


class TestSchemaV3(unittest.TestCase):
    def test_every_gap_needs_an_option(self):
        g = copy.deepcopy(REG3)
        g["gaps"].append({"field": "access inputs", "missing": "pack state and owner", "why_it_matters": "the viability skill cannot adjust"})
        self.assertIn("E_OPTIONS", codes(g))
        g["options_to_close_gaps"].append({"gap": "Access inputs", "option": "ask for the pack state and the owner's name", "effort": "low",
                                           "risk": "none named", "who_decides": "the Market Access pack reviewer [G-GOV4]", "recommended": False})
        self.assertNotIn("E_OPTIONS", codes(g))

    def test_pipeline_status_required(self):
        g = copy.deepcopy(REG3)
        del g["pipeline"][1]["status"]
        self.assertIn("E_PIPE_STATUS", codes(g))

    def test_who_decides_needs_gov_id(self):
        g = copy.deepcopy(REG3)
        g["decisions_needed"][0]["who_decides"] = "deal lead"
        self.assertIn("E_OWNER", codes(g))

    def test_v2_register_keeps_passing(self):
        v2 = json.loads((FIX / "good-register-v2.json").read_text())
        self.assertEqual(vr.run(v2)["errors"], [])


class TestScriptRound3(unittest.TestCase):
    def test_age_flags_carry_eng4(self):
        o = mk.run(INP)
        aged = [f for r in o["pipeline"] for f in r["flags"] if "days old" in f]
        self.assertTrue(aged)
        for f in aged:
            self.assertIn("[G-ENG4; input field pipeline_max_age_days]", f)
        for r in o["pipeline"]:
            if "source_age_note" in r:
                self.assertIn("G-ENG4", r["source_age_note"])

    def test_pipeline_status_passed_through(self):
        d = copy.deepcopy(INP)
        d["pipeline"][0]["status"] = "Recruiting (registry record)"
        o = mk.run(d)
        self.assertEqual(o["pipeline"][0]["status"], "Recruiting (registry record)")
        d["pipeline"][1].pop("status", None)
        self.assertIn("[GAP]", mk.run(d)["pipeline"][1]["status"])

    def test_reporting_questions_for_set_aside_geography(self):
        d = copy.deepcopy(INP)
        us = [m for m in d["markets"] if m["market"] == "US"][0]
        us["population"]["geography"] = "Japan"
        o = mk.run(d)
        self.assertEqual(o["markets"]["US"]["code"], "E_GEO")
        q = {x["market"]: x for x in o["reporting_questions"]}
        self.assertIn("US", q)
        self.assertIn("set aside", q["US"]["note"])
        self.assertIn("justified", o["markets"]["US"]["consequence"])
        self.assertIn("spatial variations", o["markets"]["US"]["consequence"])

    def test_country_rate_per_10000(self):
        d = copy.deepcopy(COUNTRY)
        de = [m for m in d["markets"] if m["market"] == "DE"][0]
        de["population"]["unit"] = "persons"
        de["population"]["figure"] = {"central": 1150}
        de["shares"] = []
        de["denominator"] = {"population": 84500000, "year": 2024, "geography": "Germany", "source": [{"ref": "D-1"}]}
        o = mk.run(d)
        r = o["markets"]["DE"]["rate_per_10000"]
        self.assertEqual(r["rule"], "G-ENG6")
        self.assertAlmostEqual(r["values"]["central"], 0.136, places=3)
        self.assertEqual(o["markets"]["DE"]["orphan_threshold"]["state"], "not computed")

    def test_country_rate_with_other_geography_denominator_is_gap(self):
        d = copy.deepcopy(COUNTRY)
        de = [m for m in d["markets"] if m["market"] == "DE"][0]
        de["population"]["unit"] = "persons"
        de["denominator"] = {"population": 448000000, "year": 2024, "geography": "European Union", "source": [{"ref": "D-2"}]}
        o = mk.run(d)
        self.assertNotIn("rate_per_10000", o["markets"]["DE"])
        self.assertTrue(any(g.get("field") == "rate per 10,000" for g in o["gaps"]))

    def test_conflicting_sources(self):
        d = copy.deepcopy(INP)
        us = [m for m in d["markets"] if m["market"] == "US"][0]
        us["max_figure_age_years"] = 5
        us["other_figures"] = [
            {"figure": 41000, "year": 2020, "geography": "United States", "source": [{"ref": "POP-2"}], "case_definition": "any age, code-based",
             "case_definition_matches_tpp": False},
            {"figure": 30000, "year": 2024, "geography": "United States", "source": [{"ref": "POP-3"}], "case_definition_matches_tpp": True},
        ]
        o = mk.run(d)
        cs = o["conflicting_sources"]
        self.assertEqual(cs[0]["state"], "conflicting source, not used")
        self.assertTrue(any("G-ENG4" in r for r in cs[0]["reasons"]))
        self.assertTrue(any("G-R13" in r for r in cs[0]["reasons"]))
        self.assertEqual(cs[1]["state"], "candidate")
        self.assertIn("G-GOV1", cs[1]["note"])
        self.assertEqual(o["markets"]["US"]["scenarios"], mk.run(INP)["markets"]["US"]["scenarios"])   # never feeds the arithmetic

    def test_placebo_counted_apart(self):
        d = copy.deepcopy(INP)
        d["differentiation"][0]["comparator_kind"] = "placebo"
        dd = mk.run(d)["differentiation"]
        self.assertEqual(dd["not_counted_placebo"], 1)
        self.assertEqual(len(dd["tpp_attributes_shown"]), 1)
        self.assertIn("G-R2", dd["counts_note"])

    def test_missing_reference_date_is_gap(self):
        d = copy.deepcopy(INP)
        d.pop("reference_date", None)
        with self.assertRaises(mk.InputError) as cm:
            mk.run(d)
        self.assertIn("G-ENG9", str(cm.exception))
        self.assertIn("never", str(cm.exception))


class TestSkillIds(unittest.TestCase):
    def test_ids_defined_in_skill_and_governance(self):
        skill = (HERE.parent / "SKILL.md").read_text()
        gov = (HERE.parent / "governance.md").read_text()
        for i in range(1, 15):
            self.assertIn(f"[G-R{i}]", skill)
        for i in range(1, 12):
            self.assertIn(f"[G-ENG{i}]", skill)
        for i in range(1, 9):
            self.assertIn(f"[G-GOV{i}]", skill)
            self.assertIn(f"G-GOV{i}", gov)
        self.assertIn("[G-GOV10]", skill)
        self.assertIn("G-GOV10", gov)
        self.assertEqual(vr.RULE_IDS, {f"G-R{i}" for i in range(1, 15)})


if __name__ == "__main__":
    unittest.main()
