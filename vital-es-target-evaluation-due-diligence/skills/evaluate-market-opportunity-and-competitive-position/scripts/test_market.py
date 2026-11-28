import copy
import json
import tempfile
import unittest
from pathlib import Path

import market_check as mk

HERE = Path(__file__).resolve().parent
GOOD = json.loads((HERE.parent / "evals" / "fixtures" / "good-market-input.json").read_text())


def out(d):
    return mk.run(d)


COUNTRY = json.loads((HERE.parent / "evals" / "fixtures" / "good-country-input.json").read_text())


class TestCountryPatients(unittest.TestCase):
    """Country-level patient outputs for the revenue skill (added 7 November 2026)."""

    def test_known_answers_per_country(self):
        cp = out(COUNTRY)["country_patients"]
        self.assertEqual(cp["US"]["patients"], {"low": 24000, "mid": 32000, "high": 40000})
        self.assertEqual(cp["DE"]["patients"], {"low": 4000, "mid": 5000, "high": 6000})
        self.assertEqual(cp["FR"]["patients"], {"low": 3000, "mid": 4200, "high": 5600})
        self.assertEqual(cp["DE"]["geography"], "Germany")
        self.assertEqual(cp["DE"]["figure_year"], 2022)

    def test_unsourced_countries_are_gaps_never_proxies(self):
        o = out(COUNTRY)
        for c in ("IT", "ES", "UK"):
            self.assertEqual(o["country_patients"][c]["state"], "GAP")
            self.assertIn("consequence", o["country_patients"][c])
        self.assertEqual(sorted(g["market"] for g in o["gaps"] if g.get("field") == "country_patients"), ["ES", "IT", "UK"])

    def test_geography_mismatch_is_a_gap_and_the_run_continues(self):
        d = copy.deepcopy(COUNTRY)
        d["markets"][1]["population"]["geography"] = "European Union"
        o = out(d)
        de = d["markets"][1]["market"]
        self.assertEqual(o["markets"][de]["state"], "GAP")
        self.assertEqual(o["markets"][de]["code"], "E_GEO")
        self.assertEqual(o["country_patients"][de]["state"], "GAP")
        self.assertTrue(any(g.get("code") == "E_GEO" and g["market"] == de for g in o["gaps"]))
        self.assertEqual(o["country_patients"]["US"]["state"], "supplied")   # the other markets continue

    def test_single_country_orphan_check_is_not_computed(self):
        self.assertEqual(out(COUNTRY)["markets"]["DE"]["orphan_threshold"]["state"], "not computed")

    def test_earlier_inputs_are_unchanged(self):
        self.assertNotIn("country_patients", out(GOOD))

    def test_other_markets_still_rejected(self):
        d = copy.deepcopy(COUNTRY)
        d["markets"][1]["market"] = "JP"
        with self.assertRaises(mk.InputError) as cm:
            out(d)
        self.assertEqual(cm.exception.code, "E_MARKET")


class TestPopulation(unittest.TestCase):
    def test_us_known_answers(self):
        s = out(GOOD)["markets"]["US"]["scenarios"]
        self.assertEqual((s["low"], s["central"], s["high"]), (24000, 36000, 53200))

    def test_eu_per_100000_uses_sourced_denominator(self):
        self.assertEqual(out(GOOD)["markets"]["EU"]["scenarios"]["central"], 18900)

    def test_per_100000_without_denominator_is_market_gap(self):
        # Round 2b: intake.md item 4 makes a missing denominator a [GAP]; the run no longer stops (was exit 1) [G-R1]
        g = copy.deepcopy(GOOD)
        del g["markets"][1]["denominator"]
        o = out(g)
        self.assertEqual((o["markets"]["EU"]["state"], o["markets"]["EU"]["code"]), ("GAP", "E_UNIT"))
        self.assertIn("denominator", o["markets"]["EU"]["consequence"])
        self.assertEqual(o["markets"]["US"]["scenarios"]["central"], 36000)   # the other market continues

    def test_unknown_unit_still_rejected(self):
        g = copy.deepcopy(GOOD)
        g["markets"][1]["population"]["unit"] = "per_capita"
        with self.assertRaises(mk.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_UNIT")

    def test_geography_mismatch_is_gap_not_proxied(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["geography"] = "Germany"
        o = out(g)
        self.assertEqual(o["markets"]["US"]["state"], "GAP")
        self.assertNotIn("scenarios", o["markets"]["US"])
        self.assertEqual(o["markets"]["EU"]["scenarios"]["central"], 18900)                 # the EU continues
        self.assertTrue(any(x.get("code") == "E_GEO" and "Germany" in x["consequence"] for x in o["gaps"]))

    def test_share_geography_mismatch_is_gap(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["shares"][0]["geography"] = "France"
        o = out(g)
        self.assertEqual(o["markets"]["US"]["state"], "GAP")

    def test_cli_exit_0_on_geography_gap(self):
        import subprocess, sys, tempfile
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["geography"] = "Japan"
        f = Path(tempfile.mkdtemp()) / "g.json"
        f.write_text(json.dumps(g))
        r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "market_check.py"), str(f)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_funnel_kinds(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["shares"][0]["kind"] = "diagnosed"
        g["markets"][0]["shares"][1]["kind"] = "treated"
        self.assertEqual(out(g)["markets"]["US"]["funnel_factors_not_supplied"], ["eligible_by_label", "line_of_therapy", "biomarker"])
        g["markets"][0]["shares"][1]["kind"] = "guess"
        with self.assertRaises(mk.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_SHARE")

    def test_missing_source_year_geography_is_a_gap_and_the_run_continues(self):
        # intake.md: a figure not given is a [GAP] with the consequence stated; SKILL.md rule 1 matches (no stop).
        for key, code in (("source", "E_SOURCE"), ("year", "E_YEAR"), ("geography", "E_GEO")):
            g = copy.deepcopy(GOOD)
            del g["markets"][0]["population"][key]
            m0 = g["markets"][0]["market"]
            o = out(g)
            self.assertEqual(o["markets"][m0]["state"], "GAP", key)
            self.assertEqual(o["markets"][m0]["code"], code, key)
            self.assertTrue(any(x.get("market") == m0 and x.get("code") == code and "not estimated" in x["consequence"] for x in o["gaps"]), key)
            others = [m["market"] for m in g["markets"][1:]]
            for mk_ in others:
                self.assertNotEqual(o["markets"][mk_].get("code"), code, (key, mk_))

    def test_share_missing_year_makes_market_gap(self):
        g = copy.deepcopy(GOOD)
        del g["markets"][0]["shares"][0]["year"]
        o = out(g)
        self.assertEqual(o["markets"][g["markets"][0]["market"]]["state"], "GAP")

    def test_cli_exit_0_on_missing_source(self):
        import tempfile, json as _j
        g = copy.deepcopy(GOOD)
        del g["markets"][0]["population"]["source"]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            _j.dump(g, f)
        self.assertEqual(mk.main(["x", f.name]), 0)

    def test_check_marker_accepted_as_source(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["source"] = "[CHECK]"
        self.assertIn("US", out(g)["markets"])

    def test_future_year_rejected(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["year"] = 2030
        with self.assertRaises(mk.InputError):
            out(g)

    def test_share_outside_zero_one_rejected(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["shares"][1]["fraction"] = 1.4
        with self.assertRaises(mk.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_SHARE")

    def test_old_figure_flagged_against_buyer_limit(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["year"] = 2015
        self.assertTrue(any("years old" in f for f in out(g)["flags"]))

    def test_no_population_is_gap(self):
        g = copy.deepcopy(GOOD)
        del g["markets"][0]["population"]
        o = out(g)
        self.assertIsNone(o["markets"]["US"])
        self.assertTrue(any("no addressable population" in x["consequence"] for x in o["gaps"]))

    def test_no_shares_is_gap_and_figure_is_population_not_addressable(self):
        self.assertTrue(any(x["field"] == "shares" for x in out(GOOD)["gaps"]))

    def test_other_market_rejected(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["market"] = "JP"
        with self.assertRaises(mk.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_MARKET")


class TestOrphan(unittest.TestCase):
    def test_us_threshold_boundary_is_less_than(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["figure"] = 200000
        self.assertFalse(out(g)["markets"]["US"]["orphan_threshold"]["below_200000"])
        g["markets"][0]["population"]["figure"] = 199999
        self.assertTrue(out(g)["markets"]["US"]["orphan_threshold"]["below_200000"])

    def test_eu_threshold_boundary_is_not_more_than_five(self):
        g = copy.deepcopy(GOOD)
        g["markets"][1]["population"]["unit"] = "persons"
        g["markets"][1]["population"]["figure"] = 225000  # exactly 5 in 10,000 of 450,000,000
        self.assertTrue(out(g)["markets"]["EU"]["orphan_threshold"]["not_more_than_5"])
        g["markets"][1]["population"]["figure"] = 225001
        self.assertFalse(out(g)["markets"]["EU"]["orphan_threshold"]["not_more_than_5"])

    def test_eu_without_denominator_for_persons_is_gap(self):
        g = copy.deepcopy(GOOD)
        g["markets"][1]["population"]["unit"] = "persons"
        g["markets"][1]["population"]["figure"] = 50000
        del g["markets"][1]["denominator"]
        self.assertTrue(any(x["field"] == "denominator" for x in out(g)["gaps"]))

    def test_incidence_gets_no_orphan_flag(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["basis"] = "incidence"
        self.assertNotIn("orphan_threshold", out(g)["markets"]["US"])

    def test_disabled_rule_prints_check(self):
        rules = json.loads((HERE.parent / "references" / "rules" / "market-rules.json").read_text())
        for r in rules["rules"]:
            if r["id"] == "ORPHAN-US-200K":
                r["status"] = "[CHECK]"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(rules, f)
        o = mk.run(GOOD, f.name)
        self.assertNotIn("orphan_threshold", o["markets"]["US"])
        self.assertTrue(any("ORPHAN-US-200K" in m for m in o["checks"]))


class TestPipeline(unittest.TestCase):
    def test_registry_only_entry_flagged(self):
        p = {x["agent"]: x for x in out(GOOD)["pipeline"]}
        self.assertTrue(any("registry-only" in f for f in p["FICTIONAL competitor C2"]["flags"]))
        self.assertFalse(any("registry-only" in f for f in p["FICTIONAL competitor C1"]["flags"]))

    def test_source_age_in_days(self):
        p = {x["agent"]: x for x in out(GOOD)["pipeline"]}
        self.assertEqual(p["FICTIONAL competitor C1"]["source_age_days"], 95)

    def test_undated_source_rejected(self):
        g = copy.deepcopy(GOOD)
        del g["pipeline"][0]["source"]["date"]
        with self.assertRaises(mk.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_PIPELINE")

    def test_source_after_reference_date_rejected(self):
        g = copy.deepcopy(GOOD)
        g["pipeline"][0]["source"]["date"] = "2027-01-01"
        with self.assertRaises(mk.InputError):
            out(g)

    def test_missing_timing_is_gap(self):
        g = copy.deepcopy(GOOD)
        g["pipeline"][0]["expected_timing"] = ""
        self.assertTrue(any("launch timing" in x["consequence"] for x in out(g)["gaps"]))

    def test_empty_pipeline_is_gap(self):
        g = copy.deepcopy(GOOD)
        g["pipeline"] = []
        self.assertTrue(any(x["field"] == "pipeline" for x in out(g)["gaps"]))


class TestDifferentiation(unittest.TestCase):
    def test_only_register_backed_noncrosstrial_claims_count(self):
        d = out(GOOD)["differentiation"]
        self.assertEqual((d["supported"], d["not_counted"]), (1, 2))
        states = [c["state"] for c in d["claims"]]
        self.assertEqual(states, ["supported", "not counted", "not counted"])

    def test_cross_trial_reason_names_the_source(self):
        c = out(GOOD)["differentiation"]["claims"][1]
        self.assertIn("cross-trial", c["reason"])
        self.assertIn("FDA 2006", c["reason"])

    def test_indirect_comparison_counts_unless_unanchored(self):
        # round 2 (G-R2; VP-G-070, VP-G-071): unanchored -> not counted; anchoring not stated -> counted with a reviewer check
        g = copy.deepcopy(GOOD)
        g["differentiation"][1]["comparison_type"] = "indirect"
        d = out(g)["differentiation"]
        self.assertEqual(d["supported"], 2)
        self.assertIn("anchoring is not stated", d["claims"][1]["reason"])
        g["differentiation"][1]["anchored"] = False
        self.assertEqual(out(g)["differentiation"]["supported"], 1)
        g["differentiation"][1]["anchored"] = None
        g["differentiation"][1]["adjustment"] = "unanchored"
        self.assertEqual(out(g)["differentiation"]["supported"], 1)
        g["differentiation"][1]["adjustment"] = "NMA"
        g["differentiation"][1]["anchored"] = True
        c = out(g)["differentiation"]["claims"][1]
        self.assertEqual(c["state"], "supported")
        self.assertNotIn("anchoring is not stated", c["reason"])

    def test_sponsor_statement_never_counts(self):
        g = copy.deepcopy(GOOD)
        g["differentiation"][2]["comparison_type"] = "head_to_head"
        self.assertEqual(out(g)["differentiation"]["supported"], 1)

    def test_bad_comparison_or_basis_rejected(self):
        g = copy.deepcopy(GOOD)
        g["differentiation"][0]["comparison_type"] = "vibes"
        with self.assertRaises(mk.InputError):
            out(g)
        g = copy.deepcopy(GOOD)
        g["differentiation"][0]["basis"][0]["kind"] = "press_release"
        with self.assertRaises(mk.InputError):
            out(g)


class TestBoundaries(unittest.TestCase):
    def test_price_and_sales_fields_rejected(self):
        for key in ("peak_sales", "launch_price", "coverage", "listing_date"):
            g = copy.deepcopy(GOOD)
            g["markets"][0][key] = 1
            with self.assertRaises(mk.InputError) as c:
                out(g)
            self.assertEqual(c.exception.code, "E_PRICING", key)

    def test_access_inputs_are_gap_with_consequence(self):
        a = out(GOOD)["access_inputs"]
        self.assertEqual(a["state"], "GAP")
        self.assertIn("vital-pharma-market-access", a["consequence"])
        self.assertIn("draft 0.1.0", a["consequence"])

    def test_no_sales_figure_statement_and_context_only(self):
        o = out(GOOD)
        self.assertIn("no peak-sales", o["no_sales_figure"])
        self.assertIn("54 of 260", o["context_note"])

    def test_every_rule_has_status_and_passage(self):
        for r in json.loads((HERE.parent / "references" / "rules" / "market-rules.json").read_text())["rules"]:
            self.assertIn(r["status"], ("VERIFIED", "PARTIAL", "[CHECK]"))
            self.assertTrue(r["passage"])

class TestRulesMatchRegisteredPassages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json as _j
        base = Path(__file__).resolve().parent.parent
        reg = _j.loads((base / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"] for e in reg["passages"]}
        cls.rules = {r["id"]: r for r in _j.loads((base / "references" / "rules" / "market-rules.json").read_text())["rules"]}

    def test_enabled_rules_resolve(self):
        for rid, r in self.rules.items():
            if r["status"] == "VERIFIED":
                self.assertTrue(r["passage_ids"], rid)
                for pid in r["passage_ids"]:
                    self.assertIn(pid, self.p, rid)

    def test_thresholds_in_passages(self):
        self.assertIn("less than 200,000", self.p["VP-G-020"])
        self.assertIn("not more than five in 10 thousand", self.p["VP-G-021"])
        self.assertIn("16.2%", self.p["VP-G-050"])
        self.assertIn("54", self.p["VP-G-060"])

    def test_prevalence_method_passages(self):
        self.assertIn("Complete prevalence", self.p["VP-G-010"])
        self.assertIn("justified", self.p["VP-G-011"])
        self.assertIn("Sensitivity analyses", self.p["VP-G-012"])
        self.assertIn("insufficient", self.p["VP-G-013"])
        self.assertIn("uncertainty", self.p["VP-G-002"])

    def test_population_reporting_gaps_and_flags(self):
        d = copy.deepcopy(GOOD)
        d["markets"][0]["population"].pop("measure", None)
        o = mk.run(d)
        self.assertTrue(any(g["field"] == "population.measure" for g in o["gaps"]))
        d["markets"][0]["population"]["measure"] = "complete_prevalence"
        d["markets"][0]["population"]["extrapolated"] = True
        d["markets"][0]["population"]["source_kind"] = "textbook"
        o = mk.run(d)
        flat = " ".join(str(x) for x in o["flags"]) if "flags" in o else json.dumps(o)
        self.assertIn("extrapolated", flat)
        self.assertIn("textbook", flat)

    def test_pipeline_registry_crosscheck_flag(self):
        d = copy.deepcopy(GOOD)
        d["pipeline"][0]["timing_basis"] = "registry"
        d["pipeline"][0]["registries_checked"] = 1
        o = mk.run(d)
        self.assertTrue(any("fewer than two registries" in f for f in o["pipeline"][0]["flags"]))
        d["pipeline"][0]["registries_checked"] = 2
        o = mk.run(d)
        self.assertFalse(any("fewer than two registries" in f for f in o["pipeline"][0]["flags"]))

    def test_tpp_and_tsd18_have_no_rule(self):
        # Honesty: TSD 18 + ISPOR ITC are read in full (VP-G-070/071, VP-G-080..) and cited in the
        # cross_trial refuse string, but there is still no separate market-rules.json rule id
        # "TSD18" / "ISPOR-ITC" (no invented rule enable).
        self.assertNotIn("TSD18", " ".join(self.rules))
        src = (Path(__file__).resolve().parent / "market_check.py").read_text()
        self.assertIn("VP-G-070", src)
        self.assertIn("TSD 18", src)
        self.assertIn("VP-G-080", src)
        self.assertIn("ISPOR ITC", src)


class TestRound2(unittest.TestCase):
    """Round 2 general fixes (rule ids G-R1..G-R12 in SKILL.md)."""

    def test_check_value_never_feeds_arithmetic(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["source"] = "[CHECK]"
        o = out(g)
        self.assertEqual(o["markets"]["US"]["state"], "GAP")
        self.assertEqual(o["markets"]["US"]["code"], "E_CHECK")
        self.assertIn("[G-R9]", o["markets"]["US"]["consequence"])
        self.assertIn("EU", o["markets"])   # other markets continue

    def test_check_marked_share_never_feeds_arithmetic(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["shares"][1]["fraction"] = "[CHECK] 0.4"
        self.assertEqual(out(g)["markets"]["US"]["code"], "E_CHECK")

    def test_range_without_central_takes_no_midpoint(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["shares"][0]["fraction"] = {"low": 0.3, "high": 0.4}
        o = out(g)
        sc = o["markets"]["US"]["scenarios"]
        self.assertIsNone(sc["central"])
        self.assertEqual(sc["low"], round(120000 * 0.3 * 0.4))
        self.assertEqual(sc["high"], round(190000 * 0.4 * 0.4))
        self.assertTrue(any(x.get("code") == "NO_CENTRAL" and "no midpoint" in x["consequence"] for x in o["gaps"]))
        self.assertEqual(o["markets"]["US"]["orphan_threshold"]["persons"], 150000)   # prevalence central is sourced

    def test_population_range_without_central_has_no_orphan_arithmetic(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["figure"] = {"low": 120000, "high": 190000}
        o = out(g)
        self.assertEqual(o["markets"]["US"]["orphan_threshold"]["state"], "not computed")
        self.assertIsNone(o["markets"]["US"]["scenarios"]["central"])

    def test_range_with_neither_central_nor_both_ends_rejected(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["shares"][0]["fraction"] = {"low": 0.3}
        with self.assertRaises(mk.InputError):
            out(g)

    def test_extrapolation_flag_carries_spatial_variation(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"].update({"measure": "complete_prevalence", "extrapolated": True})
        f = " ".join(out(g)["flags"])
        self.assertIn("spatial variations", f)
        self.assertIn("VP-G-011", f)

    def test_textbook_flag_carries_systematic_review_clause(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"].update({"measure": "complete_prevalence", "source_kind": "textbook"})
        f = " ".join(out(g)["flags"])
        self.assertIn("systematic review", f)
        self.assertIn("VP-G-013", f)

    def test_geography_gap_cites_spatial_variation(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["geography"] = "Japan"
        c = out(g)["markets"]["US"]["consequence"]
        self.assertIn("VP-G-011", c)
        self.assertIn("[G-R1]", c)

    def test_reporting_questions_ask_uncertainty_limitations_sensitivity(self):
        o = out(GOOD)
        q = {x["market"]: x for x in o["reporting_questions"]}["US"]
        joined = " ".join(q["ask_for"])
        for pid in ("VP-G-002", "VP-G-003", "VP-G-012"):
            self.assertIn(pid, joined)
        self.assertIn("not a pass/fail test", q["note"])
        self.assertIn("No published standard exists", o["standard_note"])

    def test_reporting_questions_drop_when_supplied(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"].update({"uncertainty_interval": [110000, 200000], "limitations": "registry under-ascertainment", "sensitivity_analysis": True})
        self.assertNotIn("US", {x["market"] for x in out(g)["reporting_questions"]})

    def test_registry_only_flag_quotes_31_percent(self):
        p = {x["agent"]: x for x in out(GOOD)["pipeline"]}
        f = " ".join(p["FICTIONAL competitor C2"]["flags"])
        self.assertIn("31%", f)
        self.assertIn("VP-G-052", f)
        self.assertIn("16.2%", f)

    def test_registries_disagree_flag_quotes_16_2_percent(self):
        g = copy.deepcopy(GOOD)
        g["pipeline"][1].update({"registries_checked": 2, "registries_disagree": True})
        f = " ".join(out(g)["pipeline"][1]["flags"])
        self.assertIn("disagree", f)
        self.assertIn("16.2%", f)
        self.assertIn("neither status is stated as fact", f)

    def test_company_statement_is_an_accepted_timing_basis(self):
        f = " ".join(out(GOOD)["pipeline"][0]["flags"])
        self.assertIn("dated company statement of 2026-08-04", f)
        self.assertIn("[G-R3]", f)
        self.assertNotIn("never used alone", f)

    def test_placebo_comparison_is_not_differentiation(self):
        g = copy.deepcopy(GOOD)
        g["differentiation"][0]["comparator_kind"] = "placebo"
        d = out(g)["differentiation"]
        self.assertEqual(d["claims"][0]["state"], "not counted")
        self.assertEqual(len(d["tpp_attributes_shown"]), 1)

    def test_active_comparator_head_to_head_counts(self):
        g = copy.deepcopy(GOOD)
        g["differentiation"][0]["comparator_kind"] = "active"
        c = out(g)["differentiation"]["claims"][0]
        self.assertEqual(c["state"], "supported")
        self.assertNotIn("comparator kind is not stated", c["reason"])

    def test_head_to_head_without_comparator_kind_asks_reviewer(self):
        c = out(GOOD)["differentiation"]["claims"][0]
        self.assertEqual(c["state"], "supported")
        self.assertIn("comparator kind is not stated", c["reason"])

    def test_anchored_maic_needs_effect_modifiers(self):
        g = copy.deepcopy(GOOD)
        g["differentiation"][1].update({"comparison_type": "indirect", "anchored": True, "adjustment": "MAIC"})
        c = out(g)["differentiation"]["claims"][1]
        self.assertEqual(c["state"], "not counted")
        self.assertIn("VP-G-072", c["reason"])
        g["differentiation"][1]["effect_modifiers_reported"] = True
        self.assertEqual(out(g)["differentiation"]["claims"][1]["state"], "supported")

    def test_scope_and_route_carry_rule_ids(self):
        o = out(GOOD)
        self.assertIn("US, EU, DE, FR, IT, ES and UK", o["scope"])
        self.assertIn("[G-R7]", o["scope"])
        self.assertIn("determine-commercial-viability builds a peak-sales range from analogs", o["no_sales_figure"])

    def test_new_tsd_passages_registered(self):
        reg = json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())
        p = {e["id"]: e for e in reg["passages"]}
        self.assertIn("all effect modifiers should be adjusted for", p["VP-G-072"]["text"])
        self.assertIn("must produce evidence", p["VP-G-073"]["text"])
        self.assertEqual(p["VP-G-072"]["access_date"], "2026-11-09")


class TestRound2b(unittest.TestCase):
    """Round 2b script gaps: rate without denominator is a GAP, denominator geography, one-object sources,
    [CHECK]-marked pipeline fields never feed timing, every flag carries an id."""

    def test_denominator_from_another_geography_is_gap(self):
        g = copy.deepcopy(GOOD)
        g["markets"][1]["denominator"]["geography"] = "France"
        o = out(g)
        self.assertEqual((o["markets"]["EU"]["state"], o["markets"]["EU"]["code"]), ("GAP", "E_GEO"))
        self.assertNotIn("scenarios", o["markets"]["EU"])

    def test_country_rate_with_eu_denominator_is_not_a_proxy(self):
        g = copy.deepcopy(GOOD)
        fr = copy.deepcopy(g["markets"][1])
        fr["market"] = "FR"
        fr["population"]["geography"] = "France"
        g["markets"].append(fr)            # France rate with the EU total as denominator
        o = out(g)
        self.assertEqual(o["markets"]["FR"]["code"], "E_GEO")
        self.assertEqual(o["country_patients"]["FR"]["state"], "GAP")
        self.assertEqual(o["markets"]["EU"]["scenarios"]["central"], 18900)

    def test_country_rate_without_denominator_is_gap_and_run_continues(self):
        g = copy.deepcopy(GOOD)
        g["markets"].append({"market": "FR", "population": {"basis": "prevalence", "figure": {"central": 1.5}, "unit": "per_10000", "year": 2020,
                                                             "geography": "France", "source": [{"ref": "M-12"}]}})
        o = out(g)
        self.assertEqual(o["markets"]["FR"]["code"], "E_UNIT")
        self.assertIn("denominator", o["markets"]["FR"]["consequence"])
        self.assertIn("[G-R1]", o["markets"]["FR"]["consequence"])
        self.assertEqual(o["markets"]["US"]["scenarios"]["central"], 36000)

    def test_per_10000_with_sourced_denominator(self):
        g = copy.deepcopy(GOOD)
        g["markets"][1]["population"]["unit"] = "per_10000"
        g["markets"][1]["population"]["figure"] = {"central": 0.42}
        self.assertEqual(out(g)["markets"]["EU"]["scenarios"]["central"], 18900)   # 0.42 per 10,000 = 4.2 per 100,000

    def test_single_source_object_accepted(self):
        g = copy.deepcopy(GOOD)
        g["markets"][0]["population"]["source"] = {"ref": "M-1", "what": "FICTIONAL registry report"}
        self.assertEqual(out(g)["markets"]["US"]["scenarios"]["central"], 36000)
        g["markets"][0]["population"]["source"] = {"what": "no ref"}
        self.assertEqual(out(g)["markets"]["US"]["code"], "E_SOURCE")

    def test_check_marked_start_never_feeds_timing(self):
        g = copy.deepcopy(GOOD)
        g["pipeline"].append({"agent": "FICTIONAL competitor C9", "phase": "Phase 3", "expected_timing": None,
                              "note": "phase 3 started in early 2026 [CHECK]", "source": {"ref": "M-11", "date": "2026-10-01"}})
        o = out(g)
        row = [r for r in o["pipeline"] if r["agent"] == "FICTIONAL competitor C9"][0]
        self.assertIsNone(row["expected_timing"])
        gap = [x for x in o["gaps"] if x["field"] == "pipeline FICTIONAL competitor C9 expected timing"][0]
        self.assertEqual(gap["code"], "E_CHECK")
        self.assertIn("[G-R9]", gap["consequence"])
        self.assertIn("note", gap["consequence"])

    def test_check_marked_timing_is_not_carried(self):
        g = copy.deepcopy(GOOD)
        g["pipeline"][0]["expected_timing"] = "readout late 2028 [CHECK]"
        o = out(g)
        self.assertIsNone(o["pipeline"][0]["expected_timing"])
        self.assertTrue(any(x.get("code") == "E_CHECK" and "C1" in x["field"] for x in o["gaps"]))

    def test_unmarked_timing_kept(self):
        o = out(GOOD)
        self.assertEqual(o["pipeline"][0]["expected_timing"], "readout 2027 (company statement)")
        self.assertFalse(any(x.get("code") == "E_CHECK" for x in o["gaps"]))

    def test_every_flag_carries_an_id(self):
        import validate_register as vr
        g = copy.deepcopy(GOOD)
        g["markets"][0]["max_figure_age_years"] = 1
        g["pipeline_max_age_days"] = 30
        g["pipeline"][1]["registries_disagree"] = True
        g["markets"][0]["population"]["extrapolated"] = True
        g["markets"][0]["population"]["source_kind"] = "textbook"
        o = out(g)
        fl = list(o["flags"]) + [f for r in o["pipeline"] for f in r["flags"]]
        self.assertGreaterEqual(len(fl), 6)
        for f in fl:
            self.assertRegex(f, vr.FLAG_ID, f)


if __name__ == "__main__":
    unittest.main()
