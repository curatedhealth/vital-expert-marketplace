import json
import unittest
from pathlib import Path

import runway as rw

HERE = Path(__file__).resolve().parent


def base(**kw):
    d = {"mode": "company", "period_end": "2026-06-30", "cash": {"cash_and_equivalents": 100, "marketable_securities": 20},
         "burn": {"basis": "operating_cash_flow_trailing", "basis_source": "FICTIONAL 10-Q cash flow statement", "monthly_burn": 10}}
    d.update(kw)
    return d


def sc(out, i=0):
    return out["runway"]["scenarios"][i]


class TestRunway(unittest.TestCase):
    def test_simple_twelve_months_not_flagged(self):
        r = sc(rw.run(base()))
        self.assertEqual(r["runway_months"], 12.0)
        self.assertEqual(r["cash_out_date"], "2027-06-30")
        self.assertEqual(r["flags"], [])

    def test_just_under_twelve_months_flagged_with_both_rules(self):
        d = base()
        d["cash"]["cash_and_equivalents"] = 99.9
        r = sc(rw.run(d))
        self.assertLess(r["runway_months"], 12.0)
        self.assertEqual({f["rule"] for f in r["flags"]}, {"FIN-HORIZON-12M", "FIN-AUDITOR-1Y"})

    def test_scheduled_outflow_known_answer(self):
        # 120 cash, 10 per month, 24 paid in month 3: after 3 months 120-30-24=66, 6.6 months left, total 9.6
        d = base(outflows=[{"name": "milestone", "date": "2026-09-15", "amount": 24, "status": "scheduled"}])
        self.assertEqual(sc(rw.run(d))["runway_months"], 9.6)

    def test_contingent_outflow_only_in_scenario_that_includes_it(self):
        d = base(outflows=[{"name": "milestone", "date": "2026-09-15", "amount": 24, "status": "contingent"}],
                 scenarios=[{"name": "base"}, {"name": "milestone paid", "include_contingent_outflows": True}])
        out = rw.run(d)
        self.assertEqual(sc(out, 0)["runway_months"], 12.0)
        self.assertEqual(sc(out, 1)["runway_months"], 9.6)

    def test_closed_inflow_counts_expected_inflow_does_not(self):
        d = base(inflows=[{"name": "closed raise", "date": "2026-08-15", "amount": 50, "status": "closed"},
                          {"name": "planned raise", "date": "2026-10-15", "amount": 100, "status": "expected"}],
                 scenarios=[{"name": "base"}, {"name": "with expected", "include_expected_inflows": True}])
        out = rw.run(d)
        self.assertEqual(sc(out, 0)["runway_months"], 17.0)
        self.assertEqual(sc(out, 1)["runway_months"], 27.0)

    def test_burn_multiplier_scenario(self):
        d = base(scenarios=[{"name": "base"}, {"name": "burn +50%", "burn_multiplier": 1.5, "multiplier_source": "FICTIONAL budget downside case (input)"}])
        out = rw.run(d)
        self.assertEqual(sc(out, 1)["runway_months"], 8.0)
        self.assertEqual(sc(out, 1)["multiplier_source"], "FICTIONAL budget downside case (input)")

    def test_unsourced_multiplier_named_as_open_item(self):
        # E-R13: the script computes the row but names the missing source; the register validator rejects the row (E_SENSITIVITY)
        for src in (None, "", "[CHECK]", "GAP", "analyst"):
            scen = {"name": "trailing +15%", "burn_multiplier": 1.15}
            if src is not None:
                scen["multiplier_source"] = src
            out = rw.run(base(scenarios=[{"name": "base"}, scen]))
            self.assertEqual(len(out["runway"]["scenarios"]), 2, src)
            self.assertEqual(out["runway"]["open_items"][0]["rule"], "E-R13")
            self.assertEqual(out["runway"]["open_items"][0]["scenario"], "trailing +15%")
        out = rw.run(base(scenarios=[{"name": "base"}, {"name": "burn +25%", "burn_multiplier": 1.25, "multiplier_source": "buyer request at intake"}]))
        self.assertEqual(out["runway"]["open_items"], [])

    def test_multiplier_one_needs_no_source(self):
        out = rw.run(base(scenarios=[{"name": "base", "burn_multiplier": 1.0}]))
        self.assertEqual(out["runway"]["open_items"], [])
        self.assertEqual(sc(out)["runway_months"], 12.0)

    def test_undated_item_never_placed(self):
        # E-R12: an undated outflow is left out of every scenario (no assumed date, no bound) and its amount is shown with its burn equivalent
        d = base(outflows=[{"name": "commitment", "amount": 25, "status": "scheduled"},
                           {"name": "milestone", "amount": 5, "status": "contingent"}],
                 scenarios=[{"name": "base"}, {"name": "with contingent", "include_contingent_outflows": True}])
        out = rw.run(d)
        self.assertEqual([s["runway_months"] for s in out["runway"]["scenarios"]], [12.0, 12.0])
        und = {u["name"]: u for u in out["runway"]["undated_items"]}
        self.assertEqual(und["commitment"]["months_of_stated_burn"], 2.5)
        self.assertEqual(und["milestone"]["months_of_stated_burn"], 0.5)
        self.assertTrue(all(u["rule"] == "E-R12" for u in und.values()))
        gap = [g for g in out["runway"]["gaps"] if g["field"] == "outflows.commitment.date"][0]
        self.assertIn("blocked", gap["consequence"])

    def test_horizon_position_names_short_and_long_term_split(self):
        # E-R17: VP-E-001 short-term (next 12 months from the period end) versus long-term (beyond)
        long_ = sc(rw.run(base(cash={"cash_and_equivalents": 150, "marketable_securities": 0})))
        self.assertEqual(long_["months_vs_12_month_horizon"], 3.0)
        self.assertTrue(long_["horizon_position"].startswith("long-term"))
        self.assertIn("short-term versus long-term", long_["horizon_position"])
        short = sc(rw.run(base(cash={"cash_and_equivalents": 90, "marketable_securities": 0})))
        self.assertEqual(short["months_vs_12_month_horizon"], -3.0)
        self.assertTrue(short["horizon_position"].startswith("short-term"))
        ifrs = sc(rw.run(base(reporting_framework="IFRS", cash={"cash_and_equivalents": 150, "marketable_securities": 0})))
        self.assertIn("IAS 1.26", ifrs["horizon_position"])
        self.assertNotIn("Item 303", ifrs["horizon_position"])

    def test_burn_gap_names_what_is_blocked(self):
        # E-R3: the consequence names the runway, cash-out date, horizon flags and the 12-month comparison
        d = base()
        d["burn"]["basis_source"] = ""
        g = [x for x in rw.run(d)["runway"]["gaps"] if x["field"] == "burn"][0]
        for need in ("cash-out date", "FIN-HORIZON-12M", "FIN-AUDITOR-1Y", "12-month short-term horizon", "VP-E-001", "Request"):
            self.assertIn(need, g["consequence"])
        d["reporting_framework"] = "IFRS"
        g = [x for x in rw.run(d)["runway"]["gaps"] if x["field"] == "burn"][0]
        self.assertIn("FIN-IAS1-12M", g["consequence"])
        self.assertNotIn("FIN-HORIZON-12M", g["consequence"])

    def test_restricted_cash_excluded(self):
        d = base()
        d["cash"]["restricted"] = 30
        out = rw.run(d)
        self.assertEqual(out["runway"]["liquid_cash"], 120.0)
        self.assertEqual(out["runway"]["restricted_cash_excluded"], 30.0)
        self.assertTrue(any("restricted" in f for f in out["runway"]["flags"]))

    def test_debt_maturity_inside_horizon_reduces_runway(self):
        d = base(debt=[{"name": "term loan", "amount": 36, "due": "2026-12-31"}])
        # 6 months: 120-60-36 = 24 left, 2.4 more months
        self.assertEqual(sc(rw.run(d))["runway_months"], 8.4)

    def test_missing_burn_is_gap_and_no_runway(self):
        d = base()
        d["burn"] = {"basis": "operating_cash_flow_trailing", "monthly_burn": 10}
        out = rw.run(d)
        self.assertEqual(out["runway"]["scenarios"], [])
        self.assertTrue(out["runway"]["gaps"][0]["consequence"].startswith("no runway"))

    def test_unknown_burn_basis_rejected_as_gap(self):
        d = base()
        d["burn"]["basis"] = "unknown"
        self.assertEqual(rw.run(d)["runway"]["scenarios"], [])

    def test_event_on_or_before_period_end_rejected(self):
        d = base(outflows=[{"name": "old", "date": "2026-06-30", "amount": 5, "status": "scheduled"}])
        with self.assertRaises(rw.InputError) as c:
            rw.run(d)
        self.assertEqual(c.exception.code, "E_DATE")

    def test_event_without_date_is_gap_not_estimate(self):
        d = base(outflows=[{"name": "undated", "amount": 5, "status": "scheduled"}])
        out = rw.run(d)
        self.assertEqual(sc(out)["runway_months"], 12.0)
        self.assertTrue(any("undated" in g["field"] for g in out["runway"]["gaps"]))

    def test_beyond_sixty_months(self):
        d = base()
        d["cash"]["cash_and_equivalents"] = 10000
        self.assertEqual(sc(rw.run(d))["runway_months"], ">60")

    def test_zero_cash_runs_out_at_period_end(self):
        d = base()
        d["cash"] = {"cash_and_equivalents": 0}
        self.assertEqual(sc(rw.run(d))["runway_months"], 0.0)

    def test_disabled_asc_rule_prints_check_and_does_not_apply(self):
        out = rw.run(base())
        self.assertTrue(any("FIN-ASC205-40-ISSUE" in m and "[CHECK]" in m for m in out["checks"]))

    def test_month_end_clamp(self):
        self.assertEqual(rw.add_months(rw.dt.date(2026, 8, 31), 1).isoformat(), "2026-09-30")


class TestScope(unittest.TestCase):
    def test_asset_mode_rejects_dilution_and_tax(self):
        d = base(mode="asset", dilution={"shares_outstanding_start": 100, "rounds": []})
        with self.assertRaises(rw.InputError) as c:
            rw.run(d)
        self.assertEqual(c.exception.code, "E_SCOPE")

    def test_asset_mode_runway_only(self):
        out = rw.run(base(mode="asset"))
        self.assertNotIn("dilution", out)

    def test_investor_mode_needs_three_scenarios(self):
        with self.assertRaises(rw.InputError) as c:
            rw.run(base(mode="investor"))
        self.assertEqual(c.exception.code, "E_INVESTOR")
        ok = rw.run(base(mode="investor", scenarios=[{"name": "a"}, {"name": "b", "burn_multiplier": 1.25, "multiplier_source": "FICTIONAL input"},
                                                       {"name": "c", "burn_multiplier": 0.8, "multiplier_source": "FICTIONAL input"}]))
        self.assertEqual(len(ok["runway"]["scenarios"]), 3)

    def test_bad_mode(self):
        with self.assertRaises(rw.InputError):
            rw.run(base(mode="other"))


class TestDilution(unittest.TestCase):
    def test_two_rounds_known_answer(self):
        d = base(dilution={"shares_outstanding_start": 100, "rounds": [
            {"name": "A", "date": "2025-01-15", "shares_issued": 25, "price_per_share": 4.0},
            {"name": "B", "date": "2026-03-01", "shares_issued": 50, "price_per_share": 3.0}]})
        r = rw.run(d)["dilution"]["rounds"]
        self.assertEqual(r[0]["dilution_pct"], 20.0)
        self.assertEqual(r[0]["start_holders_retained_pct"], 80.0)
        self.assertEqual(r[1]["dilution_pct"], 28.57)
        self.assertEqual(r[1]["start_holders_retained_pct"], 57.14)
        self.assertEqual(rw.run(d)["dilution"]["total_gross_proceeds_priced_rounds"], 250.0)


class TestTax(unittest.TestCase):
    def tax(self, **t):
        return rw.run(base(tax=t))["tax"]

    def test_threshold_is_more_than_fifty(self):
        over = self.tax(net_operating_losses_present=True, ownership_shift_points_3y=30, transaction_shift_points=21)
        self.assertTrue(any(isinstance(f, dict) and "more than 50" in f["message"] for f in over["flags"]))
        at = self.tax(net_operating_losses_present=True, ownership_shift_points_3y=30, transaction_shift_points=20)
        self.assertTrue(any(isinstance(f, dict) and "not more than 50" in f["message"] for f in at["flags"]))

    def test_no_losses_reported(self):
        self.assertIn("no loss carryforward", self.tax(net_operating_losses_present=False)["flags"][0])

    def test_unknown_losses_is_gap(self):
        self.assertTrue(self.tax()["gaps"])

    def test_specialist_is_human_only_and_limit_not_computed(self):
        t = self.tax(net_operating_losses_present=True, ownership_shift_points_3y=10, transaction_shift_points=60)
        self.assertEqual(t["specialist"], "HUMAN ONLY")
        self.assertNotIn("limitation_amount", t)


class TestRulesFile(unittest.TestCase):
    def test_every_rule_has_status_and_passage(self):
        rules = json.loads((HERE.parent / "references" / "rules" / "finance-rules.json").read_text())["rules"]
        for r in rules:
            self.assertIn(r["status"], ("VERIFIED-REOPENED", "SUMMARY-ONLY", "[CHECK]"))
            self.assertTrue(r["passage"])

    def test_disabled_rule_does_not_apply_when_file_says_so(self):
        import tempfile
        rules = json.loads((HERE.parent / "references" / "rules" / "finance-rules.json").read_text())
        for r in rules["rules"]:
            if r["id"] == "FIN-HORIZON-12M":
                r["status"] = "[CHECK]"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(rules, f)
        d = base()
        d["cash"]["cash_and_equivalents"] = 50
        out = rw.run(d, f.name)
        self.assertEqual({x["rule"] for x in sc(out)["flags"]}, {"FIN-AUDITOR-1Y"})
        self.assertTrue(any("FIN-HORIZON-12M" in m for m in out["checks"]))

class TestRulesMatchRegisteredPassages(unittest.TestCase):
    """Every enabled rule points to registered passages; the numbers appear in them; the 80 percent and redaction rules are enabled."""

    @classmethod
    def setUpClass(cls):
        import json as _j
        base = Path(__file__).resolve().parent.parent
        reg = _j.loads((base / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"] for e in reg["passages"]}
        cls.rules = {r["id"]: r for r in _j.loads((base / "references" / "rules" / "finance-rules.json").read_text())["rules"]}

    def text(self, rid):
        return " ".join(self.p[i] for i in self.rules[rid]["passage_ids"])

    def test_enabled_rules_resolve(self):
        for rid, r in self.rules.items():
            if r["status"] == "VERIFIED-REOPENED":
                self.assertTrue(r["passage_ids"], rid)
                for pid in r["passage_ids"]:
                    self.assertIn(pid, self.p, rid)

    def test_numbers_in_passages(self):
        self.assertIn("next 12 months", self.text("FIN-HORIZON-12M"))
        self.assertIn("not to exceed one year beyond the date of the financial statements", self.text("FIN-AUDITOR-1Y"))
        self.assertIn("more than 50 percentage points", self.text("TAX-382-OWNERSHIP-50PT"))
        self.assertIn("3-year period", self.text("TAX-382-TESTING-3Y"))
        self.assertIn("long-term tax-exempt rate", self.text("TAX-382-LIMIT-FORMULA"))
        self.assertIn("80 percent", self.text("TAX-172-NOL-80PCT"))
        self.assertIn("not material", self.text("FIN-REDACTED-TERMS"))

    def test_asc_rule_stays_disabled(self):
        self.assertEqual(self.rules["FIN-ASC205-40-ISSUE"]["status"], "SUMMARY-ONLY")
        self.assertEqual(self.rules["FIN-ASC205-40-ISSUE"]["passage_ids"], [])

    def test_tax_flag_includes_80_percent_and_rate_source(self):
        out = rw.tax_flag({"tax": {"net_operating_losses_present": True, "ownership_shift_points_3y": 10, "transaction_shift_points": 5}}, rw.Rules(rw.DEFAULT_RULES))
        self.assertTrue(any(isinstance(f, dict) and f["rule"] == "TAX-172-NOL-80PCT" for f in out["flags"]))
        self.assertIn("Revenue Ruling", out["rate_source"])
        self.assertIn("no rate value", out["rate_source"])

    def test_max_months_is_labeled_engineering_rule(self):
        src = (Path(__file__).resolve().parent / "runway.py").read_text()
        self.assertIn("ENGINEERING RULE: MAX_MONTHS", src)
        self.assertEqual(rw.MAX_MONTHS, 60)


class TestNewInputs(unittest.TestCase):
    """Inputs and checks added on 9 November 2026 (audit G3-23, G3-24, G3-25, G3-30 and the dilution gap)."""

    def test_minimum_liquidity_covenant_reduces_runway(self):
        plain = rw.run(base())
        cov = rw.run(base(debt=[{"name": "L", "amount": 0, "due": "2030-01-31", "minimum_liquidity_covenant": 20, "covenant_status": "compliant"}]))
        self.assertEqual(sc(plain)["runway_months"], 12.0)
        self.assertEqual(sc(cov)["runway_months"], 10.0)
        self.assertEqual(cov["runway"]["covenant_cash_excluded"], 20.0)

    def test_covenant_status_missing_is_gap(self):
        out = rw.run(base(debt=[{"name": "L", "amount": 5, "due": "2030-01-31"}]))
        self.assertTrue(any("covenant_status" in g["field"] for g in out["runway"]["gaps"]))

    def test_covenant_breach_flags_rule_4_08c(self):
        out = rw.run(base(debt=[{"name": "L", "amount": 5, "due": "2030-01-31", "covenant_status": "breach"}]))
        self.assertTrue(any(isinstance(f, dict) and f["rule"] == "FIN-COVENANT-DEFAULT" for f in out["runway"]["flags"]))
        with self.assertRaises(rw.InputError):
            rw.run(base(debt=[{"name": "L", "amount": 5, "due": "2030-01-31", "covenant_status": "fine"}]))

    def test_filing_date_months_are_arithmetic_without_flag(self):
        # 13 months of runway from the period end: no Item 303 flag, but cash runs out about 11 months after a filing 2 months later
        d = base(filing_date="2026-08-31")
        d["cash"]["cash_and_equivalents"] = 110
        out = rw.run(d)
        self.assertEqual(sc(out)["runway_months"], 13.0)
        self.assertEqual(sc(out)["flags"], [])
        self.assertEqual(sc(out)["cash_out_date"], "2027-07-30")
        self.assertEqual(sc(out)["months_from_filing_date_to_cash_out"], 10.94)  # 333 days / 30.4375
        self.assertIn("no flag", sc(out)["filing_date_convention"])

    def test_missing_filing_date_is_gap(self):
        self.assertTrue(any(g["field"] == "filing_date" for g in rw.run(base())["runway"]["gaps"]))
        with self.assertRaises(rw.InputError):
            rw.run(base(filing_date="2026-06-01"))

    def test_ifrs_framework_uses_ias1_flag_only(self):
        d = base(reporting_framework="IFRS")
        d["cash"]["cash_and_equivalents"] = 50
        out = rw.run(d)
        self.assertEqual({x["rule"] for x in sc(out)["flags"]}, {"FIN-IAS1-12M"})
        with self.assertRaises(rw.InputError):
            rw.run(base(reporting_framework="JGAAP"))

    def test_overhang_arithmetic_and_gap(self):
        d = base(dilution={"shares_outstanding_start": 100, "rounds": [], "overhang": {"options_warrants_rights": 15, "convertible_shares": 10, "source": "FICTIONAL Item 201(d) table"}})
        ov = rw.run(d)["dilution"]["overhang"]
        self.assertEqual(ov["fully_diluted_shares"], 125.0)
        self.assertEqual(ov["overhang_pct_of_fully_diluted"], 20.0)
        self.assertEqual(ov["rule"], "FIN-OVERHANG-ITEM201D")
        gap = rw.run(base(dilution={"shares_outstanding_start": 100, "rounds": []}))["dilution"]
        self.assertTrue(any(g["field"] == "dilution.overhang" for g in gap["gaps"]))
        with self.assertRaises(rw.InputError):
            rw.run(base(dilution={"shares_outstanding_start": 100, "rounds": [], "overhang": {"options_warrants_rights": 5}}))

    def test_missing_shift_input_gives_no_total(self):
        t = rw.run(base(tax={"net_operating_losses_present": True, "transaction_shift_points": 30}))["tax"]
        msgs = [f["message"] for f in t["flags"] if isinstance(f, dict) and f["rule"] == "TAX-382-OWNERSHIP-50PT"]
        self.assertEqual(len(msgs), 1)
        self.assertIn("cannot tell", msgs[0])
        self.assertNotIn("not more than 50", msgs[0])

    def test_input_schema_enforced(self):
        with self.assertRaises(rw.InputError) as c:
            rw.run({"mode": "company", "period_end": "2026-06-30"})
        self.assertEqual(c.exception.code, "E_SCHEMA")

    def test_v3_fixture_runs(self):
        # good-runway-input-v3.json supersedes v2 (eval E-11 superseded by E-18): v2's 1.25 step has no source and is now an open item
        out = rw.run(json.loads((HERE.parent / "evals" / "fixtures" / "good-runway-input-v3.json").read_text()))
        self.assertEqual([s["runway_months"] for s in out["runway"]["scenarios"]], [10.0, 9.08, 18.0])
        ov = out["dilution"]["overhang"]
        self.assertEqual(ov["fully_diluted_shares"], 145.0)
        self.assertEqual(ov["overhang_total_shares"], 20.0)
        self.assertEqual(ov["overhang_pct_of_outstanding"], 16.0)
        self.assertEqual(out["runway"]["undated_items"][0]["months_of_stated_burn"], 0.6)

    def test_v2_fixture_names_missing_multiplier_source(self):
        out = rw.run(json.loads((HERE.parent / "evals" / "fixtures" / "good-runway-input-v2.json").read_text()))
        self.assertEqual([s["runway_months"] for s in out["runway"]["scenarios"]], [10.0, 9.08, 18.0])
        self.assertEqual(out["runway"]["open_items"][0]["rule"], "E-R13")


class TestRuleSourcesMatchMethodStandards(unittest.TestCase):
    """Audit G3-19: every rule's source id is a method-standards row that lists the rule's passage ids."""

    def test_source_rows_list_passages(self):
        import re
        base_dir = HERE.parent
        ms = (base_dir / "references" / "method-standards.md").read_text()
        rows = {}
        for line in ms.splitlines():
            if line.startswith("| E"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                rows[cells[0]] = line
        def expand(line):
            ids = set(re.findall(r"VP-E-\d{3}", line))
            for a, b in re.findall(r"VP-E-(\d{3}) to VP-E-(\d{3})", line):
                ids |= {f"VP-E-{n:03d}" for n in range(int(a), int(b) + 1)}
            return ids
        for r in json.loads((base_dir / "references" / "rules" / "finance-rules.json").read_text())["rules"]:
            self.assertIn(r["source"], rows, r["id"])
            self.assertTrue(set(r["passage_ids"]) <= expand(rows[r["source"]]), (r["id"], r["source"]))

    def test_tax_172_date_is_registered(self):
        reg = {e["id"]: e for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        self.assertIn("beginning after December 31, 2017", reg["VP-E-026"]["text"])
        self.assertIn("superseded_by", reg["VP-E-082"])
        self.assertIn("no longer be required to provide a contractual obligations table", reg["VP-E-083"]["text"])



class TestRuleIds(unittest.TestCase):
    """Round 2: SKILL.md lists rules E-R1 to E-R23 and the quoted script wording matches the script (E-R21)."""

    def test_skill_lists_rule_ids(self):
        import re
        skill = (HERE.parent / "SKILL.md").read_text()
        ids = set(re.findall(r"\[E-R(\d+)\]", skill))
        self.assertTrue({str(n) for n in range(1, 24)} <= ids)

    def test_quoted_tax_flag_wording_is_the_script_wording(self):
        d = base(tax={"net_operating_losses_present": True, "ownership_shift_points_3y": 10, "transaction_shift_points": 5})
        msg = [f["message"] for f in rw.run(d)["tax"]["flags"] if isinstance(f, dict) and f["rule"] == "TAX-172-NOL-80PCT"][0]
        skill = " ".join((HERE.parent / "SKILL.md").read_text().split())
        for phrase in ("computed without that deduction", "a tax specialist confirms which losses and years"):
            self.assertIn(phrase, msg)
            self.assertIn(phrase, skill)


if __name__ == "__main__":
    unittest.main()
