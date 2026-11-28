#!/usr/bin/env python3
"""Tests for adapt_te_registers.py — mapping rows and guards (fictional fixtures only)."""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

import adapt_te_registers as ad

FIX = Path(__file__).resolve().parent / "fixtures" / "te-adapter"


def load(name: str) -> dict:
    return json.loads((FIX / name).read_text())


def base_manifest(**overrides) -> dict:
    m = {
        "revenue_register": str(FIX / "revenue_signed.json"),
        "timeline_estimate": str(FIX / "timeline_signed.json"),
        "exclusivity_register": str(FIX / "exclusivity_signed.json"),
        "financial_register": str(FIX / "financial_signed.json"),
        "viability_register": str(FIX / "viability_signed.json"),
        "valuation_date": "2026-06-01",
        "stage_costs": [
            {"transition": "phase2", "low": 10e6, "mid": 12e6, "high": 15e6, "source_ref": "FICTIONAL budget"},
            {"transition": "phase3", "low": 40e6, "mid": 50e6, "high": 60e6, "source_ref": "FICTIONAL budget"},
            {"transition": "nda_bla", "low": 5e6, "mid": 6e6, "high": 8e6, "source_ref": "FICTIONAL budget"},
        ],
    }
    m.update(overrides)
    return m


class AdaptTeRegistersTests(unittest.TestCase):
    def test_01_happy_per_currency_no_fx_combine(self):
        out = ad.run(base_manifest(), FIX)
        self.assertTrue(out["ok"])
        self.assertIn("USD", out["per_currency"])
        self.assertIn("EUR", out["per_currency"])
        self.assertIsNone(out["combined_currency_series"])
        self.assertIsNone(out["recommended_valuation"])
        self.assertEqual(out["adopted_valuation"], "HUMAN ONLY")

    def test_02_net_not_gross(self):
        out = ad.run(base_manifest(), FIX)
        series = out["per_currency"]["USD"]["dcf_input"]["scenarios"][0]["net_revenue"]
        self.assertEqual(series[0]["value"], 50000000.0)

    def test_03_peak_net_range_carried(self):
        out = ad.run(base_manifest(), FIX)
        peak = out["per_currency"]["USD"]["dcf_input"]["peak_net_revenue"]
        self.assertEqual(peak["low"], 80000000)
        self.assertEqual(peak["high"], 160000000)
        self.assertIn("mid_carried_not_used_as_point", peak)

    def test_04_revenue_pos_display_not_in_cashflows(self):
        out = ad.run(base_manifest(), FIX)
        for scen in out["per_currency"]["USD"]["dcf_input"]["scenarios"]:
            self.assertNotIn("probability_of_success", scen)

    def test_05_applied_pos_refused(self):
        rev = load("revenue_signed.json")
        rev["probability_of_success"]["applied"] = True
        path = FIX / "_tmp_applied.json"
        path.write_text(json.dumps(rev))
        with self.assertRaises(ad.Hard) as ctx:
            ad.run(base_manifest(revenue_register=str(path)), FIX)
        self.assertEqual(ctx.exception.code, ad.E_APPLIED_POS)
        path.unlink()

    def test_06_unsigned_revenue_refused(self):
        rev = load("revenue_signed.json")
        rev["reviewer"] = None
        rev["status"] = "UNSIGNED"
        path = FIX / "_tmp_unsigned_rev.json"
        path.write_text(json.dumps(rev))
        with self.assertRaises(ad.Hard) as ctx:
            ad.run(base_manifest(revenue_register=str(path)), FIX)
        self.assertEqual(ctx.exception.code, ad.E_UNSIGNED)
        path.unlink()

    def test_07_preview_unsigned_not_adopted(self):
        rev = load("revenue_signed.json")
        rev["reviewer"] = None
        path = FIX / "_tmp_preview_rev.json"
        path.write_text(json.dumps(rev))
        out = ad.run(base_manifest(revenue_register=str(path), preview=True), FIX)
        self.assertFalse(out["adopted"]["revenue"])
        path.unlink()

    def test_08_gap_country_passed_through(self):
        rev = load("revenue_signed.json")
        rev["countries"][0]["state"] = "GAP"
        path = FIX / "_tmp_gap_country.json"
        path.write_text(json.dumps(rev))
        out = ad.run(base_manifest(revenue_register=str(path)), FIX)
        self.assertTrue(any("GAP" in g["missing"] or "country" in g["missing"] for g in out["gaps"]))
        self.assertNotIn("USD", out["per_currency"])  # only EUR remains
        path.unlink()

    def test_09_null_net_is_gap_not_gross(self):
        rev = load("revenue_signed.json")
        rev["countries"][0]["years"]["low"][0]["net"] = None
        path = FIX / "_tmp_null_net.json"
        path.write_text(json.dumps(rev))
        out = ad.run(base_manifest(revenue_register=str(path)), FIX)
        self.assertTrue(any("net" in g["missing"] for g in out["gaps"]))
        path.unlink()

    def test_10_rr23_gap_reference_date_flagged(self):
        rev = load("revenue_signed.json")
        rev["reference_date"] = "[GAP]"
        path = FIX / "_tmp_rr23.json"
        path.write_text(json.dumps(rev))
        out = ad.run(base_manifest(revenue_register=str(path), valuation_date="2026-06-01"), FIX)
        self.assertTrue(any(f["code"] == ad.F_RR23 for f in out["flags"]))
        path.unlink()

    def test_11_cumulative_pos_range(self):
        out = ad.run(base_manifest(), FIX)
        cp = out["timeline"]["cumulative_pos"]
        self.assertEqual(cp["low"], 0.059)
        self.assertEqual(cp["high"], 0.117)
        self.assertNotEqual(cp["low"], cp["high"])

    def test_12_br7_eu_gap_flagged(self):
        out = ad.run(base_manifest(), FIX)
        self.assertTrue(any(f["code"] == ad.F_BR7 for f in out["flags"]))

    def test_13_br9_blocked_timeline(self):
        tl = load("timeline_signed.json")
        tl["timeline"]["range"] = None
        tl["timeline"]["range_status"] = "BLOCKED"
        path = FIX / "_tmp_br9.json"
        path.write_text(json.dumps(tl))
        out = ad.run(base_manifest(timeline_estimate=str(path)), FIX)
        self.assertTrue(any(f["code"] == ad.F_BR9 for f in out["flags"]))
        path.unlink()

    def test_14_stage_prob_ranges_not_points(self):
        out = ad.run(base_manifest(), FIX)
        probs = [s["prob_success"] for s in out["timeline"]["stages"] if s.get("prob_success")]
        self.assertTrue(probs)
        for p in probs:
            self.assertNotEqual(p["low"], p["high"])

    def test_15_stage_duration_ranges(self):
        out = ad.run(base_manifest(), FIX)
        durs = [s["duration_years"] for s in out["timeline"]["stages"] if s.get("duration_years")]
        self.assertTrue(durs)
        for d in durs:
            self.assertNotEqual(d["low"], d["high"])

    def test_16_stage_cost_gap_when_absent(self):
        out = ad.run(base_manifest(stage_costs=[]), FIX)
        self.assertTrue(any(g.get("code") == ad.G_GAP and "cost" in g["missing"] for g in out["gaps"]))
        for st in out["timeline"]["stages"]:
            self.assertEqual(st["cost"]["state"], "GAP")
            self.assertEqual(st["cost"]["code"], ad.G_STAGE_COST)

    def test_17_stage_cost_point_refused(self):
        with self.assertRaises(ad.Hard) as ctx:
            ad.run(base_manifest(stage_costs=[{"transition": "phase2", "low": 1, "high": 1, "source_ref": "x"}]), FIX)
        self.assertEqual(ctx.exception.code, ad.E_USAGE)

    def test_18_exclusivity_every_view(self):
        out = ad.run(base_manifest(), FIX)
        views = {(s["market"], s["view"]) for s in out["exclusivity_scenarios"]}
        self.assertIn(("US", "all_patents"), views)
        self.assertIn(("US", "composition_only"), views)
        self.assertIn(("EU", "all_patents"), views)

    def test_19_fv_date_to_year(self):
        out = ad.run(base_manifest(), FIX)
        us_all = next(s for s in out["exclusivity_scenarios"] if s["view"] == "all_patents" and s["market"] == "US")
        self.assertEqual(us_all["exclusivity_end_year"], 2036)
        self.assertIn(ad.FV_DATE_TO_YEAR, us_all["rule_ids"])
        self.assertTrue(any(r["id"] == ad.FV_DATE_TO_YEAR for r in out["engineering_rules"]))

    def test_20_exclusivity_null_date_gap(self):
        out = ad.run(base_manifest(), FIX)
        eu = next(s for s in out["exclusivity_scenarios"] if s["market"] == "EU")
        self.assertEqual(eu["state"], "GAP")
        self.assertIsNone(eu["exclusivity_end_year"])

    def test_21_financial_context_only(self):
        out = ad.run(base_manifest(), FIX)
        self.assertEqual(out["context"]["financial"]["role"], "context_only")
        self.assertTrue(out["context"]["financial"]["adopted"])

    def test_22_financial_missing_gap(self):
        out = ad.run(base_manifest(financial_register=None), FIX)
        self.assertTrue(any(g["skill_to_run"] == ad.SKILL_FINANCIAL for g in out["gaps"]))

    def test_23_viability_analog_range(self):
        out = ad.run(base_manifest(), FIX)
        analog = out["context"]["commercial"]["analog_peak_sales"]
        self.assertEqual(analog["low"], 200)
        self.assertEqual(analog["high"], 900)
        self.assertEqual(analog["n"], 5)

    def test_24_viability_options_name_scenarios(self):
        out = ad.run(base_manifest(), FIX)
        opts = out["context"]["commercial"]["scenario_options"]
        self.assertEqual(len(opts), 3)
        self.assertTrue(all(o["recommended"] is False for o in opts))

    def test_25_viability_recommended_option_refused(self):
        via = load("viability_signed.json")
        via["recommended_option"] = "GO"
        path = FIX / "_tmp_rec.json"
        path.write_text(json.dumps(via))
        with self.assertRaises(ad.Hard):
            ad.run(base_manifest(viability_register=str(path)), FIX)
        path.unlink()

    def test_26_fx_combine_requires_table(self):
        with self.assertRaises(ad.Hard) as ctx:
            ad.run(base_manifest(combine_currencies=True), FIX)
        self.assertEqual(ctx.exception.code, ad.E_FX_MIXED)

    def test_27_fx_table_without_date_refused(self):
        with self.assertRaises(ad.Hard) as ctx:
            ad.run(base_manifest(combine_currencies=True, fx_table={"source_ref": "x", "base_currency": "USD", "rates": {"EUR": 1.1}}), FIX)
        self.assertEqual(ctx.exception.code, ad.E_FX_TABLE)

    def test_28_fx_table_without_source_refused(self):
        with self.assertRaises(ad.Hard) as ctx:
            ad.run(base_manifest(combine_currencies=True, fx_table={"date": "2026-01-01", "base_currency": "USD", "rates": {"EUR": 1.1}}), FIX)
        self.assertEqual(ctx.exception.code, ad.E_FX_TABLE)

    def test_29_fx_combine_ok(self):
        out = ad.run(base_manifest(
            combine_currencies=True,
            fx_table={"date": "2026-01-01", "source_ref": "FICTIONAL FX desk", "base_currency": "USD", "rates": {"EUR": 1.1}},
        ), FIX)
        self.assertIsNotNone(out["combined_currency_series"])
        self.assertEqual(out["combined_currency_series"]["currency"], "USD")
        self.assertIn("date", out["combined_currency_series"]["fx"])

    def test_30_assumptions_carry_exclusivity_scenarios(self):
        out = ad.run(base_manifest(), FIX)
        excl = out["per_currency"]["USD"]["assumptions_input"]["benchmarks"]["exclusivity_scenarios"]
        self.assertGreaterEqual(len(excl), 2)

    def test_31_drivers_include_pos_and_peak(self):
        out = ad.run(base_manifest(), FIX)
        names = {d["name"] for d in out["per_currency"]["USD"]["scenario_drivers"]}
        self.assertIn("peak_net_revenue", names)
        self.assertIn("probability_of_success", names)

    def test_32_check_marker_flagged_not_filled(self):
        rev = load("revenue_signed.json")
        rev["questions"] = ["open [CHECK] item for FICTIONAL reviewer"]
        path = FIX / "_tmp_check.json"
        path.write_text(json.dumps(rev))
        out = ad.run(base_manifest(revenue_register=str(path)), FIX)
        self.assertTrue(any(f["code"] == ad.G_CHECK for f in out["flags"]))
        path.unlink()

    def test_33_near_miss_recommended_forecast_null_required(self):
        rev = load("revenue_signed.json")
        rev["recommended_forecast"] = "mid"
        path = FIX / "_tmp_rec_fc.json"
        path.write_text(json.dumps(rev))
        with self.assertRaises(ad.Hard):
            ad.run(base_manifest(revenue_register=str(path)), FIX)
        path.unlink()

    def test_34_same_currency_countries_summed(self):
        rev = load("revenue_signed.json")
        # second US country same currency
        extra = copy.deepcopy(rev["countries"][0])
        extra["country"] = "US-2"
        for scen in ("low", "mid", "high"):
            for row in extra["years"][scen]:
                row["net"] = 1000.0
                row["gross"] = 2000.0
        rev["countries"].append(extra)
        # drop EUR to isolate
        rev["countries"] = [c for c in rev["countries"] if c["currency"] == "USD"] + [extra]
        # actually countries now has original US + extra; remove DE
        rev["countries"] = [rev["countries"][0], extra]
        path = FIX / "_tmp_sum.json"
        path.write_text(json.dumps(rev))
        out = ad.run(base_manifest(revenue_register=str(path)), FIX)
        low0 = out["per_currency"]["USD"]["dcf_input"]["scenarios"][0]["net_revenue"][0]["value"]
        self.assertEqual(low0, 50000000.0 + 1000.0)
        path.unlink()


if __name__ == "__main__":
    unittest.main()
