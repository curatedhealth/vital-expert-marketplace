import copy
import json
import tempfile
import unittest
from pathlib import Path

import analog_range as ar

HERE = Path(__file__).resolve().parent
GOOD = json.loads((HERE.parent / "evals" / "fixtures" / "good-analog-input.json").read_text())


def out(d):
    return ar.run(d)


class TestRange(unittest.TestCase):
    def test_known_answer_low_median_high(self):
        r = out(GOOD)["range"]
        self.assertEqual((r["low"], r["median"], r["high"], r["n"]), (400.0, 775.0, 1500.0, 4))
        self.assertEqual(r["spread_high_over_low"], 3.75)

    def test_excluded_analog_listed_with_reason_and_not_in_range(self):
        o = out(GOOD)
        self.assertEqual(o["excluded"][0]["name"], "FICTIONAL analog A5")
        self.assertLess(o["range"]["high"], 5200)

    def test_excluded_without_reason_rejected(self):
        g = copy.deepcopy(GOOD)
        g["analogs"][-1]["exclusion_reason"] = ""
        with self.assertRaises(ar.InputError):
            out(g)

    def test_leave_one_out_known_answers(self):
        loo = {x["without"]: x for x in out(GOOD)["leave_one_out"]}
        self.assertEqual((loo["FICTIONAL analog A4"]["low"], loo["FICTIONAL analog A4"]["median"], loo["FICTIONAL analog A4"]["high"]), (400.0, 650.0, 900.0))
        self.assertEqual(loo["FICTIONAL analog A1"]["median"], 900.0)

    def test_fewer_than_three_is_gap_and_no_range(self):
        g = copy.deepcopy(GOOD)
        g["analogs"] = g["analogs"][:2]
        o = out(g)
        self.assertIsNone(o["range"])
        self.assertTrue(any("fewer than 3" in x["consequence"] for x in o["gaps"]))

    def test_exactly_three_gives_range_without_leave_one_out_ranges(self):
        g = copy.deepcopy(GOOD)
        g["analogs"] = g["analogs"][:3]
        o = out(g)
        self.assertEqual(o["range"]["n"], 3)
        self.assertTrue(all("note" in x for x in o["leave_one_out"]))

    def test_never_a_single_point_or_forecast(self):
        o = out(GOOD)
        self.assertIn("not a forecast", o["not_a_forecast"])
        self.assertNotIn("point_estimate", json.dumps(o))
        self.assertTrue({"low", "median", "high"} <= set(o["range"]))

    def test_unsorted_input_and_even_median(self):
        g = copy.deepcopy(GOOD)
        g["analogs"] = list(reversed(g["analogs"]))
        self.assertEqual(out(g)["range"]["median"], 775.0)


class TestAnalogRules(unittest.TestCase):
    def test_similarity_basis_required(self):
        g = copy.deepcopy(GOOD)
        g["analogs"][0]["similarity_basis"] = " "
        with self.assertRaises(ar.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_ANALOG")

    def test_dated_source_required_and_not_after_reference(self):
        g = copy.deepcopy(GOOD)
        del g["analogs"][0]["source"]["date"]
        with self.assertRaises(ar.InputError):
            out(g)
        g = copy.deepcopy(GOOD)
        g["analogs"][0]["source"]["date"] = "2027-01-01"
        with self.assertRaises(ar.InputError):
            out(g)

    def test_origin_must_be_supplied_or_sourced(self):
        g = copy.deepcopy(GOOD)
        g["analogs"][0]["origin"] = "memory"
        with self.assertRaises(ar.InputError):
            out(g)

    def test_mixed_currency_or_geography_rejected_not_converted(self):
        g = copy.deepcopy(GOOD)
        g["analogs"][1]["currency"] = "EUR"
        with self.assertRaises(ar.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_BASIS")
        g = copy.deepcopy(GOOD)
        g["analogs"][1]["geography"] = "EU"
        with self.assertRaises(ar.InputError):
            out(g)

    def test_other_geography_rejected(self):
        g = copy.deepcopy(GOOD)
        g["analogs"][0]["geography"] = "JP"
        with self.assertRaises(ar.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_GEO")

    def test_peak_year_after_reference_rejected(self):
        g = copy.deepcopy(GOOD)
        g["analogs"][0]["peak_year"] = 2030
        with self.assertRaises(ar.InputError):
            out(g)

    def test_missing_peak_year_is_a_stated_gap_not_a_crash(self):
        for missing in ("delete", None, ""):
            g = copy.deepcopy(GOOD)
            g["max_year_spread"] = 3
            if missing == "delete":
                del g["analogs"][0]["peak_year"]
            else:
                g["analogs"][0]["peak_year"] = missing
            name = g["analogs"][0]["name"]
            o = out(g)
            self.assertEqual(o["range"]["n"], 4)
            self.assertEqual(o["range"]["low"], 400.0)
            self.assertIn(name, o["peak_years"]["excluded_for_missing_peak_year"])
            self.assertEqual(o["peak_years"]["n"], 3)
            self.assertTrue(any(name in x["field"] and "left out of the peak-year span" in x["consequence"] for x in o["gaps"]))
            self.assertTrue(any("3 of 4 included analogs" in f for f in o["flags"]))

    def test_all_peak_years_missing_gives_no_year_view(self):
        g = copy.deepcopy(GOOD)
        for a in g["analogs"]:
            a.pop("peak_year", None)
        o = out(g)
        self.assertIsNone(o["peak_years"])
        self.assertEqual(o["range"]["n"], 4)

    def test_missing_peak_year_cli_exit_zero(self):
        g = copy.deepcopy(GOOD)
        del g["analogs"][0]["peak_year"]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(g, f)
        self.assertEqual(ar.main(["x", f.name]), 0)

    def test_text_peak_year_rejected(self):
        g = copy.deepcopy(GOOD)
        g["analogs"][0]["peak_year"] = "soon"
        with self.assertRaises(ar.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_ANALOG")

    def test_negative_or_text_sales_rejected(self):
        for v in (-1, "lots"):
            g = copy.deepcopy(GOOD)
            g["analogs"][0]["peak_annual_sales"] = v
            with self.assertRaises(ar.InputError):
                out(g)

    def test_year_spread_flag(self):
        g = copy.deepcopy(GOOD)
        g["max_year_spread"] = 3
        self.assertTrue(any("span 5 years" in f for f in out(g)["flags"]))


class TestScaledAndBand(unittest.TestCase):
    def test_scaled_view_known_answer_and_label(self):
        s = out(GOOD)["scaled_view"]
        self.assertEqual((s["low"], s["median"], s["high"]), (270.0, 684.0, 780.0))
        self.assertIn("ENGINEERING ASSUMPTION", s["warning"])

    def test_scaled_view_off_unless_requested(self):
        g = copy.deepcopy(GOOD)
        g["scaled_view"] = False
        self.assertNotIn("scaled_view", out(g))

    def test_scaled_view_gap_when_populations_missing(self):
        g = copy.deepcopy(GOOD)
        for a in g["analogs"]:
            a["eligible_population"] = None
        o = out(g)
        self.assertNotIn("scaled_view", o)
        self.assertTrue(any("scaled view" in x["consequence"] for x in o["gaps"]))

    def test_error_band_disabled_and_requests_flagged(self):
        g = copy.deepcopy(GOOD)
        g["apply_forecast_error_band"] = True
        o = out(g)
        self.assertTrue(any("CHA-ERROR-BAND" in m and "[CHECK]" in m for m in o["checks"]))
        self.assertTrue(any("none is applied" in f for f in o["flags"]))
        self.assertEqual(o["range"]["low"], 400.0)

    def test_context_note_is_context_only(self):
        self.assertIn("54 of 260", out(GOOD)["context_note"])
        self.assertIn("No band is applied", out(GOOD)["context_note"])

    def test_rule_statuses(self):
        for r in json.loads((HERE.parent / "references" / "rules" / "viability-rules.json").read_text())["rules"]:
            self.assertIn(r["status"], ("VERIFIED", "CORRECTED", "PARTIAL", "UNVERIFIED", "[CHECK]", "[GAP]", "ENGINEERING RULE"))
            self.assertTrue(r["passage"])

    def test_enabling_band_rule_in_file_would_not_change_range_here(self):
        rules = json.loads((HERE.parent / "references" / "rules" / "viability-rules.json").read_text())
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(rules, f)
        self.assertEqual(ar.run(GOOD, f.name)["range"]["n"], 4)


class TestCli(unittest.TestCase):
    def test_exit_codes(self):
        self.assertEqual(ar.main(["x", str(HERE.parent / "evals" / "fixtures" / "good-analog-input.json")]), 0)
        self.assertEqual(ar.main(["x"]), 2)

class TestRulesMatchRegisteredPassages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json as _j
        base = Path(__file__).resolve().parent.parent
        reg = _j.loads((base / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"] for e in reg["passages"]}
        cls.rules = {r["id"]: r for r in _j.loads((base / "references" / "rules" / "viability-rules.json").read_text())["rules"]}

    def test_enabled_rules_resolve(self):
        for rid, r in self.rules.items():
            if r["status"] == "VERIFIED":
                self.assertTrue(r["passage_ids"], rid)
                for pid in r["passage_ids"]:
                    self.assertIn(pid, self.p, rid)

    def test_kossmeier_figures_in_passages(self):
        text = " ".join(self.p[i] for i in self.rules["KOSSMEIER-CONTEXT"]["passage_ids"])
        for s in ("33%", "55.9%", "2.15", "1.18", "too optimistic"):
            self.assertIn(s, text)
        self.assertIn("54", self.p["VP-H-010"])

    def test_context_is_not_a_band(self):
        o = out(GOOD)
        self.assertIn("Context only, not a band", o["forecast_error_context"])
        self.assertIn("no error band is applied", o["forecast_error_context"])
        self.assertNotIn("error_band", o)

    def test_cha_band_disabled_and_min_analogs_labeled(self):
        self.assertEqual(self.rules["CHA-ERROR-BAND"]["status"], "[CHECK]")
        self.assertEqual(self.rules["ANALOG-MIN-3"]["status"], "ENGINEERING RULE")
        self.assertIn("Gap stated", self.rules["ANALOG-MIN-3"]["passage"])
        self.assertEqual(ar.MIN_ANALOGS, 3)

    def test_broder_figures_in_passages_and_scope_stated(self):
        r = self.rules["BRODER-CONTEXT"]
        self.assertEqual(r["status"], "VERIFIED")
        self.assertIn("$5.5 of predicted cost, there is $1 of actual sales", self.p["VP-H-060"])
        self.assertIn("no more accurate", self.p["VP-H-062"])
        self.assertIn("non-random", self.p["VP-H-063"])
        self.assertIn("Amgen", self.p["VP-H-064"])
        for w in ("US only", "non-random", "Context only, no band"):
            self.assertIn(w, r["passage"])

    def test_broder_context_is_context_not_band(self):
        o = out(GOOD)
        c = o["forecast_error_context_us"]
        self.assertIn("Context only, not a band", c)
        self.assertIn("$5.5 of predicted cost there was $1 of actual sales", c)
        self.assertIn("No error band is applied", c)
        self.assertEqual(o["range"]["low"], 400.0)

    def test_old_status_word_no_longer_enables_a_rule(self):
        rules = json.loads((HERE.parent / "references" / "rules" / "viability-rules.json").read_text())
        for r in rules["rules"]:
            if r["id"] == "BRODER-CONTEXT":
                r["status"] = "VERIFIED-REOPENED"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(rules, f)
        self.assertNotIn("forecast_error_context_us", ar.run(GOOD, f.name))

    def test_practitioner_analog_criteria_registered(self):
        self.assertIn("order of entry and unmet need", self.p["VP-H-032"])
        self.assertIn("launch environment", self.p["VP-H-031"])


if __name__ == "__main__":
    unittest.main()
