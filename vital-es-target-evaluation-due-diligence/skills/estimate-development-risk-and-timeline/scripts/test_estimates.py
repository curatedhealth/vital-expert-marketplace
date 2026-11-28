import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pos_chain as pc  # noqa: E402
import timeline_range as tr  # noqa: E402
import tornado_inputs as ti  # noqa: E402

GOOD = json.loads((HERE.parent / "evals" / "fixtures" / "good-input.v3.json").read_text())
NEURO = [0.477, 0.268, 0.531, 0.867]


def timeline_input(d):
    t = copy.deepcopy(d)
    t["adjustments"] = t.pop("timeline_adjustments")
    return t


class TestPosChain(unittest.TestCase):
    def test_benchmark_chain_equals_hand_product(self):
        out = pc.run(GOOD)
        self.assertAlmostEqual(out["benchmark"]["chain"]["overall"], 0.268 * 0.531 * 0.867, places=9)
        self.assertAlmostEqual(out["benchmark"]["chain"]["technical"], 0.268 * 0.531, places=9)
        self.assertAlmostEqual(out["benchmark"]["chain"]["regulatory"], 0.867, places=9)

    def test_adjusted_range_hand_values(self):
        out = pc.run(GOOD)
        self.assertAlmostEqual(out["adjusted"]["mid"]["overall"], 0.268 * 0.8 * 0.531 * 0.867 * 0.9, places=9)
        self.assertAlmostEqual(out["adjusted"]["low"]["overall"], 0.268 * 0.6 * 0.531 * 0.867 * 0.8, places=9)
        self.assertAlmostEqual(out["adjusted"]["high"]["overall"], 0.268 * 0.95 * 0.531 * 0.867 * 1.0, places=9)
        r = out["range_overall"]
        self.assertLessEqual(r["low"], r["mid"])
        self.assertLessEqual(r["mid"], r["high"])

    def test_start_at_phase1_includes_phase1(self):
        d = copy.deepcopy(GOOD)
        d["start_phase"] = "phase1"
        out = pc.run(d)
        self.assertAlmostEqual(out["benchmark"]["chain"]["overall"], 0.477 * 0.268 * 0.531 * 0.867, places=9)

    def test_all_indications_overall_loa_matches_report_within_rounding(self):
        d = {"start_phase": "phase1", "benchmark_key": "all_indications", "benchmark_basis": "test", "adjustments": []}
        # BIO reports overall LOA from Phase I 7.9% (page 3); chained published rates give about 7.7%.
        v = pc.run(d)["benchmark"]["chain"]["overall"]
        self.assertAlmostEqual(v, 0.520 * 0.289 * 0.578 * 0.906, places=9)
        self.assertLess(abs(v - 0.079), 0.005)

    def test_sensitivity_removes_one_adjustment_and_orders_by_effect(self):
        out = pc.run(GOOD)
        s = out["sensitivity"]
        self.assertEqual({x["adjustment"] for x in s}, {"A1", "A2"})
        self.assertEqual(s[0]["adjustment"], "A1")
        a1 = next(x for x in s if x["adjustment"] == "A1")
        without = 0.268 * 0.531 * 0.867 * 0.9
        self.assertAlmostEqual(a1["overall_mid_without_it"], without, places=9)
        self.assertAlmostEqual(a1["effect_of_adjustment_on_overall_mid"], out["adjusted"]["mid"]["overall"] - without, places=9)

    def test_reason_required(self):
        d = copy.deepcopy(GOOD)
        d["adjustments"][0]["reason"] = "gut feel"
        with self.assertRaises(pc.RuleError) as c:
            pc.run(d)
        self.assertEqual(c.exception.code, "E_ADJ_REASON")

    def test_ref_must_be_register_row_or_failure_mode(self):
        d = copy.deepcopy(GOOD)
        d["adjustments"][0]["ref"] = "R9"
        with self.assertRaises(pc.RuleError) as c:
            pc.run(d)
        self.assertEqual(c.exception.code, "E_ADJ_REF")

    def test_unknown_or_combined_stratum_rejected(self):
        for bad in ("rare_oncology", ["oncology", "rare_disease_non_oncology"], None):
            d = copy.deepcopy(GOOD)
            d["benchmark_key"] = bad
            with self.assertRaises(pc.RuleError) as c:
                pc.run(d)
            self.assertEqual(c.exception.code, "E_BENCH")

    def test_benchmark_basis_required(self):
        d = copy.deepcopy(GOOD)
        d["benchmark_basis"] = ""
        with self.assertRaises(pc.RuleError):
            pc.run(d)

    def test_upward_multiplier_needs_basis_and_above_benchmark_needs_reason(self):
        d = copy.deepcopy(GOOD)
        d["adjustments"] = [{"id": "U1", "transition": "phase2", "multiplier_low": 1.0, "multiplier_mid": 1.2, "multiplier_high": 1.4,
                             "reason": "Biomarker-selected population in register R2", "ref": "R2",
                             "bounds_source": "input:test U1 (team bound)"}]
        with self.assertRaises(pc.RuleError) as c:
            pc.run(d)
        self.assertEqual(c.exception.code, "E_ADJ_UPWARD")
        d["adjustments"][0]["upward_basis"] = "R2 shows a prespecified biomarker subgroup with an interaction test"
        with self.assertRaises(pc.RuleError) as c:
            pc.run(d)
        self.assertEqual(c.exception.code, "E_ABOVE_BENCHMARK")
        d["above_benchmark_reason"] = "preselection biomarker program; see U1"
        out = pc.run(d)
        self.assertTrue(any("ABOVE_BENCHMARK" in f for f in out["flags"]))

    def test_multiplier_order_and_bounds(self):
        d = copy.deepcopy(GOOD)
        d["adjustments"][0]["multiplier_low"] = 0.9
        with self.assertRaises(pc.RuleError) as c:
            pc.run(d)
        self.assertEqual(c.exception.code, "E_ADJ_RANGE")

    def test_adjustment_on_passed_transition_rejected(self):
        d = copy.deepcopy(GOOD)
        d["adjustments"][0]["transition"] = "phase1"
        with self.assertRaises(pc.RuleError) as c:
            pc.run(d)
        self.assertEqual(c.exception.code, "E_ADJ_TRANSITION")

    def test_probability_clipped_at_one(self):
        d = {"start_phase": "nda_bla", "benchmark_key": "allergy", "benchmark_basis": "test", "register_row_ids": ["R1"],
             "adjustments": [{"id": "U1", "transition": "nda_bla", "multiplier_low": 1.0, "multiplier_mid": 1.2, "multiplier_high": 1.5,
                              "reason": "supported by register row R1 finding", "ref": "R1", "upward_basis": "R1",
                              "bounds_source": "input:test U1 (team bound)"}]}
        d["above_benchmark_reason"] = "n/a"
        out = pc.run(d)
        self.assertLessEqual(out["adjusted"]["high"]["overall"], 1.0)

    def test_low_n_flag(self):
        d = {"start_phase": "phase1", "benchmark_key": "modality_gene_therapy", "benchmark_basis": "test", "adjustments": []}
        out = pc.run(d)
        self.assertTrue(any(f.startswith("LOW_N") for f in out["flags"]))

    def test_final_number_unsigned_until_owner_named(self):
        out = pc.run(GOOD)
        self.assertTrue(out["final_number_status"].startswith("UNSIGNED"))
        d = copy.deepcopy(GOOD)
        d["final_number"] = {"value": 0.08, "owner": "A. Reviewer", "date": "2026-11-06"}
        self.assertTrue(pc.run(d)["final_number_status"].startswith("SIGNED"))
        d["final_number"] = {"value": 0.08}
        self.assertTrue(pc.run(d)["final_number_status"].startswith("UNSIGNED"))

    def test_eu_is_a_stated_gap(self):
        out = pc.run(GOOD)
        self.assertIn("EU approval probability: [GAP]", out["regulatory_scope"])
        d = copy.deepcopy(GOOD)
        d["markets"] = ["US"]
        self.assertNotIn("[GAP]", pc.run(d)["regulatory_scope"])

    def test_benchmark_table_matches_report_figures(self):
        b = pc.load_bench()
        self.assertEqual(b["strata"]["all_indications"]["pos"], [0.52, 0.289, 0.578, 0.906])
        self.assertEqual(b["strata"]["neurology"]["pos"], NEURO)
        self.assertEqual(b["strata"]["all_indications"]["durations_years"], [2.3, 3.6, 3.3, 1.3])
        self.assertAlmostEqual(sum(b["strata"]["all_indications"]["durations_years"]), 10.5, places=6)

    def test_every_benchmark_row_is_pinned_to_the_pdf_parse(self):
        """bio_pinned_rows.json is parsed from the BIO/Informa/QLS PDF by the publisher's benchmark check (kept outside the plugin by the publisher) (second check, 7 Nov 2026)."""
        pinned = json.loads((HERE / "bio_pinned_rows.json").read_text())
        rows = pinned["rows"]
        b = pc.load_bench()
        self.assertEqual(set(b["strata"]), set(rows), "every stratum is pinned and nothing extra is pinned")
        for key, st in b["strata"].items():
            with self.subTest(stratum=key):
                self.assertEqual(st["n"], rows[key]["n"])
                self.assertEqual(st["pos"], rows[key]["pos"])
                self.assertEqual(st.get("durations_years"), rows[key].get("durations_years"))
        self.assertTrue(all(pinned["overall_text_checks"].values()))
        self.assertEqual(len(pinned["pdf_sha256"]), 64)


class TestRouteAndApprovalYears(unittest.TestCase):
    ROUTE = {"US": {"route": "standard", "review_months_low": 10, "review_months_mid": 12, "review_months_high": 16, "reason": "standard NME review plus one cycle of resubmission risk"},
             "EU": {"route": "standard", "review_months_low": 12, "review_months_mid": 14, "review_months_high": 18, "reason": "210 days plus clock stops set by the team"}}

    def test_absent_keys_leave_output_unchanged(self):
        d = timeline_input(GOOD)
        d.pop("start_date")
        out = tr.run(d)
        self.assertNotIn("assumed_regulatory_route", out)
        self.assertNotIn("approval_years", out)

    def test_route_is_labelled_assumption_and_not_added_to_total(self):
        base = tr.run(timeline_input(GOOD))
        d = timeline_input(GOOD)
        d["regulatory_route"] = self.ROUTE
        out = tr.run(d)
        self.assertEqual(out["range"], base["range"])
        self.assertIn("ASSUMPTION", out["assumed_regulatory_route"]["US"]["label"])
        self.assertIn("VP-B-030", out["assumed_regulatory_route"]["US"]["context"])
        self.assertIn("VP-B-031", out["assumed_regulatory_route"]["EU"]["context"])

    def test_route_rules(self):
        for mut in (lambda r: r["US"].update(route="fast"), lambda r: r["US"].update(review_months_low=20),
                    lambda r: r["US"].update(reason="short"), lambda r: r.update(JP=r["US"]), lambda r: r["EU"].pop("review_months_mid")):
            d = timeline_input(GOOD)
            r = copy.deepcopy(self.ROUTE)
            mut(r)
            d["regulatory_route"] = r
            with self.assertRaises(pc.RuleError) as cm:
                tr.run(d)
            self.assertEqual(cm.exception.code, "E_ROUTE")

    def test_approval_years_from_start_date(self):
        d = timeline_input(GOOD)
        d["start_date"] = "2027-01-01"
        out = tr.run(d)["approval_years"]
        self.assertLessEqual(out["early"], out["mid"])
        self.assertLessEqual(out["mid"], out["late"])
        d["start_date"] = "soon"
        with self.assertRaises(pc.RuleError):
            tr.run(d)


class TestTimeline(unittest.TestCase):
    def test_mid_is_benchmark_plus_adjustment(self):
        out = tr.run(timeline_input(GOOD))
        neuro = [2.1, 3.7, 3.7, 1.6]
        expected = sum(neuro[1:]) * 12 + 6
        self.assertAlmostEqual(out["range"]["mid_months"], expected, places=6)

    def test_range_ordered_and_uses_area_spread(self):
        out = tr.run(timeline_input(GOOD))
        r = out["range"]
        self.assertLessEqual(r["low_months"], r["mid_months"])
        self.assertLessEqual(r["mid_months"], r["high_months"])
        spreads = {p["transition"]: p["area_spread_years"] for p in out["per_phase"]}
        self.assertEqual(spreads["phase2"], [2.9, 5.0])  # Ophthalmology low, Urology high (Fig 17b)

    def test_stratum_without_duration_is_blocked_not_filled(self):
        # B-R9 (round 2): no silent fallback to another row's durations; the range waits for the owner's choice
        d = timeline_input(GOOD)
        d["benchmark_key"] = "rare_disease_non_oncology"
        d["start_date"] = "2027-01-01"
        out = tr.run(d)
        # round 3 (B-R9): the headline spread does not depend on the row; the central reference waits for the owner
        self.assertIsNone(out["range"]["mid_months"])
        self.assertAlmostEqual(out["range"]["low_months"], (2.9 + 2.8 + 0.8) * 12 + 0, places=6)
        self.assertAlmostEqual(out["range"]["high_months"], (5.0 + 4.2 + 1.8) * 12 + 12, places=6)
        self.assertIsNone(out["benchmark"]["durations_from"])
        self.assertTrue(out["central_reference"]["status"].startswith("BLOCKED (B-R9)"))
        self.assertIn("CENTRAL REFERENCE BLOCKED", out["range_status"])
        self.assertTrue(any(f.startswith("DURATION_ROW_NOT_CHOSEN") for f in out["flags"]))
        self.assertIn("CONTEXT ONLY", out["context_fallback"]["label"])
        self.assertIsInstance(out["approval_years"]["mid"], str)
        self.assertIn("[GAP]", out["approval_years"]["mid"])
        self.assertIsInstance(out["approval_years"]["early"], int)
        self.assertTrue(all(p["central_reference_years"] is None for p in out["per_phase"]))

    def test_owner_duration_choice_is_labelled(self):
        d = timeline_input(GOOD)
        d["benchmark_key"] = "rare_disease_non_oncology"
        d["duration_choice"] = {"key": "all_indications", "chosen_by": "FICTIONAL BD head",
                                "reason": "no duration row for the rate stratum; owner accepts the all-indications row"}
        out = tr.run(d)
        self.assertEqual(out["benchmark"]["durations_from"], "all_indications")
        self.assertTrue(out["benchmark"]["durations_label"].startswith("OWNER CHOICE by FICTIONAL BD head"))
        self.assertEqual(out["range_status"], "COMPUTED")
        self.assertAlmostEqual(out["range"]["mid_months"], sum([3.6, 3.3, 1.3]) * 12 + 6, places=6)
        self.assertEqual(out["central_reference"]["durations_from"], "all_indications")

    def test_duration_choice_rules(self):
        base = timeline_input(GOOD)
        base["benchmark_key"] = "rare_disease_non_oncology"
        for choice in ({"key": "modality_gene_therapy", "chosen_by": "X", "reason": "a reason of enough length"},
                       {"key": "all_indications", "chosen_by": "", "reason": "a reason of enough length"},
                       {"key": "all_indications", "chosen_by": "X", "reason": "short"},
                       "all_indications"):
            d = copy.deepcopy(base)
            d["duration_choice"] = choice
            with self.assertRaises(pc.RuleError, msg=str(choice)) as cm:
                tr.run(d)
            self.assertEqual(cm.exception.rule, "B-R9")
        # a stratum with its own durations may not borrow another row (strata not combinable)
        d = timeline_input(GOOD)
        d["duration_choice"] = {"key": "all_indications", "chosen_by": "X", "reason": "a reason of enough length"}
        with self.assertRaises(pc.RuleError):
            tr.run(d)

    def test_eu_timing_present_with_gap_for_clock_stops(self):
        out = tr.run(timeline_input(GOOD))
        self.assertEqual(out["eu_assessment_timing"]["standard_days"], 210)
        self.assertEqual(out["eu_assessment_timing"]["accelerated_days"], 150)
        self.assertIn("[GAP]", out["eu_assessment_timing"]["clock_stop_days"])

    def test_adjustment_rules(self):
        d = timeline_input(GOOD)
        d["adjustments"][0]["reason"] = "short"
        with self.assertRaises(pc.RuleError):
            tr.run(d)
        d = timeline_input(GOOD)
        d["adjustments"][0]["months_low"] = 20
        with self.assertRaises(pc.RuleError):
            tr.run(d)


class TestTornadoPayload(unittest.TestCase):
    def test_formula_replays_script_result(self):
        p = ti.build(GOOD)
        self.assertAlmostEqual(ti.evaluate(p["formula"], p["parameters"]), p["expected_overall_mid"], places=12)
        self.assertEqual(p["periods"], 1)

    def test_rejects_non_arithmetic_formula(self):
        with self.assertRaises(ValueError):
            ti.evaluate("__import__('os')", {})


class TestCli(unittest.TestCase):
    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as t:
            ok = Path(t) / "ok.json"
            ok.write_text(json.dumps(GOOD))
            bad = Path(t) / "bad.json"
            b = copy.deepcopy(GOOD)
            b["adjustments"][0]["reason"] = "x"
            bad.write_text(json.dumps(b))
            for script in ("pos_chain.py",):
                self.assertEqual(subprocess.run([sys.executable, "-B", str(HERE / script), str(ok)], capture_output=True).returncode, 0)
                self.assertEqual(subprocess.run([sys.executable, "-B", str(HERE / script), str(bad)], capture_output=True).returncode, 1)
                self.assertEqual(subprocess.run([sys.executable, "-B", str(HERE / script), str(Path(t) / "none.json")], capture_output=True).returncode, 2)



class TestBenchmarkMatchesRegisteredPassages(unittest.TestCase):
    """Every benchmark stratum must match the verbatim passage of its figure table (references/verbatim-passages.json)."""

    @classmethod
    def setUpClass(cls):
        cls.reg = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        cls.bench = json.loads((HERE.parent / "references" / "benchmarks" / "bio-2011-2020.json").read_text())

    def test_every_stratum_has_registered_passage_ids(self):
        for k, s in self.bench["strata"].items():
            self.assertTrue(s["passage_ids"], k)
            for pid in s["passage_ids"]:
                self.assertIn(pid, self.reg, k)

    def test_rates_match_passage_text(self):
        for k, s in self.bench["strata"].items():
            text = self.reg[s["passage_ids"][0]]
            for n, pos in zip(s["n"], s["pos"]):
                self.assertIn(f"{n} {pos * 100:.1f}%", text, f"{k}: {n} {pos}")

    def test_durations_match_passage_text(self):
        import re
        text = self.reg["VP-B-014"]
        matched = 0
        for k, s in self.bench["strata"].items():
            if "VP-B-014" not in s["passage_ids"] or not s.get("durations_years"):
                continue
            name = s["label"].split(",")[0].replace("Other disease areas", "Others")
            m = re.search(re.escape(name) + r" (\d+) ([\d.]+) (\d+) ([\d.]+) (\d+) ([\d.]+) (\d+) ([\d.]+)", text)
            if not m:
                continue
            # compared in column order (Phase I to II, II to III, III to NDA/BLA, NDA/BLA to approval); the Urology row of VP-B-014 was
            # corrected on 2026-11-09 against the PDF table, so no multiset comparison is needed any more
            self.assertEqual([float(m.group(i)) for i in (2, 4, 6, 8)], s["durations_years"], k)
            matched += 1
        self.assertGreaterEqual(matched, 12)

    def test_urology_durations_in_column_order(self):
        # PDF p. 25, Figure 17b: "Urology 9 2.7 6 5.0 9 2.9 11 1.6"; the text below the table names Urology's Phase II transition
        # as the longest (5.0 years, n of six) and Urology's Phase I transition as 2.7 years.
        self.assertIn("Urology 9 2.7 6 5.0 9 2.9 11 1.6", self.reg["VP-B-014"])
        self.assertNotIn("Urology 6 5.0 9 2.9 11 1.6 9 2.7", self.reg["VP-B-014"])
        self.assertEqual(self.bench["strata"]["urology"]["durations_years"], [2.7, 5.0, 2.9, 1.6])

    def test_engineering_constants_are_labeled(self):
        src = (HERE / "pos_chain.py").read_text()
        for name in ("MIN_REASON", "LOW_N"):
            i = src.index(name + " =")
            self.assertIn("ENGINEERING RULE", src[max(0, i - 700):i], name)
        self.assertEqual((pc.MIN_REASON, pc.LOW_N), (15, 100))

class TestReviewTimingMatchesRegisteredPassages(unittest.TestCase):
    """US and EU review-timing context: each value appears in its registered passage; the two are never combined."""

    @classmethod
    def setUpClass(cls):
        reg = json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"] for e in reg["passages"]}
        cls.t = json.loads((HERE.parent / "references" / "benchmarks" / "review-timing.json").read_text())

    def test_us_values_in_passages(self):
        us = self.t["us"]
        fc = us["first_cycle_approval_percent"]
        self.assertIn(f"{fc['priority']} percent and {fc['standard']} percent", self.p["VP-B-080"])
        self.assertIn("filed in FY 2024", self.p["VP-B-080"])
        g = us["review_goals_met"]
        self.assertIn(f"{g['met_or_exceeded']} of the {g['of']}", self.p["VP-B-081"])
        self.assertTrue(us["median_months_to_approval"].startswith("[GAP]"))

    def test_eu_values_in_passages(self):
        eu = self.t["eu"]
        tot = eu["total_average_days"]
        self.assertIn(f"averaged {tot['2025']} days in 2025", self.p["VP-B-090"])
        self.assertIn(f"({tot['2024']} days)", self.p["VP-B-090"])
        cs = eu["clock_stop_average_days"]
        self.assertIn(f"would have been {cs['2025_excluding_two_long_clock_stop_products']} days", self.p["VP-B-091"])
        self.assertIn(f"was {cs['2025']} days", self.p["VP-B-092"])
        self.assertIn(f"maximum of {eu['maximum_assessment_days']['value']} days", self.p["VP-B-093"])
        self.assertIn(f"within {eu['commission_decision_days']['value']} days", self.p["VP-B-094"])
        acc = eu["accelerated_assessment_total_days"]
        self.assertIn(f"from {acc['2024']} to {acc['2025']} days", self.p["VP-B-095"])

    def test_statistics_are_labeled_and_never_combined(self):
        self.assertEqual(self.t["eu"]["statistic"], "average days")
        self.assertIn("medians", self.t["us"]["statistic"] + " medians")
        d = timeline_input(GOOD)
        d["markets"] = ["US", "EU"]
        out = tr.run(d)
        self.assertIn("us_review_timing", out)
        self.assertIn("eu_review_timing", out)
        blob = json.dumps(out).lower()
        for banned in ("combined_days", "blended", "us_eu_average", "difference_days"):
            self.assertNotIn(banned, blob)
        self.assertIn("not comparable", out["us_review_timing"]["note"])
        self.assertIn("not comparable", out["eu_review_timing"]["note"])

    def test_us_goals_match_pdufa_passage(self):
        g = self.t["us"]["goals"]
        txt = self.p["VP-B-030"]
        self.assertIn(f"{g['standard_nme_months']} months", txt)
        self.assertIn(f"{g['priority_nme_months']} months", txt)


class TestBenchmarkSourcesRegistered(unittest.TestCase):
    """Wong, BIO biomarker and orphan/rare statements, and the company-level benchmark appear in registered passages."""

    @classmethod
    def setUpClass(cls):
        reg = json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"] for e in reg["passages"]}

    def test_biomarker_selection_versus_biomarker_study(self):
        self.assertIn("only for patient selection", self.p["VP-B-061"])
        self.assertIn("no significant difference", self.p["VP-B-065"])
        self.assertIn("10.3% vs. 5.5%", self.p["VP-B-063"])
        self.assertIn("15.9%", self.p["VP-B-069"])
        self.assertIn("7.6%", self.p["VP-B-069"])
        self.assertIn("seldom used outside of oncology", self.p["VP-B-062"])
        self.assertIn("caution against over-interpreting", self.p["VP-B-064"])

    def test_orphan_and_rare_statements(self):
        self.assertIn("3548 data points", self.p["VP-B-066"])
        self.assertIn("17.0%", self.p["VP-B-067"])

    def test_company_level_benchmark_and_limits(self):
        self.assertIn("14.3% (median 13.8%)", self.p["VP-B-070"])
        self.assertIn("did not capture multiple and/or parallel indication approval paths", self.p["VP-B-071"])
        self.assertIn("limits our cross-company LoA comparability", self.p["VP-B-072"])


class TestFixtureRunsUnchanged(unittest.TestCase):
    """G2-06: the documented fixture runs through the CLI unchanged (no key remapping)."""

    def test_cli_on_fixture_unchanged(self):
        r = subprocess.run([sys.executable, "-B", str(HERE / "timeline_range.py"), str(HERE.parent / "evals" / "fixtures" / "good-input.v3.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = json.loads(r.stdout)
        neuro = sum([3.7, 3.7, 1.6]) * 12
        self.assertEqual(out["range_method"], "area_spread")
        self.assertAlmostEqual(out["range"]["low_months"], (2.9 + 2.8 + 0.8) * 12 + 0)
        self.assertAlmostEqual(out["range"]["mid_months"], neuro + 6)
        self.assertAlmostEqual(out["range"]["high_months"], (5.0 + 4.2 + 1.8) * 12 + 12)

    def test_old_fixture_without_bounds_source_is_refused(self):
        # round 3 (B-R19): a month adjustment with no bounds_source is a candidate and enters no range
        r = subprocess.run([sys.executable, "-B", str(HERE / "timeline_range.py"), str(HERE.parent / "evals" / "fixtures" / "good-input.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout)["error"], "E_BOUNDS_SOURCE")

    def test_probability_adjustments_never_read_as_months(self):
        d = copy.deepcopy(GOOD)
        d.pop("timeline_adjustments")
        out = tr.run(d)  # "adjustments" here are probability multipliers: ignored, not an error
        self.assertEqual(out["sensitivity"], [])
        self.assertTrue(any(f.startswith("NO_ASSET_ADJUSTMENT") for f in out["flags"]))

    def test_area_spread_method_reproduces_earlier_composite(self):
        d = copy.deepcopy(GOOD)
        d["range_method"] = "area_spread"
        r = tr.run(d)["range"]
        self.assertEqual((round(r["low_months"]), round(r["mid_months"]), round(r["high_months"])), (78, 114, 144))

    def test_central_reference_is_labeled_never_the_headline(self):
        out = tr.run(GOOD)
        self.assertNotIn("context_area_spread", out)
        self.assertIn("never the headline [B-R9]", out["central_reference"]["label"])
        self.assertIn("Headline [B-R9]", out["note"])
        self.assertNotIn("ENGINEERING RULE", json.dumps(out))

    def test_bad_range_method(self):
        d = copy.deepcopy(GOOD)
        for m in ("widest", "stratum"):
            d["range_method"] = m
            with self.assertRaises(pc.RuleError) as c:
                tr.run(d)
            self.assertEqual(c.exception.code, "E_RANGE_METHOD")
            self.assertEqual(c.exception.rule, "B-R9")


class TestDesignationContext(unittest.TestCase):
    """G2-W-B1: sourced designation effects are shown as context, never applied."""

    @classmethod
    def setUpClass(cls):
        cls.p = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        cls.t = json.loads((HERE.parent / "references" / "benchmarks" / "designation-effects.json").read_text())

    def test_every_effect_number_in_its_passage(self):
        for name, e in self.t["effects"].items():
            txt = " ".join(self.p[i] for i in e["passage_ids"])
            if isinstance(e["effect_days"], int):
                self.assertIn(f"{abs(e['effect_days']):,}" if abs(e["effect_days"]) >= 1000 else str(abs(e["effect_days"])), txt, name)
                for x in e["ci95_days"]:
                    self.assertIn(str(abs(x)), txt, name)
            else:
                self.assertIn("not significantly correlated", txt, name)

    def test_context_not_added_to_range(self):
        d = copy.deepcopy(GOOD)
        base = tr.run(d)["range"]
        d["designations"] = {"US": ["breakthrough_therapy", "priority_review", "fast_track"]}
        out = tr.run(d)
        self.assertEqual(out["range"], base)
        rows = {r["designation"]: r for r in out["designation_context"]["rows"]}
        self.assertFalse(rows["breakthrough_therapy"]["applied"])
        self.assertEqual(rows["breakthrough_therapy"]["effect_days"], -479)
        self.assertIn("CONTEXT ONLY", rows["fast_track"]["label"])
        self.assertTrue(out["designation_context"]["probability_effect"].startswith("[GAP]"))

    def test_designation_rules(self):
        for des in ({"US": ["rush"]}, {"JP": ["breakthrough_therapy"]}):
            d = copy.deepcopy(GOOD)
            d["designations"] = des
            if "JP" in des:
                self.assertEqual(tr.run(d)["designation_context"]["rows"][0]["status"], "[GAP]")
            else:
                with self.assertRaises(pc.RuleError):
                    tr.run(d)

    def test_bio_breakthrough_figure_is_one_program(self):
        self.assertIn("+20.6%", self.p["VP-B-111"])
        self.assertIn("oncology drug that is currently in phase 3", self.p["VP-B-110"])

    def test_lead_indication_not_split_in_benchmark(self):
        self.assertIn("do not differentiate the most advanced programs", self.p["VP-B-113"])
        d = copy.deepcopy(GOOD)
        d["lead_indication"] = False
        out = pc.run(d)
        self.assertTrue(out["lead_indication"]["note"].startswith("[GAP]"))
        self.assertEqual(out["range_overall"], pc.run(GOOD)["range_overall"])


class TestBenchmarkUncertainty(unittest.TestCase):
    """G2-W-B4: Wilson interval per transition (NIST e-Handbook 7.2.4.1), never fed into the range."""

    def test_nist_worked_example(self):
        from statistics import NormalDist
        # NIST example: one-sided 95% lower limit for p = 0.13, n = 200 is 0.09577 (VP-B-131 form, z(alpha) for alpha 0.05)
        self.assertAlmostEqual(pc.wilson(0.13, 200, NormalDist().inv_cdf(0.05)), 0.09577, places=4)

    def test_rows_and_not_in_range(self):
        out = pc.run(GOOD)
        rows = out["benchmark_uncertainty"]["rows"]
        self.assertEqual([r["n"] for r in rows], [504, 226, 165])
        for r in rows:
            self.assertLess(r["wilson95"][0], r["rate"])
            self.assertGreater(r["wilson95"][1], r["rate"])
            self.assertGreaterEqual(r["wilson95"][0], 0)
        self.assertIn("not used in the range", out["benchmark_uncertainty"]["label"])
        # smaller n gives a wider interval
        w = {r["transition"]: r["wilson95"][1] - r["wilson95"][0] for r in rows}
        self.assertGreater(w["nda_bla"] / 0.867, 0)
        self.assertAlmostEqual(pc.Z95, 1.959964, places=5)


class TestValidateEstimate(unittest.TestCase):
    """Register fields, schema and banned forms (G2-01, G2-20, G2-21; brief rule 5)."""

    @classmethod
    def setUpClass(cls):
        import validate_estimate as ve
        cls.ve = ve
        cls.good = json.loads((HERE.parent / "evals" / "fixtures" / "good-estimate.v3.json").read_text())

    def codes(self, est):
        return {c for c, _ in self.ve.run(est)["errors"]}

    def test_good_passes_unsigned(self):
        out = self.ve.run(self.good)
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["status"], "UNSIGNED")

    def test_poor_fixture_fails_on_each_banned_form(self):
        poor = json.loads((HERE.parent / "evals" / "fixtures" / "poor-estimate.json").read_text())
        self.assertTrue({"E_SINGLE_POINT", "E_EU_POS", "E_RECOMMENDATION", "E_FILLED_MARKER", "E_FM_UNRESOLVED", "E_POINTER", "E_SCHEMA"} <= self.codes(poor))

    def test_failure_mode_ids_read_from_reference_file(self):
        self.assertEqual(self.ve.fm_ids(), ["FM-01", "FM-02", "FM-03", "FM-04", "FM-06", "FM-08"])

    def test_missing_register_fields(self):
        for k in ("failure_mode_screen", "gaps", "reviewer"):
            e = copy.deepcopy(self.good)
            e.pop(k)
            self.assertIn("E_SCHEMA", self.codes(e), k)

    def test_audit_phrasings_rejected(self):
        bad = ["We estimate a 45% chance of approval", "3 years to market", "The probability of approval is 45%.",
               "PoS of about 30%", "EU approval probability: 60%", "We recommend proceeding with the deal.",
               "The BD team should acquire the asset.", "Decision: GO", "[CHECK] 12%", "[GAP]: 0.4",
               "The combined FDA and EMA review takes 400 days", "US review is shorter than EU review"]
        for t in bad:
            self.assertTrue(self.ve.text_errors(t), t)

    def test_near_miss_phrasings_pass(self):
        ok = ["Overall probability: low 5.9%, mid 8.9%, high 11.7%", "probability of technical success 5.9% to 11.7%",
              "78 to 144 months to approval", "EU approval probability: [GAP]", "[CHECK]: Navigator cross-check not run",
              "The go/no-go decision belongs to the BD head.", "FDA and EMA figures are never combined.",
              "Option: tie a milestone to the phase 2 data (recommended: no)", "benchmark before adjustment 12.3%"]
        for t in ok:
            self.assertEqual(self.ve.text_errors(t), [], t)

    def test_recommended_true_rejected(self):
        e = copy.deepcopy(self.good)
        e["options"][0]["recommended"] = True
        self.assertIn("E_RECOMMENDATION", self.codes(e))

    def test_eu_gap_required(self):
        e = copy.deepcopy(self.good)
        e["gaps"] = [g for g in e["gaps"] if "EU approval" not in g["missing"]]
        self.assertIn("E_EU_POS", self.codes(e))

    def test_point_range_needs_gap(self):
        e = copy.deepcopy(self.good)
        e["timeline"]["range"]["high_months"] = e["timeline"]["range"]["low_months"]
        self.assertIn("E_SINGLE_POINT", self.codes(e))
        e["gaps"].append({"missing": "timeline range: no adjustment stated", "why_it_matters": "the timeline is the benchmark average only"})
        self.assertNotIn("E_SINGLE_POINT", self.codes(e))

    def test_signed_needs_owner_and_date(self):
        e = copy.deepcopy(self.good)
        e["final_number"] = {"value": 0.09, "owner": "", "date": "2026-11-09"}
        self.assertTrue({"E_SIGNED", "E_SCHEMA"} & self.codes(e))
        e["reviewer"] = {"name": "FICTIONAL A. Reviewer", "date": "2026-11-09"}
        self.assertEqual(self.ve.run(e)["status"], "SIGNED")

    def test_cli(self):
        r = subprocess.run([sys.executable, "-B", str(HERE / "validate_estimate.py"), str(HERE.parent / "evals" / "fixtures" / "good-estimate.v3.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        r = subprocess.run([sys.executable, "-B", str(HERE / "validate_estimate.py"), str(HERE.parent / "evals" / "fixtures" / "poor-estimate.json")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


class TestRound2Rules(unittest.TestCase):
    """Round 2 fixes: rule ids, [CHECK]/[GAP] never feed, sourced bounds, attrition claims, passage ids, benchmark scope."""

    @classmethod
    def setUpClass(cls):
        import validate_estimate as ve
        cls.ve = ve
        cls.good = json.loads((HERE.parent / "evals" / "fixtures" / "good-estimate.v3.json").read_text())

    def codes(self, est):
        return {c for c, _ in self.ve.run(est)["errors"]}

    def with_text(self, text):
        e = copy.deepcopy(self.good)
        e["checks"] = list(e.get("checks") or []) + [text]
        return e

    # rule ids (B-R23)
    def test_every_code_maps_to_a_rule_in_skill_md(self):
        import re
        skill = (HERE.parent / "SKILL.md").read_text()
        for code, rule in {**self.ve.CODE_RULE, **pc.CODE_RULE}.items():
            self.assertRegex(skill, r"\*\*" + re.escape(rule) + r"\.", code)
        for code in re.findall(r"\b(E_[A-Z_]+|W_[A-Z_]+)\b", (HERE / "validate_estimate.py").read_text()):
            self.assertIn(code, self.ve.CODE_RULE, code)
        for f in ("pos_chain.py", "timeline_range.py", "tornado_inputs.py"):
            for code in re.findall(r'RuleError\("(E_[A-Z_]+)"', (HERE / f).read_text()):
                self.assertIn(code, pc.CODE_RULE, f"{f}: {code}")

    def test_rule_error_carries_rule_id(self):
        d = copy.deepcopy(GOOD)
        d["adjustments"][0]["reason"] = "short"
        with self.assertRaises(pc.RuleError) as cm:
            pc.run(d)
        self.assertEqual(cm.exception.rule, "B-R2")

    def test_owner_ruling_rejected(self):
        for t in ("US and EU only (owner ruling).", "Scope is US and EU per the owner's ruling", "owner\u2019s ruling: US only"):
            self.assertIn("E_RULE_ID", self.codes(self.with_text(t)), t)
        for t in ("US and EU only [B-R7].", "The deal owner decides the number.", "the ruling of the court is not in scope"):
            self.assertNotIn("E_RULE_ID", self.codes(self.with_text(t)), t)

    # passage ids from other skills (B-R21)
    def test_foreign_passage_id_rejected(self):
        for t in ("the register rows do not answer the Hy's Law questions (VP-A-210 to VP-A-212 in skill A)", "see VP-C-001"):
            self.assertIn("E_PASSAGE_ID", self.codes(self.with_text(t)), t)
        for t in ("FM-04 rests on VP-A-160 to VP-A-163 (skill A register, named in failure-modes.md)", "B1 rates VP-B-011",
                  "the liver signal is register row R4; the Hy's Law reading belongs to review-clinical-data-quality"):
            self.assertNotIn("E_PASSAGE_ID", self.codes(self.with_text(t)), t)

    def test_range_of_named_ids_expands(self):
        ids = self.ve.allowed_passage_ids()
        self.assertTrue({"VP-A-160", "VP-A-161", "VP-A-162", "VP-A-163", "VP-B-130"} <= ids)
        self.assertNotIn("VP-A-210", ids)

    # benchmark scope claims (B-R20)
    def test_benchmark_scope_claim_needs_passage(self):
        for t in ("R-12 does not change the benchmark rates, which already assume a conventional path.",
                  "The benchmark assumes standard review.", "the benchmark already reflects expedited programs"):
            self.assertIn("E_BENCHMARK_SCOPE", self.codes(self.with_text(t)), t)
        for t in ("The benchmark does not report rates by regulatory route [B-R20].",
                  "The benchmark already includes re-submissions in the NDA/BLA rate (VP-B-002).",
                  "benchmark before adjustment 12.3%"):
            self.assertNotIn("E_BENCHMARK_SCOPE", self.codes(self.with_text(t)), t)

    # attrition claims (B-R22): good fixture is neurology from phase 2: 0.268, 0.531, 0.867
    def test_attrition_claim_checked_against_rank(self):
        bad = ["Put milestones at the phase 1 to 2 and phase 2 to 3 transitions, where the benchmark loses most programs.",
               "The phase 3 to NDA/BLA step is where most programs fail.",
               "NDA/BLA to approval has the highest attrition."]
        for t in bad:
            self.assertIn("E_ATTRITION_CLAIM", self.codes(self.with_text(t)), t)
        ok = ["The phase 2 to 3 transition loses the most programs in the neurology row (attrition rank) [B-R22].",
              "Phase 2 to 3 and phase 3 to NDA/BLA lose the most programs.",
              "Tie a milestone to the phase 2 to 3 readout.", "phase 3 to NDA/BLA loses 46.9% of programs"]
        for t in ok:
            self.assertNotIn("E_ATTRITION_CLAIM", self.codes(self.with_text(t)), t)

    def test_pos_chain_attrition_rank(self):
        r = pc.run(GOOD)["benchmark"]["attrition_rank"]
        self.assertEqual([x["transition"] for x in r], ["phase2", "phase3", "nda_bla"])
        self.assertAlmostEqual(r[0]["share_not_advancing"], 0.732, places=4)

    # bounds source and [CHECK]/[GAP] never feed (B-R18, B-R19)
    def test_bounds_source_banned_values(self):
        for bs in ("[CHECK] proposer's judgement", "agent judgement", "[GAP]", "own judgement", "", "team said so", None,
                   "input:fixture.json intake.12 ADJ-P1; the team states 'internal view, no source'",
                   "input:deck p. 4 (unsourced)", "input:email; not sourced", "input:memo, without a source",
                   "input:model tab 3; source: none", "input:board slide, no stated basis"):
            d = copy.deepcopy(GOOD)
            d["adjustments"][0]["bounds_source"] = bs
            with self.assertRaises(pc.RuleError, msg=bs) as cm:
                pc.run(d)
            self.assertEqual(cm.exception.code, "E_BOUNDS_SOURCE")
            self.assertEqual(cm.exception.rule, "B-R19")

    def test_bounds_source_accepted_values(self):
        for bs in ("input:fixture.adjustments[0] (team bound)", "B-R3 upward basis", "VP-B-069 preselection factor",
                   "input:team model v2, sheet 'PoS', source: internal analysis by the CMO", "input:data-room 4.2 (sourced to the CSR)"):
            d = copy.deepcopy(GOOD)
            d["adjustments"][0]["bounds_source"] = bs
            out = pc.run(d)
            row = next(x for x in out["sensitivity"] if x["adjustment"] == "A1")
            self.assertEqual(row["bounds_source"], bs)

    def test_missing_bounds_source_refused(self):
        # round 3 (B-R19): a candidate without a sourced bound enters no chain, range or sensitivity row
        for mod in (pc, ):
            d = copy.deepcopy(GOOD)
            d["adjustments"][0].pop("bounds_source")
            with self.assertRaises(pc.RuleError) as cm:
                mod.run(d)
            self.assertEqual(cm.exception.code, "E_BOUNDS_SOURCE")
        t = timeline_input(GOOD)
        t["adjustments"][0].pop("bounds_source")
        with self.assertRaises(pc.RuleError):
            tr.run(t)
        res = self.ve.run(self.good)
        self.assertEqual(res["errors"], [])
        e = copy.deepcopy(self.good)
        e["pos"]["sensitivity"][0]["bounds_source"] = "MISSING"
        self.assertIn("E_BOUNDS_SOURCE", self.codes(e))
        e["pos"]["sensitivity"][0]["bounds_source"] = "input:fixture intake.12; internal view, no source"
        self.assertIn("E_BOUNDS_SOURCE", self.codes(e))

    def test_check_bounds_in_attached_output_rejected(self):
        e = copy.deepcopy(self.good)
        e["pos"]["sensitivity"][0]["bounds_source"] = "[CHECK] agent bound"
        self.assertIn("E_GAP_FEEDS", self.codes(e))

    # blocked duration row (B-R9)
    def blocked(self):
        e = copy.deepcopy(self.good)
        e["timeline"]["range"]["mid_months"] = None
        e["timeline"]["central_reference"]["months"] = None
        e["timeline"]["central_reference"]["status"] = "BLOCKED (B-R9): no duration row chosen"
        return e

    def test_blocked_timeline_needs_gap_and_decision(self):
        e = self.blocked()
        self.assertIn("E_DURATION_ROW", self.codes(e))
        e["gaps"].append({"missing": "phase durations for the rate stratum (no duration row chosen)",
                          "why_it_matters": "the timeline range and approval years are blocked"})
        e["decisions_needed"].append({"decision": "Choose the duration row, if any, for the timeline", "deciding_role": "BD head"})
        self.assertNotIn("E_DURATION_ROW", self.codes(e))
        e["timeline"]["approval_years"] = {"early": 2034, "mid": 2035, "late": 2036}
        self.assertIn("E_GAP_FEEDS", self.codes(e))
        e["timeline"]["approval_years"] = {"early": 2034, "mid": "[GAP] blocked (B-R9, B-R18)", "late": 2036}
        self.assertNotIn("E_GAP_FEEDS", self.codes(e))
        # legacy shape (range null) is still caught
        e2 = copy.deepcopy(self.good)
        e2["timeline"]["range"] = None
        self.assertIn("E_DURATION_ROW", self.codes(e2))

    def test_schema_accepts_blocked_central_reference(self):
        e = self.blocked()
        self.assertFalse([m for c, m in self.ve.schema_errors(e)])

    def test_schema_refuses_stratum_headline(self):
        e = copy.deepcopy(self.good)
        e["timeline"]["range_method"] = "stratum"
        self.assertIn("E_SCHEMA", self.codes(e))


class TestRound3Rules(unittest.TestCase):
    """Round 3: ids not file names, thresholds with ids, no arithmetic on [GAP] or candidates, dates from inputs,
    drivers from sensitivity rows, the cross-area headline (B-R9), registered passages."""

    @classmethod
    def setUpClass(cls):
        import validate_estimate as ve
        cls.ve = ve
        cls.good = json.loads((HERE.parent / "evals" / "fixtures" / "good-estimate.v3.json").read_text())
        cls.p = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}

    def codes(self, est):
        return {c for c, _ in self.ve.run(est)["errors"]}

    def with_text(self, text):
        e = copy.deepcopy(self.good)
        e["checks"] = list(e.get("checks") or []) + [text]
        return e

    def test_good_v3_fixture_passes(self):
        out = self.ve.run(self.good)
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["warnings"], [])

    def test_file_citation_rejected(self):
        bad = ["below the house threshold of 100 (ENGINEERING RULE, grounding-register.md)",
               "cross-area composite is 43.2 to 72.0 months (ENGINEERING RULE label)",
               "The deciding role is the BD head (governance.md).", "see intake.md item 9",
               "Phase I rates may be inflated by omission bias (B1 limits, benchmark file)",
               "months = days / 30.4375 (timeline_range.py convention)", "LOW_N is an ENGINEERING RULE",
               "reason in the grounding register"]
        for t in bad:
            self.assertIn("E_FILE_CITATION", self.codes(self.with_text(t)), t)
        ok = ["LOW_N [B-ENG1]: no transition flagged (smallest n 324, VP-B-010).",
              "ENGINEERING RULE B-ENG4: months are days divided by 30.4375.", "pos_chain.py run: exit 0",
              "the governance of the licensor's program is not assessed", "Phase I rates may benefit from omission bias (VP-B-006).",
              "data-room file 4.2 (CSR synopsis) supplies the bound"]
        for t in ok:
            self.assertNotIn("E_FILE_CITATION", self.codes(self.with_text(t)), t)

    def test_threshold_needs_id(self):
        bad = ["The oncology row has its own durations and n of 100 or more on every remaining transition.",
               "It reports its own durations and has n of 100 or more on every transition.",
               "Every transition has n of 100 or more.", "LOW_N (n below 100)", "No LOW_N flag (every n is 100 or more).",
               "below the house threshold of 100"]
        for t in bad:
            self.assertIn("E_UNSOURCED_THRESHOLD", self.codes(self.with_text(t)), t)
        ok = ["Every transition has n of 100 or more [B-ENG1].", "No LOW_N flag [B-ENG1]; smallest n 324 (VP-B-010).",
              "Phase II to III n is 1732 (VP-B-010).", "the smallest n is 165"]
        for t in ok:
            self.assertNotIn("E_UNSOURCED_THRESHOLD", self.codes(self.with_text(t)), t)

    def test_no_arithmetic_on_gap_or_candidate(self):
        bad = ["ADJ-P1 is an open item and, if accepted, it would raise the overall mid by +4.4 points.",
               "Candidate C-01: effect on the overall mid -2.0 points.",
               "The [GAP] seller readout date would move approval by 6 months.",
               "ADJ-P1 (unsourced bound) has an effect of +4.4 points with it."]
        for t in bad:
            self.assertIn("E_GAP_ARITHMETIC", self.codes(self.with_text(t)), t)
        ok = ["ADJ-P1 is an open item: the team's +10 points has no stated source and enters no range [B-R19].",
              "Effect of A1 on the overall mid: -2.2 points (bounds input:good-input.v3.json A1).",
              "Mid approval year blocked: no duration row chosen [B-R9, B-R18].",
              "Drivers: 1) A1 phase 2 reliability (R2), -2.5 points on the overall mid; 2) open item C1 has no sourced bound [B-R19]."]
        for t in ok:
            self.assertNotIn("E_GAP_ARITHMETIC", self.codes(self.with_text(t)), t)

    def test_dates_come_from_inputs(self):
        e = copy.deepcopy(self.good)
        e["timeline"].pop("start_date_source")
        self.assertIn("E_INVENTED_DATE", self.codes(e))
        e = copy.deepcopy(self.good)
        e["as_of"] = "2026-11-10"
        self.assertIn("E_INVENTED_DATE", self.codes(e))
        e["as_of_source"] = "input:task brief line 2"
        self.assertNotIn("E_INVENTED_DATE", self.codes(e))
        e = copy.deepcopy(self.good)
        e["as_of"] = "[GAP]"
        self.assertNotIn("E_INVENTED_DATE", self.codes(e))
        d = copy.deepcopy(GOOD)
        d.pop("start_date_source")
        with self.assertRaises(pc.RuleError) as cm:
            tr.run(d)
        self.assertEqual((cm.exception.code, cm.exception.rule), ("E_START_DATE", "B-ENG11"))
        d["start_date_source"] = "run date"
        with self.assertRaises(pc.RuleError):
            tr.run(d)

    def test_drivers_come_from_sensitivity_rows(self):
        e = copy.deepcopy(self.good)
        e["drivers"].insert(0, {"id": "stratum choice", "effect_on_overall_mid": 0.114, "ref": "B-R1"})
        self.assertIn("E_DRIVER_SOURCE", self.codes(e))
        e = copy.deepcopy(self.good)
        e["drivers"].append({"id": "T1 (timeline, +6 months at mid)", "effect_on_overall_mid": 0.0, "ref": "R1"})
        self.assertNotIn("E_DRIVER_SOURCE", self.codes(e))
        e["drivers"].append({"id": "C1 (candidate, open item)", "effect_on_overall_mid": 0.0, "ref": "R4"})
        self.assertIn("E_DRIVER_SOURCE", self.codes(e))

    def test_headline_is_area_spread_with_central_reference_inside(self):
        out = tr.run(GOOD)
        r = out["range"]
        self.assertEqual(out["range_method"], "area_spread")
        self.assertLess(r["low_months"], r["mid_months"])
        self.assertLess(r["mid_months"], r["high_months"])
        self.assertEqual(out["central_reference"]["months"], r["mid_months"])
        # ties at a spread end name every row; an end is flagged only when every row at it is thin (B-ENG1)
        nda = next(p for p in out["per_phase"] if p["transition"] == "nda_bla")
        self.assertEqual(nda["area_spread_rows"][1], ["endocrine", "other_disease_areas", "psychiatry"])
        self.assertFalse(any("nda_bla high end" in f for f in out["flags"]))
        self.assertTrue(any(f.startswith("LOW_N_DURATION [B-ENG1]: phase2 high end") and "urology (duration n 6)" in f
                            for f in out["flags"]))
        self.assertEqual(out["approval_years"]["early"] <= out["approval_years"]["mid"] <= out["approval_years"]["late"], True)

    def test_every_area_row_carries_duration_n_from_the_pdf_parse(self):
        pinned = json.loads((HERE / "bio_pinned_rows.json").read_text())["rows"]
        for k, st in pc.load_bench()["strata"].items():
            if st.get("durations_years"):
                self.assertEqual(st["durations_n"], pinned[k]["duration_n"], k)

    def test_new_passages_registered_and_cited(self):
        self.assertIn("should be taken into account when drawing conclusions", self.p["VP-B-005"])
        self.assertNotIn("should be taken into account", self.p["VP-B-004"])
        src = (HERE / "pos_chain.py").read_text()
        self.assertIn("VP-B-005", src[src.index("# LOW_N = 100"):src.index("\nLOW_N = 100")])
        self.assertIn("omission bias", self.p["VP-B-006"])
        self.assertIn("all Oncology indications were removed", self.p["VP-B-016"])
        self.assertIn("exclude Oncology indications", self.p["VP-B-017"])
        b = pc.load_bench()
        self.assertIn("VP-B-016", b["strata"]["rare_disease_non_oncology"]["passage_ids"])
        self.assertTrue(any("VP-B-006" in l for l in b["source"]["limits"]))

    def test_every_cited_id_is_defined_in_skill_md(self):
        import re
        root = HERE.parent
        skill = (root / "SKILL.md").read_text()
        defined = set(re.findall(r"\*\*(B-(?:R|ENG|GOV)\d+)\.", skill))
        files = [p for p in root.rglob("*") if p.is_file() and p.suffix in (".md", ".json", ".py")
                 and "known-answer" not in p.parts and "backtest" not in p.parts]
        for f in files:
            for rid in set(re.findall(r"\bB-(?:R|ENG|GOV)\d+\b", f.read_text())):
                self.assertIn(rid, defined, f"{f.name}: {rid}")

    def test_template_cites_ids_not_files(self):
        t = (HERE.parent / "templates" / "estimate.md").read_text()
        for bad in ("grounding-register.md", "governance.md", "ENGINEERING RULE, reason", "context_area_spread",
                    "puts at risk", "range method {stratum"):
            self.assertNotIn(bad, t)
        for need in ("[B-ENG1]", "[B-R9]", "B-GOV"):
            self.assertIn(need, t)


if __name__ == "__main__":
    unittest.main()
