#!/usr/bin/env python3
"""Tests for forecast_range.py. Run: python3 test_forecast.py"""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import forecast_range as fr  # noqa: E402

GOOD = json.loads((HERE.parent / "evals/fixtures/good-forecast-input.json").read_text())      # v1 input: arithmetic hand checks
GOOD2 = json.loads((HERE.parent / "evals/fixtures/good-forecast-input-v2.json").read_text())  # v2 input: growth, entries, price events


def good():
    return copy.deepcopy(GOOD)


def good2():
    return copy.deepcopy(GOOD2)


def codes(inp):
    try:
        fr.run(inp)
    except fr.RuleError as ex:
        return ex.code
    return None


def us(res):
    return next(c for c in res["countries"] if c["country"] == "US")


class TestArithmetic(unittest.TestCase):
    def test_gross_peak_by_hand(self):
        r = us(fr.run(good()))
        # 43200 patients x 0.14 share (year 3, held) x 0.8 adherence x 90000 list
        self.assertAlmostEqual(r["peak_gross_range"]["mid"], 43200 * 0.14 * 0.8 * 90000, places=0)
        self.assertAlmostEqual(r["peak_gross_range"]["low"], 30000 * 0.08 * 0.7 * 80000, places=0)
        self.assertAlmostEqual(r["peak_gross_range"]["high"], 53200 * 0.2 * 0.9 * 100000, places=0)

    def test_net_is_gross_times_ratio(self):
        r = us(fr.run(good()))
        self.assertAlmostEqual(r["peak_net_range"]["mid"], r["peak_gross_range"]["mid"] * 0.65, places=0)
        self.assertAlmostEqual(r["peak_net_range"]["low"], r["peak_gross_range"]["low"] * 0.55, places=0)

    def test_peak_year_by_scenario(self):
        r = us(fr.run(good()))
        self.assertEqual(r["peak_year"], {"low": 2033, "mid": 2032, "high": 2031})   # launch late / mid / early + 2 years

    def test_range_is_ordered(self):
        for c in fr.run(good())["countries"]:
            for k in ("peak_gross_range", "peak_net_range", "cumulative_gross_range", "cumulative_net_range"):
                self.assertLessEqual(c[k]["low"], c[k]["mid"])
                self.assertLessEqual(c[k]["mid"], c[k]["high"])

    def test_zero_before_launch(self):
        r = us(fr.run(good()))
        mid = {y["year"]: y for y in r["years"]["mid"]}
        self.assertEqual(mid[2029]["gross"], 0.0)
        self.assertGreater(mid[2030]["gross"], 0.0)

    def test_share_path_holds_last_value(self):
        r = us(fr.run(good()))
        mid = {y["year"]: y["gross"] for y in r["years"]["mid"]}
        self.assertAlmostEqual(mid[2033], mid[2032], places=0)

    def test_patient_growth_compounds(self):
        a = good()
        del a["countries"][0]["patient_growth_pct"]
        a["countries"][0]["patient_growth"] = {"low": 10, "mid": 10, "high": 10, "source_ref": "FICTIONAL trend record"}
        mid = {y["year"]: y["gross"] for y in us(fr.run(a))["years"]["mid"]}
        base = {y["year"]: y["gross"] for y in us(fr.run(good()))["years"]["mid"]}
        self.assertAlmostEqual(mid[2032] / base[2032], 1.1 ** 2, places=3)

    def test_single_unsourced_growth_refused(self):
        a = good(); a["countries"][0]["patient_growth_pct"] = 10
        self.assertEqual(codes(a), "E_GROWTH")
        a = good(); del a["countries"][0]["patient_growth_pct"]
        a["countries"][0]["patient_growth"] = {"low": 1, "mid": 2, "high": 3}
        self.assertEqual(codes(a), "E_GROWTH")

    def test_absent_growth_is_a_gap_and_sensitivity_gap(self):
        res = fr.run(good())
        self.assertTrue(any(g["field"] == "patient_growth" and g["country"] == "US" for g in res["gaps"]))
        row = next(x for x in us(res)["sensitivity"] if x["driver"] == "patient_growth")
        self.assertEqual(row["state"], "GAP")

    def test_growth_is_a_swept_driver(self):
        row = next(x for x in us(fr.run(good2()))["sensitivity"] if x["driver"] == "patient_growth")
        self.assertEqual(row["state"], "computed")
        self.assertGreater(row["cumulative_swing"], 0)

    def test_default_adherence_is_flagged_not_applied(self):
        res = fr.run(good())
        self.assertTrue(any("DE: adherence not supplied" in f for f in res["flags"]))

    def test_horizon_changes_cumulative(self):
        a = good(); a["horizon_years"] = 5
        self.assertLess(us(fr.run(a))["cumulative_gross_range"]["mid"], us(fr.run(good()))["cumulative_gross_range"]["mid"])


class TestLoe(unittest.TestCase):
    def test_no_erosion_before_end_year(self):
        r = us(fr.run(good()))
        mid = {y["year"]: y for y in r["years"]["mid"]}
        self.assertFalse(mid[2036]["loe_applied"])
        self.assertAlmostEqual(mid[2036]["gross"], mid[2035]["gross"], places=0)

    def test_erosion_ramps_after_end_year(self):
        r = us(fr.run(good()))
        mid = {y["year"]: y for y in r["years"]["mid"]}
        full = mid[2035]["gross"]
        f1 = 1 / 3
        self.assertAlmostEqual(mid[2037]["gross"], full * (1 - f1 * 0.5) * (1 - f1 * 0.5), places=0)   # 2037 is one year after 2036
        self.assertTrue(mid[2037]["loe_applied"])

    def test_floor_reached_after_years_to_floor(self):
        a = good(); a["horizon_years"] = 12
        mid = {y["year"]: y for y in us(fr.run(a))["years"]["mid"]}
        full = mid[2035]["gross"]
        self.assertAlmostEqual(mid[2039]["gross"], full * 0.5 * 0.5, places=0)

    def test_low_scenario_takes_the_high_decline(self):
        r = us(fr.run(good()))
        low = {y["year"]: y for y in r["years"]["low"]}
        self.assertTrue(low[2038]["loe_applied"])

    def test_missing_erosion_is_check_not_a_default(self):
        res = fr.run(good())
        de = next(c for c in res["countries"] if c["country"] == "DE")
        self.assertFalse(de["loe_applied"])
        self.assertIn("[CHECK] rule FC-LOE-DEFAULT-CURVE is disabled (status [CHECK]); nothing computed with it", res["checks"])
        self.assertIn("pre_loe_cumulative_net", de)

    def test_missing_exclusivity_end_is_gap(self):
        a = good(); a["countries"][0]["exclusivity_end"] = None
        res = fr.run(a)
        self.assertTrue(any(g["field"] == "exclusivity_end" for g in res["gaps"]))
        self.assertFalse(us(res)["loe_applied"])

    def test_loe_errors(self):
        a = good(); a["countries"][0]["loe"]["years_to_floor"] = 0
        self.assertEqual(codes(a), "E_LOE")
        a = good(); a["countries"][0]["loe"]["source_ref"] = ""
        self.assertEqual(codes(a), "E_LOE")
        a = good(); a["countries"][0]["loe"]["price_decline"]["high"] = 1.5
        self.assertEqual(codes(a), "E_RANGE")


class TestSensitivity(unittest.TestCase):
    def test_every_driver_has_a_row(self):
        for c in fr.run(good())["countries"]:
            self.assertEqual({s["driver"] for s in c["sensitivity"]}, set(fr.DRIVERS))

    def test_swing_is_difference_of_ends(self):
        s = next(x for x in us(fr.run(good()))["sensitivity"] if x["driver"] == "patients")
        self.assertAlmostEqual(s["peak_swing"], abs(s["peak_at_high_driver"] - s["peak_at_low_driver"]), places=1)

    def test_ranked_by_cumulative_swing(self):
        sw = [s.get("cumulative_swing", -1) for s in us(fr.run(good()))["sensitivity"]]
        self.assertEqual(sw, sorted(sw, reverse=True))

    def test_launch_year_moves_cumulative_not_peak(self):
        s = next(x for x in us(fr.run(good()))["sensitivity"] if x["driver"] == "launch_year")
        self.assertEqual(s["peak_swing"], 0.0)
        self.assertGreater(s["cumulative_swing"], 0)

    def test_inapplicable_rows_are_stated(self):
        de = next(c for c in fr.run(good())["countries"] if c["country"] == "DE")
        loe = next(s for s in de["sensitivity"] if s["driver"] == "loe_decline")
        self.assertEqual(loe["state"], "GAP")          # end date known, no erosion parameters
        a = good(); a["countries"][1]["exclusivity_end"] = None
        de = next(c for c in fr.run(a)["countries"] if c["country"] == "DE")
        self.assertEqual(next(s for s in de["sensitivity"] if s["driver"] == "loe_decline")["state"], "not applicable")

    def test_net_row_is_a_gap_without_net(self):
        a = good(); a["countries"][0]["net_price"] = None
        res = fr.run(a)
        row = next(s for s in us(res)["sensitivity"] if s["driver"] == "net_ratio")
        self.assertEqual(row["state"], "GAP")


class TestGapsAndDefaults(unittest.TestCase):
    def test_no_net_price_means_no_net_revenue(self):
        a = good(); a["countries"][0]["net_price"] = None
        res = fr.run(a)
        self.assertEqual(us(res)["peak_net_range"], {"state": "GAP"})
        self.assertIn("[CHECK] rule FC-NET-DEFAULT-RATIO is disabled (status [CHECK]); nothing computed with it", res["checks"])
        self.assertTrue(any(g["field"] == "net_price" for g in res["gaps"]))

    def test_no_uptake_is_gap_and_check(self):
        a = good(); a["countries"][0]["uptake"] = None
        res = fr.run(a)
        self.assertEqual(us(res)["state"], "GAP")
        self.assertIn("[CHECK] rule FC-UPTAKE-DEFAULT is disabled (status [CHECK]); nothing computed with it", res["checks"])
        self.assertIn("uptake", us(res)["missing"])

    def test_no_list_price_is_gap(self):
        a = good(); a["countries"][0]["list_price"] = None
        res = fr.run(a)
        self.assertEqual(us(res)["state"], "GAP")
        self.assertIn("consequence", us(res))

    def test_null_patients_and_launch_are_gaps(self):
        a = good(); a["countries"][0]["patients"] = None; a["countries"][0]["launch_year"] = None
        r = us(fr.run(a))
        self.assertEqual(r["state"], "GAP")
        self.assertEqual(r["missing"], ["launch_year", "patients"])

    def test_gap_country_does_not_stop_the_others(self):
        a = good(); a["countries"][0]["list_price"] = None
        res = fr.run(a)
        self.assertEqual(next(c for c in res["countries"] if c["country"] == "DE")["state"], "computed")


class TestRefusals(unittest.TestCase):
    def test_discount_keys_rejected(self):
        for k in ("discount_rate", "wacc", "npv", "rnpv"):
            a = good(); a[k] = 0.1
            self.assertEqual(codes(a), "E_DISCOUNT", k)
        a = good(); a["countries"][0]["discount_rate"] = 0.1
        self.assertEqual(codes(a), "E_DISCOUNT")

    def test_risk_adjustment_keys_rejected(self):
        for k in ("risk_adjust", "risk_adjusted", "pos_weight", "probability_weighted"):
            a = good(); a[k] = True
            self.assertEqual(codes(a), "E_RISK_ADJUST", k)

    def test_probability_of_success_is_shown_not_applied(self):
        res = fr.run(good())
        self.assertFalse(res["probability_of_success"]["applied"])
        self.assertEqual(res["probability_of_success"]["mid"], 0.11)
        self.assertAlmostEqual(us(res)["peak_gross_range"]["mid"], 43200 * 0.14 * 0.8 * 90000, places=0)

    def test_missing_pos_is_a_gap(self):
        a = good(); a["probability_of_success"] = None
        self.assertEqual(fr.run(a)["probability_of_success"]["state"], "GAP")

    def test_adopted_forecast_is_human_only(self):
        res = fr.run(good())
        self.assertEqual(res["adopted_forecast"], "HUMAN ONLY")
        self.assertIsNone(res["recommended_forecast"])
        self.assertIn("UNRISKED and UNDISCOUNTED", res["basis"])
        self.assertEqual(res["status"], "UNSIGNED")


class TestMarketsAndCurrency(unittest.TestCase):
    def test_eu_and_other_markets_rejected(self):
        for code in ("EU", "JP", "CA"):
            a = good(); a["countries"][1]["country"] = code
            self.assertEqual(codes(a), "E_MARKET", code)

    def test_duplicate_country(self):
        a = good(); a["countries"][1]["country"] = "US"; a["countries"][1]["currency"] = "USD"
        self.assertEqual(codes(a), "E_MARKET")

    def test_wrong_currency_for_country(self):
        a = good(); a["countries"][1]["currency"] = "USD"
        self.assertEqual(codes(a), "E_CURRENCY")

    def test_no_total_across_currencies_without_rates(self):
        t = fr.run(good())["total"]
        self.assertEqual(t["state"], "GAP")
        self.assertIn("nothing is converted", t["consequence"])

    def test_report_currency_without_fx_rejected(self):
        a = good(); a["report_currency"] = "USD"
        self.assertEqual(codes(a), "E_CURRENCY")

    def test_fx_after_reference_date_rejected(self):
        a = good(); a["report_currency"] = "USD"; a["fx"] = {"date": "2026-12-01", "source": "FICTIONAL", "rates": {"EUR": 1.1}}
        self.assertEqual(codes(a), "E_CURRENCY")

    def test_dated_fx_gives_a_total(self):
        a = good(); a["report_currency"] = "USD"; a["fx"] = {"date": "2026-10-31", "source": "FICTIONAL rate sheet", "rates": {"EUR": 1.1}}
        res = fr.run(a)
        t = res["total"]
        self.assertEqual(t["currency"], "USD")
        de = next(c for c in res["countries"] if c["country"] == "DE")
        y2032_total = next(x for x in t["years"]["mid"] if x["year"] == 2032)["gross"]
        y2032_us = next(x for x in us(res)["years"]["mid"] if x["year"] == 2032)["gross"]
        y2032_de = next(x for x in de["years"]["mid"] if x["year"] == 2032)["gross"]
        self.assertAlmostEqual(y2032_total, y2032_us + 1.1 * y2032_de, places=0)

    def test_missing_rate_for_a_currency(self):
        a = good(); a["report_currency"] = "USD"; a["fx"] = {"date": "2026-10-31", "source": "x", "rates": {"GBP": 1.3}}
        self.assertEqual(codes(a), "E_CURRENCY")

    def test_single_currency_total_without_conversion(self):
        a = good(); a["countries"] = [a["countries"][0]]
        self.assertEqual(fr.run(a)["total"]["state"], "computed")


class TestInputRules(unittest.TestCase):
    def test_list_price_needs_dated_source(self):
        a = good(); a["countries"][0]["list_price"]["source"] = {"ref": "x"}
        self.assertEqual(codes(a), "E_PRICE_SOURCE")
        a = good(); a["countries"][0]["list_price"]["source"]["date"] = "2027-01-01"
        self.assertEqual(codes(a), "E_PRICE_SOURCE")

    def test_team_assumption_list_price_is_flagged(self):
        a = good(); a["countries"][0]["list_price"]["public"] = False
        self.assertTrue(any("team assumption" in f for f in fr.run(a)["flags"]))

    def test_net_needs_a_named_setter_and_cannot_exceed_list(self):
        a = good(); a["countries"][0]["net_price"]["set_by"] = ""
        self.assertEqual(codes(a), "E_NET")
        a = good(); a["countries"][0]["net_price"]["ratio"]["high"] = 1.2
        self.assertEqual(codes(a), "E_RANGE")

    def test_range_order_and_numbers(self):
        a = good(); a["countries"][0]["patients"]["low"] = 99999
        self.assertEqual(codes(a), "E_RANGE")
        a = good(); a["countries"][0]["patients"]["mid"] = "many"
        self.assertEqual(codes(a), "E_RANGE")

    def test_uptake_rules(self):
        a = good(); a["countries"][0]["uptake"]["path"][0]["year"] = 2
        self.assertEqual(codes(a), "E_UPTAKE")
        a = good(); a["countries"][0]["uptake"]["basis"] = []
        self.assertEqual(codes(a), "E_UPTAKE")
        a = good(); a["countries"][0]["uptake"]["path"][1]["high"] = 1.4
        self.assertEqual(codes(a), "E_RANGE")

    def test_launch_year_order(self):
        a = good(); a["countries"][0]["launch_year"] = {"early": 2031, "mid": 2030, "late": 2029}
        self.assertEqual(codes(a), "E_RANGE")

    def test_dates_and_asset(self):
        a = good(); a["reference_date"] = "07/11/2026"
        self.assertEqual(codes(a), "E_DATE")
        a = good(); a["asset"] = {}
        self.assertEqual(codes(a), "E_ASSET")
        a = good(); a["countries"] = []
        self.assertEqual(codes(a), "E_MARKET")

    def test_market_access_cross_check_is_side_by_side(self):
        a = good(); a["countries"][0]["market_access_cross_check"] = {"pack_state": "Released", "peak_net_revenue": {"low": 1, "mid": 2, "high": 3}, "source_ref": "MA-1"}
        x = us(fr.run(a))["market_access_cross_check"]
        self.assertTrue(x["shown_side_by_side_not_merged"])
        self.assertEqual(x["peak_net_revenue"], {"low": 1, "mid": 2, "high": 3})
        self.assertEqual(us(fr.run(a))["peak_net_range"]["mid"], us(fr.run(good()))["peak_net_range"]["mid"])

    def test_deterministic(self):
        self.assertEqual(json.dumps(fr.run(good()), sort_keys=True), json.dumps(fr.run(good()), sort_keys=True))

    def test_no_network_imports(self):
        src = (HERE / "forecast_range.py").read_text()
        for bad in ("import socket", "urllib", "requests", "http.client"):
            self.assertNotIn(bad, src)


class TestRulesFile(unittest.TestCase):
    def test_every_rule_has_a_status_and_enabled_rules_have_support(self):
        rules = json.loads((HERE.parent / "references/rules/forecast-rules.json").read_text())["rules"]
        for r in rules:
            self.assertIn(r["status"], ("VERIFIED", "ENGINEERING RULE", "[CHECK]"), r["id"])
            if r["status"] == "VERIFIED":
                self.assertTrue(r["passage_ids"], r["id"])
                vp = {x["id"] for x in json.loads((HERE.parent / "references/verbatim-passages.json").read_text())["passages"]}
                self.assertTrue(set(r["passage_ids"]) <= vp, r["id"])
            if r["status"] == "ENGINEERING RULE":
                self.assertTrue(len(r.get("reason", "")) > 15, r["id"])
            if r["status"] == "[CHECK]":
                self.assertEqual(r["passage_ids"], [], r["id"])

    def test_disabled_rule_is_not_applied(self):
        import tempfile
        rules = json.loads((HERE.parent / "references/rules/forecast-rules.json").read_text())
        for r in rules["rules"]:
            if r["id"] == "FC-LOE-RAMP":
                r["status"] = "[CHECK]"
        p = Path(tempfile.mkdtemp()) / "r.json"
        p.write_text(json.dumps(rules))
        self.assertTrue(fr.Rules(p).on("FC-FUNNEL"))
        self.assertFalse(fr.Rules(p).on("FC-LOE-RAMP"))


class TestCli(unittest.TestCase):
    def run_cli(self, path, *a):
        return subprocess.run([sys.executable, str(HERE / "forecast_range.py"), str(path), *a], capture_output=True, text=True)

    def test_exit_0_and_json(self):
        r = self.run_cli(HERE.parent / "evals/fixtures/good-forecast-input.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["adopted_forecast"], "HUMAN ONLY")

    def test_exit_1_on_rule_violation(self):
        import tempfile
        a = good(); a["discount_rate"] = 0.08
        p = Path(tempfile.mkdtemp()) / "i.json"
        p.write_text(json.dumps(a))
        r = self.run_cli(p)
        self.assertEqual(r.returncode, 1)
        self.assertIn("E_DISCOUNT", r.stderr)

    def test_exit_2_on_usage(self):
        self.assertEqual(subprocess.run([sys.executable, str(HERE / "forecast_range.py")], capture_output=True, text=True).returncode, 2)


class TestHorizonAndShare(unittest.TestCase):
    def test_horizon_is_required(self):
        a = good(); del a["horizon_years"]
        self.assertEqual(codes(a), "E_RANGE")

    def test_horizon_before_floor_is_flagged(self):
        res = fr.run(good())
        self.assertTrue(any("before the exclusivity end or erosion floor" in f for f in res["flags"]))

    def test_flat_extrapolation_is_flagged_and_a_gap(self):
        res = fr.run(good())
        self.assertTrue(any("share held flat from year 4" in f and "[CHECK]" in f for f in res["flags"]))
        self.assertTrue(any(g["field"] == "uptake.path after year 3" for g in res["gaps"]))

    def test_stated_hold_is_labelled_not_a_gap(self):
        res = fr.run(good2())
        self.assertFalse(any(g["field"].startswith("uptake.path after") for g in res["gaps"]))
        self.assertTrue(any("as stated by FICTIONAL deal-team member" in f for f in res["flags"]))

    def test_hold_needs_setter_and_reason(self):
        a = good2(); a["countries"][0]["uptake"]["hold_after_last_year"] = {"set_by": "x"}
        self.assertEqual(codes(a), "E_UPTAKE")

    def test_identical_eu_launch_years_flagged(self):
        a = good2()
        fr_c = copy.deepcopy(a["countries"][1]); fr_c["country"] = "FR"; del fr_c["de_negotiated_amount"]
        a["countries"].append(fr_c)
        self.assertTrue(any("launch years are identical for DE, FR" in f for f in fr.run(a)["flags"]))

    def test_range_construction_is_stated(self):
        self.assertIn("corner combinations, not probability intervals", fr.run(good())["range_construction"])


class TestCompetitorEntry(unittest.TestCase):
    def test_entry_reduces_share_from_entry_year(self):
        r = us(fr.run(good2()))
        mid = {y["year"]: y["gross"] for y in r["years"]["mid"]}
        a = good2(); a["countries"][0]["competitor_entries"] = []; a["countries"][0]["competitor_entries_none_reason"] = "FICTIONAL test"
        base = {y["year"]: y["gross"] for y in us(fr.run(a))["years"]["mid"]}
        self.assertAlmostEqual(mid[2031], base[2031], places=0)               # before the mid entry year 2032
        self.assertAlmostEqual(mid[2032] / base[2032], 0.8, places=6)         # mid share loss 0.2 from 2032

    def test_low_case_takes_earliest_entry_and_highest_loss(self):
        r = us(fr.run(good2()))
        low = {y["year"]: y["gross"] for y in r["years"]["low"]}
        a = good2(); a["countries"][0]["competitor_entries"] = []; a["countries"][0]["competitor_entries_none_reason"] = "FICTIONAL test"
        base = {y["year"]: y["gross"] for y in us(fr.run(a))["years"]["low"]}
        self.assertAlmostEqual(low[2031] / base[2031], 0.7, places=6)         # early 2031, loss 0.3

    def test_absent_entries_are_a_gap_and_check(self):
        res = fr.run(good())
        self.assertTrue(any(g["field"] == "competitor_entries" for g in res["gaps"]))
        self.assertIn("[CHECK] rule FC-ENTRY-ORDER-DEFAULT is disabled (status [CHECK]); nothing computed with it", res["checks"])

    def test_empty_entries_need_a_reason(self):
        a = good2(); a["countries"][1]["competitor_entries_none_reason"] = ""
        self.assertEqual(codes(a), "E_ENTRY")

    def test_entry_needs_pipeline_ref_and_source(self):
        a = good2(); a["countries"][0]["competitor_entries"][0]["pipeline_ref"] = ""
        self.assertEqual(codes(a), "E_ENTRY")
        a = good2(); a["countries"][0]["competitor_entries"][0]["share_loss"]["high"] = 1.2
        self.assertEqual(codes(a), "E_RANGE")


class TestPriceEvents(unittest.TestCase):
    def test_ira_earliest_year_by_statute(self):
        from datetime import date as D
        self.assertEqual(fr.ira_earliest_year(D(2029, 10, 15), "drug"), 2039)          # 2036-10-15 > 1 Feb 2036, published 2037, applies 2039
        self.assertEqual(fr.ira_earliest_year(D(2029, 1, 15), "drug"), 2038)           # 2036-01-15 <= 1 Feb 2036, published 2036, applies 2038
        self.assertEqual(fr.ira_earliest_year(D(2029, 10, 15), "biological"), 2043)
        self.assertEqual(fr.ira_earliest_year(D(2012, 2, 29), "drug"), 2026)            # never before 2026 (VP-R-073)

    def test_ira_event_before_statute_refused(self):
        a = good2(); a["countries"][0]["price_events"][0]["from_year"] = {"early": 2037, "mid": 2040, "late": 2041}
        self.assertEqual(codes(a), "E_PRICE_EVENT")

    def test_ira_event_cuts_price_from_its_year(self):
        r = us(fr.run(good2()))
        mid = {y["year"]: y for y in r["years"]["mid"]}
        a = good2(); a["countries"][0]["price_events"] = []; a["countries"][0]["us_ira_none_reason"] = "FICTIONAL test"
        base = {y["year"]: y for y in us(fr.run(a))["years"]["mid"]}
        self.assertAlmostEqual(mid[2039]["gross"], base[2039]["gross"], places=0)
        self.assertAlmostEqual(mid[2040]["gross"] / base[2040]["gross"], 0.65, places=6)

    def test_us_without_ira_event_is_a_gap(self):
        res = fr.run(good())
        self.assertTrue(any(g["field"] == "us_ira" for g in res["gaps"]))
        self.assertEqual(next(x for x in us(res)["sensitivity"] if x["driver"] == "price_events")["state"], "GAP")

    def test_de_two_step_price(self):
        res = fr.run(good2())
        de = next(c for c in res["countries"] if c["country"] == "DE")
        mid = {y["year"]: y["gross"] for y in de["years"]["mid"]}
        # launch 2030: 6000 patients x 5% share x 1.0 adherence x (6 months at 70,000 + 6 months at 0.75 x 70,000) / 12
        self.assertAlmostEqual(mid[2030], 6000 * 0.05 * 70000 * (6 + 6 * 0.75) / 12, places=0)
        self.assertAlmostEqual(mid[2031], 6000 * 0.12 * 70000 * 0.75, places=0)

    def test_de_without_negotiated_amount_is_a_gap(self):
        res = fr.run(good())
        self.assertTrue(any(g["field"] == "de_negotiated_amount" for g in res["gaps"]))

    def test_negotiated_amount_is_de_only(self):
        a = good2(); a["countries"][0]["de_negotiated_amount"] = a["countries"][1]["de_negotiated_amount"]
        self.assertEqual(codes(a), "E_PRICE_EVENT")

    def test_price_event_needs_source_and_setter(self):
        a = good2(); a["countries"][0]["price_events"][0]["set_by"] = ""
        self.assertEqual(codes(a), "E_PRICE_EVENT")


class TestNetAndComparison(unittest.TestCase):
    def test_us_net_without_medicaid_element_is_flagged(self):
        self.assertTrue(any("Medicaid basic rebate" in f for f in fr.run(good())["flags"]))
        self.assertFalse(any("Medicaid basic rebate" in f for f in fr.run(good2())["flags"]))

    def test_seller_case_side_by_side(self):
        cc = fr.run(good2())["comparison_cases"][0]
        self.assertTrue(cc["shown_side_by_side_not_merged"])
        self.assertEqual(cc["position"], "above this skill's high")

    def test_comparison_needs_source_and_same_currency(self):
        a = good2(); a["comparison_cases"][0]["source_ref"] = ""
        self.assertEqual(codes(a), "E_COMPARISON")
        a = good2(); a["comparison_cases"][0]["currency"] = "EUR"
        self.assertEqual(codes(a), "E_COMPARISON")

    def test_comparison_does_not_change_ranges(self):
        a = good2(); a["comparison_cases"] = []
        self.assertEqual(us(fr.run(a))["peak_net_range"], us(fr.run(good2()))["peak_net_range"])

    def test_v2_every_driver_row_and_top_drivers(self):
        for c in fr.run(good2())["countries"]:
            self.assertEqual({s["driver"] for s in c["sensitivity"]}, set(fr.DRIVERS))
            self.assertEqual(len(c["what_would_change_the_picture"]["top_drivers_by_cumulative_swing"]), 2)

    def test_unsupplied_adherence_is_not_swept(self):
        de = next(c for c in fr.run(good2())["countries"] if c["country"] == "DE")
        self.assertEqual(next(x for x in de["sensitivity"] if x["driver"] == "adherence")["state"], "GAP")

    def test_drivers_match_validator(self):
        import validate_register as vr
        self.assertEqual(fr.DRIVERS, vr.DRIVERS)



class TestRound2(unittest.TestCase):
    """Round 2 general fixes (results_v2/R.md causes): rule ids, launch years used as given, erosion comparison, no relabels."""

    def test_no_owner_ruling_label_in_any_output(self):
        for inp in (good(), good2()):
            self.assertNotIn("owner ruling", json.dumps(fr.run(inp)))

    def test_every_gap_carries_a_rule_id(self):
        a = good2()
        del a["countries"][0]["net_price"]; a["countries"][1]["patient_growth"] = None
        for g in fr.run(a)["gaps"]:
            self.assertRegex(g["rule"], r"^(FC-[A-Z-]+|R-R\d+)$", g)

    def test_flags_carry_rule_ids(self):
        for f in fr.run(good2())["flags"]:
            self.assertRegex(f, r"\[(FC-|R-R)", f)

    def test_identical_eu_years_are_computed_not_gap(self):
        a = good2()
        fr_c = copy.deepcopy(a["countries"][1]); fr_c["country"] = "FR"; del fr_c["de_negotiated_amount"]
        a["countries"].append(fr_c)
        res = fr.run(a)
        self.assertTrue(all(c["state"] == "computed" for c in res["countries"]))
        self.assertTrue(any("used as given" in f and "R-R10" in f for f in res["flags"]))

    def test_stated_eu_approval_basis_is_flagged_and_computed(self):
        a = good2(); a["countries"][1]["launch_year_basis"] = "the EU approval year"
        res = fr.run(a)
        de = next(c for c in res["countries"] if c["country"] == "DE")
        self.assertEqual(de["state"], "computed")
        self.assertTrue(any(f.startswith("DE: the team states the launch years are the EU approval year") for f in res["flags"]))
        b = good2(); b["countries"][1]["launch_year_basis"] = "country reimbursed availability (timeline register B-2)"
        self.assertFalse(any("used as given and computed, labelled so" in f for f in fr.run(b)["flags"]))

    def test_cumulative_without_erosion_is_shown_when_erosion_applies(self):
        u = us(fr.run(good2()))
        self.assertTrue(u["loe_applied"])
        for sc in ("low", "mid", "high"):
            self.assertGreaterEqual(u["cumulative_gross_unadjusted"][sc], u["cumulative_gross_range"][sc])
            self.assertGreaterEqual(u["cumulative_net_unadjusted"][sc], u["cumulative_net_range"][sc])
        # by hand: without erosion the cumulative is the plain sum of the uneroded yearly series
        d = fr.country_inputs(good2()["countries"][0], fr.pdate("2026-11-07", "r"), [], [], fr.Rules(), None)
        d["_horizon"] = good2()["horizon_years"]
        plain = sum(v[0] for v in fr.series(d, "mid", erosion=False).values())
        self.assertAlmostEqual(u["cumulative_gross_unadjusted"]["mid"], round(plain, 2), places=2)

    def test_no_unadjusted_fields_without_erosion(self):
        a = good2()
        for c in a["countries"]:
            c.pop("loe", None)
        for c in fr.run(a)["countries"]:
            self.assertNotIn("cumulative_gross_unadjusted", c)

    def test_out_of_order_range_is_refused_with_guidance(self):
        a = good2(); a["countries"][1]["de_negotiated_amount"]["ratio_to_launch_price"] = {"low": 0.78, "mid": 0.70, "high": 0.60}
        with self.assertRaises(fr.RuleError) as ex:
            fr.run(a)
        self.assertEqual(ex.exception.code, "E_RANGE")
        self.assertIn("sorted by the agent; setter to confirm", ex.exception.message)
        self.assertIn("R-R22", ex.exception.message)

    def test_public_flag_is_reported_as_supplied(self):
        a = good2(); a["countries"][0]["list_price"]["public"] = True
        u = next(d for d in [fr.country_inputs(a["countries"][0], fr.pdate("2026-11-07", "r"), [], [], fr.Rules(), None)])
        self.assertIs(u["list_source"]["public"], True)

    def test_valuation_route_wording(self):
        a = good(); a["discount_rate"] = 0.1
        with self.assertRaises(fr.RuleError) as ex:
            fr.run(a)
        self.assertIn("a future capability that this plugin does not contain", ex.exception.message)
        self.assertNotIn("vital-", ex.exception.message)


class TestRound3Calculator(unittest.TestCase):
    """R-R23, R-ENG9 (reference date), R-R26, R-ENG7 (erosion direction), R-R7, R-ENG8 (Market Access state), R-R28 (seller value)."""

    def test_reference_date_from_inputs_is_marked_input(self):
        out = fr.run(good2())
        self.assertEqual(out["reference_date_basis"], "input")
        self.assertEqual(out["reference_date"], GOOD2["reference_date"])

    def test_no_reference_date_uses_run_date_as_gap(self):
        a = good2(); del a["reference_date"]; a["run_date"] = "2026-11-10"
        out = fr.run(a)
        self.assertTrue(out["reference_date"].startswith("[GAP] not supplied; run date 2026-11-10 used as the as-of date"))
        self.assertEqual(out["reference_date_basis"], "run date (reference date not supplied)")
        self.assertEqual(out["as_of_date"], "2026-11-10")

    def test_no_reference_date_and_no_run_date_is_refused(self):
        a = good2(); del a["reference_date"]
        self.assertEqual(codes(a), "E_DATE")
        a = good2(); a["reference_date"] = None
        self.assertEqual(codes(a), "E_DATE")

    def test_run_date_still_bounds_the_price_date(self):
        a = good2(); del a["reference_date"]; a["run_date"] = "2020-01-01"
        self.assertEqual(codes(a), "E_PRICE_SOURCE")

    def test_unadjusted_erosion_flag_says_overstated(self):
        out = fr.run(good2())
        f = [x for x in out["flags"] if "erosion parameters not supplied" in x]
        self.assertTrue(f)
        for x in f:
            self.assertIn("may be overstated", x)
            self.assertIn("R-R26", x)

    def test_market_access_row_without_output_states_pack_state(self):
        out = fr.run(good2())
        for c in out["countries"]:
            if c.get("state") == "GAP":
                continue
            x = c["market_access_cross_check"]
            self.assertFalse(x["counted"])
            self.assertIn("not Released", x["pack_state"] + x["note"])
            self.assertIn("R-ENG8", x["note"])

    def test_market_access_counted_only_when_released(self):
        a = good(); a["countries"][0]["market_access_cross_check"] = {"pack_state": "draft", "peak_net_revenue": {"low": 1, "mid": 2, "high": 3}, "source_ref": "MA-1"}
        self.assertFalse(us(fr.run(a))["market_access_cross_check"]["counted"])
        a["countries"][0]["market_access_cross_check"]["pack_state"] = "Released"
        self.assertTrue(us(fr.run(a))["market_access_cross_check"]["counted"])

    def test_seller_value_printed_as_supplied(self):
        a = good2()
        if not a.get("comparison_cases"):
            a["comparison_cases"] = [{"label": "seller management case", "country": "US", "metric": "peak_net", "currency": "USD",
                                      "value": {"point": 900000000}, "source_ref": "FICTIONAL DR-1", "date": "2026-10-01"}]
        row = fr.run(a)["comparison_cases"][0]
        self.assertIn("as supplied; not this skill's figure", row["value_as_supplied"])
        self.assertRegex(row["value_as_supplied"], r"\d")


if __name__ == "__main__":
    unittest.main()
