import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exclusivity_dates as ex  # noqa: E402
import validate_register as vr  # noqa: E402

GOOD = json.loads((HERE.parent / "evals" / "fixtures" / "good-exclusivity-input.json").read_text())


def us_case(**kw):
    d = {"asset": {"name": "FICTIONAL", "type": "small_molecule"}, "markets": ["US"], "patents": [], "us": {}}
    d["us"].update(kw)
    return d


def pte_case(expiry, ind, sub, appr, **extra):
    d = {"asset": {"name": "FICTIONAL", "type": "small_molecule"}, "markets": ["US"],
         "patents": [{"id": "P1", "family": "F", "jurisdiction": "US", "claim_types": ["composition"], "expiry": expiry, "issue_date": "1999-01-01"}],
         "us": {"approval_date": appr, "ind_effective_date": ind, "application_submitted_date": sub,
                "pte": {"patent_id": "P1", "application_date": appr, "issued_after_enactment": True,
                        "diligence_reduction_testing_days": 0, "diligence_reduction_approval_days": 0}}}
    d["us"]["pte"].update(extra)
    return d


def spc_case(filing, expiry, first, **spc):
    s = {"basic_patent_id": "E1", "application_date": None, "authorised_all_member_states": True, "pip_complied": False,
         "one_year_extension_taken_for_paediatric_indication": False}
    s.update(spc)
    return {"asset": {"name": "FICTIONAL", "type": "small_molecule"}, "markets": ["EU"],
            "patents": [{"id": "E1", "family": "F", "jurisdiction": "EP", "claim_types": ["composition"], "expiry": expiry, "issue_date": "2010-01-01", "filing_date": filing}],
            "eu": {"ma_date": first, "spc_first_authorisation_date": first, "spc": s}}


class TestDates(unittest.TestCase):
    def test_add_months_clamps(self):
        self.assertEqual(ex.add_months(date(2021, 1, 31), 1), date(2021, 2, 28))
        self.assertEqual(ex.add_years(date(2020, 2, 29), 1), date(2021, 2, 28))

    def test_unknown_rejected(self):
        with self.assertRaises(ex.RuleError) as c:
            ex.run(us_case(approval_date="unknown"))
        self.assertEqual(c.exception.code, "E_UNKNOWN")

    def test_bad_date(self):
        with self.assertRaises(ex.RuleError) as c:
            ex.run(us_case(approval_date="05/10/2020"))
        self.assertEqual(c.exception.code, "E_DATE")

    def test_market_outside_scope(self):
        d = us_case(approval_date="2020-01-01")
        d["markets"] = ["JP"]
        with self.assertRaises(ex.RuleError) as c:
            ex.run(d)
        self.assertEqual(c.exception.code, "E_MARKET")


class TestUS(unittest.TestCase):
    def test_nce_five_years_and_pediatric(self):
        out = ex.run(us_case(approval_date="2020-05-10", nce=True))
        self.assertEqual(out["markets"]["US"]["effective"]["regulatory_end"], "2025-05-10")
        out = ex.run(us_case(approval_date="2020-05-10", nce=True, pediatric_exclusivity_granted=True))
        self.assertEqual(out["markets"]["US"]["effective"]["regulatory_end"], "2025-11-10")

    def test_three_and_seven_years_take_the_later(self):
        out = ex.run(us_case(approval_date="2020-01-15", new_clinical_investigation=True, orphan=True))
        self.assertEqual(out["markets"]["US"]["effective"]["regulatory_end"], "2027-01-15")

    def test_biologic_twelve_years_and_filing_bar(self):
        d = us_case(approval_date="2019-12-31", first_licensure_date="2019-12-31")
        d["asset"]["type"] = "biologic"
        out = ex.run(d)
        per = {p["rule"]: p for p in out["markets"]["US"]["periods"]}
        self.assertEqual(per["US-BIO-12Y"]["end"], "2031-12-31")
        self.assertEqual(per["US-BIO-4Y-FILING"]["end"], "2023-12-31")

    def test_biologic_pediatric_six_months_enabled(self):
        """42 U.S.C. 262(m)(2) (VP-C-033): 12 years becomes 12 years 6 months; the 4-year filing bar becomes 4 years 6 months."""
        d = us_case(approval_date="2019-12-31", first_licensure_date="2019-12-31", pediatric_exclusivity_granted=True)
        d["asset"]["type"] = "biologic"
        out = ex.run(d)
        per = {p["rule"]: p for p in out["markets"]["US"]["periods"]}
        self.assertEqual(per["US-BIO-12Y"]["end"], "2032-06-30")
        self.assertEqual(per["US-BIO-4Y-FILING"]["end"], "2024-06-30")
        self.assertEqual(out["markets"]["US"]["effective"]["regulatory_end"], "2032-06-30")
        self.assertFalse(any("US-BIO-PED" in c for c in out["checks"]))

    def test_biologic_without_pediatric_unchanged(self):
        d = us_case(approval_date="2019-12-31", first_licensure_date="2019-12-31")
        d["asset"]["type"] = "biologic"
        out = ex.run(d)
        self.assertEqual(out["markets"]["US"]["effective"]["regulatory_end"], "2031-12-31")

    def test_gain_adds_five_years_to_nce(self):
        """21 U.S.C. 355f(a) (VP-C-040): the NCE period is extended by 5 years; 355f(b): in addition to pediatric exclusivity (VP-C-041)."""
        d = us_case(approval_date="2022-03-15", nce=True, qidp=True)
        out = ex.run(d)
        per = {p["rule"]: p for p in out["markets"]["US"]["periods"]}
        self.assertEqual(per["US-NCE-5Y"]["end"], "2032-03-15")
        d = us_case(approval_date="2022-03-15", nce=True, qidp=True, pediatric_exclusivity_granted=True)
        per = {p["rule"]: p for p in ex.run(d)["markets"]["US"]["periods"]}
        self.assertEqual(per["US-NCE-5Y"]["end"], "2032-09-15")

    def test_gain_does_not_apply_to_biologics(self):
        """21 U.S.C. 355f(c) (VP-C-042): not an application under 262(a)."""
        d = us_case(approval_date="2019-12-31", first_licensure_date="2019-12-31", qidp=True)
        d["asset"]["type"] = "biologic"
        out = ex.run(d)
        self.assertEqual(out["markets"]["US"]["effective"]["regulatory_end"], "2031-12-31")
        self.assertTrue(any("GAIN" in g["field"] for g in out["gaps"]))

    def test_nce1_rule_still_disabled(self):
        r = ex.Rules()
        self.assertIsNone(r.get("US-NCE1-4Y"))
        self.assertIsNotNone(r.get("US-GAIN-5Y"))
        self.assertIsNotNone(r.get("US-BIO-PED"))
        self.assertEqual(len(r.checks), 1)

    def test_pte_known_answer(self):
        out = ex.run(pte_case("2026-06-30", "2012-03-01", "2016-03-01", "2017-03-01"))
        e = out["markets"]["US"]["patents"][0]["extension"]
        self.assertEqual((e["testing_days"], e["approval_days"], e["extension_days_uncapped"]), (1461, 365, 1095))
        self.assertEqual(e["new_expiry"], "2029-06-29")
        self.assertIsNone(e["binding_cap"])

    def test_pte_fourteen_year_cap_binds(self):
        out = ex.run(pte_case("2030-01-01", "2012-03-01", "2016-03-01", "2017-03-01"))
        e = out["markets"]["US"]["patents"][0]["extension"]
        self.assertEqual(e["new_expiry"], "2031-03-01")
        self.assertIn("14-year", e["binding_cap"])

    def test_pte_five_year_cap_binds(self):
        out = ex.run(pte_case("2022-01-01", "2005-01-01", "2013-01-01", "2015-01-01"))
        e = out["markets"]["US"]["patents"][0]["extension"]
        self.assertEqual(e["extension_days_uncapped"], 2191)
        self.assertEqual(e["new_expiry"], "2027-01-01")
        self.assertIn("5-year", e["binding_cap"])

    def test_pte_late_application_flagged(self):
        out = ex.run(pte_case("2026-06-30", "2012-03-01", "2016-03-01", "2017-03-01", application_date="2017-06-01"))
        self.assertTrue(any("APPLICATION LATE" in n for n in out["markets"]["US"]["patents"][0]["extension"]["notes"]))

    def test_pte_date_order_error(self):
        with self.assertRaises(ex.RuleError) as c:
            ex.run(pte_case("2026-06-30", "2016-03-01", "2012-03-01", "2017-03-01"))
        self.assertEqual(c.exception.code, "E_PTE_ORDER")

    def test_pte_missing_diligence_is_a_gap(self):
        d = pte_case("2026-06-30", "2012-03-01", "2016-03-01", "2017-03-01")
        d["us"]["pte"]["diligence_reduction_testing_days"] = None
        out = ex.run(d)
        self.assertTrue(any("diligence" in g["field"] for g in out["gaps"]))

    def test_pte_patent_issued_after_ind_counts_from_issue(self):
        d = pte_case("2030-01-01", "2012-03-01", "2016-03-01", "2017-03-01")
        d["patents"][0]["issue_date"] = "2014-03-01"
        e = ex.run(d)["markets"]["US"]["patents"][0]["extension"]
        self.assertEqual(e["testing_days"], 731)  # 2014-03-01 to 2016-03-01 includes 29 Feb 2016

    def test_pediatric_attaches_only_to_marked_patents(self):
        d = pte_case("2026-06-30", "2012-03-01", "2016-03-01", "2017-03-01")
        d["patents"][0]["pediatric_extends"] = True
        d["us"]["pediatric_exclusivity_granted"] = True
        out = ex.run(d)
        self.assertEqual(out["markets"]["US"]["patents"][0]["final_expiry"], "2029-12-29")  # 2029-06-29 + 6 months


class TestEU(unittest.TestCase):
    def test_data_and_market_protection(self):
        d = {"asset": {"name": "F", "type": "small_molecule"}, "markets": ["EU"], "patents": [], "eu": {"ma_date": "2021-01-31"}}
        out = ex.run(d)["markets"]["EU"]
        per = {p["rule"]: p["end"] for p in out["periods"]}
        self.assertEqual(per["EU-DP-8Y"], "2029-01-31")
        self.assertEqual(per["EU-MP-10Y"], "2031-01-31")

    def test_pinned_eu_protection_fixed_authorisation_date(self):
        """F1 (7 Nov 2026): both periods run from the SAME authorisation date (Dir 2001/83 Art 10(1): ten years from initial authorisation; not 8 + 10)."""
        mk = lambda **kw: ex.run({"asset": {"name": "F", "type": "small_molecule"}, "markets": ["EU"], "patents": [], "eu": dict({"ma_date": "2021-01-31"}, **kw)})["markets"]["EU"]
        out = mk()
        per = {p["rule"]: p["end"] for p in out["periods"]}
        self.assertEqual(per, {"EU-DP-8Y": "2029-01-31", "EU-MP-10Y": "2031-01-31"})
        self.assertNotEqual(per["EU-MP-10Y"], "2039-01-31")
        self.assertEqual(out["effective"]["regulatory_end"], "2031-01-31")
        out = mk(new_indication_significant_benefit=True, new_indication_date="2027-06-01")
        self.assertEqual({p["rule"]: p["end"] for p in out["periods"]}, {"EU-DP-8Y": "2029-01-31", "EU-MP-10Y": "2032-01-31"})
        self.assertEqual(out["effective"]["regulatory_end"], "2032-01-31")

    def test_extra_year_boundary_is_end_of_eighth_year(self):
        mk = lambda d: ex.run({"asset": {"name": "F", "type": "small_molecule"}, "markets": ["EU"], "patents": [],
                               "eu": {"ma_date": "2021-01-31", "new_indication_significant_benefit": True, "new_indication_date": d}})["markets"]["EU"]["effective"]["regulatory_end"]
        self.assertEqual(mk("2029-01-31"), "2032-01-31")
        self.assertEqual(mk("2029-02-01"), "2031-01-31")

    def test_extra_year_needs_authorisation_inside_eight_years(self):
        base = {"asset": {"name": "F", "type": "small_molecule"}, "markets": ["EU"], "patents": [],
                "eu": {"ma_date": "2021-01-31", "new_indication_significant_benefit": True, "new_indication_date": "2027-06-01"}}
        self.assertEqual(ex.run(base)["markets"]["EU"]["effective"]["regulatory_end"], "2032-01-31")
        base["eu"]["new_indication_date"] = "2029-06-01"
        out = ex.run(base)
        self.assertEqual(out["markets"]["EU"]["effective"]["regulatory_end"], "2031-01-31")
        self.assertTrue(any("eight years" in f for f in out["flags"]))

    def test_orphan_ten_twelve_six(self):
        d = {"asset": {"name": "F", "type": "small_molecule"}, "markets": ["EU"], "patents": [], "eu": {"ma_date": "2021-01-31", "orphan_designated": True}}
        self.assertEqual(ex.run(d)["markets"]["EU"]["effective"]["regulatory_end"], "2031-01-31")
        d["eu"]["pip_compliance_statement"] = True
        self.assertEqual(ex.run(d)["markets"]["EU"]["effective"]["regulatory_end"], "2033-01-31")
        d["eu"]["orphan_reduced_to_six"] = True
        # market protection (10y) still runs; orphan period shorter; the later of the two is the regulatory end
        self.assertEqual(ex.run(d)["markets"]["EU"]["effective"]["regulatory_end"], "2031-01-31")

    def test_spc_known_answer(self):
        out = ex.run(spc_case("2010-06-15", "2030-06-15", "2019-03-01"))
        e = out["markets"]["EU"]["patents"][0]["extension"]
        self.assertEqual(e["days_after_five_year_reduction"], 1355)
        self.assertEqual(e["spc_end"], "2034-03-01")

    def test_spc_five_year_cap_and_paediatric_six_months(self):
        out = ex.run(spc_case("2005-01-01", "2025-01-01", "2019-01-01"))
        self.assertEqual(out["markets"]["EU"]["patents"][0]["extension"]["spc_end"], "2030-01-01")
        out = ex.run(spc_case("2005-01-01", "2025-01-01", "2019-01-01", pip_complied=True))
        self.assertEqual(out["markets"]["EU"]["patents"][0]["extension"]["spc_end"], "2030-07-01")

    def test_spc_paediatric_blocked_for_orphan_and_partial_authorisation(self):
        d = spc_case("2005-01-01", "2025-01-01", "2019-01-01", pip_complied=True)
        d["eu"]["orphan_designated"] = True
        e = ex.run(d)["markets"]["EU"]["patents"][0]["extension"]
        self.assertEqual(e["spc_end"], "2030-01-01")
        self.assertTrue(any("orphan" in n for n in e["notes"]))
        d = spc_case("2005-01-01", "2025-01-01", "2019-01-01", pip_complied=True, authorised_all_member_states=False)
        e = ex.run(d)["markets"]["EU"]["patents"][0]["extension"]
        self.assertTrue(any("all Member States" in n for n in e["notes"]))

    def test_spc_none_when_period_not_positive(self):
        e = ex.run(spc_case("2015-01-01", "2035-01-01", "2019-01-01"))["markets"]["EU"]["patents"][0]["extension"]
        self.assertIsNone(e["spc_end"])

    def test_spc_late_application_flagged(self):
        e = ex.run(spc_case("2010-06-15", "2030-06-15", "2019-03-01", application_date="2019-10-01"))["markets"]["EU"]["patents"][0]["extension"]
        self.assertTrue(any("APPLICATION LATE" in n for n in e["notes"]))

    def test_non_us_eu_patent_jurisdiction_rejected(self):
        d = copy.deepcopy(GOOD)
        d["patents"][0]["jurisdiction"] = "JP"
        with self.assertRaises(ex.RuleError) as c:
            ex.run(d)
        self.assertEqual(c.exception.code, "E_JURISDICTION")


class TestEffective(unittest.TestCase):
    def test_fixture_dates_and_both_effective_views(self):
        out = ex.run(GOOD)
        us = out["markets"]["US"]["effective"]
        self.assertEqual(us["effective_composition_only"], "2029-06-29")
        self.assertEqual(us["effective_all_patents"], "2031-02-01")
        self.assertEqual(out["status"], "UNSIGNED")
        self.assertIn("HUMAN ONLY", out["fto_opinion"])

    def test_regulatory_later_than_patents(self):
        d = us_case(approval_date="2024-01-01", orphan=True)
        d["patents"] = [{"id": "P1", "family": "F", "jurisdiction": "US", "claim_types": ["composition"], "expiry": "2026-01-01"}]
        self.assertEqual(ex.run(d)["markets"]["US"]["effective"]["effective_composition_only"], "2031-01-01")

    def test_disabled_rule_file_status_blocks_use(self):
        with tempfile.TemporaryDirectory() as td:
            rules = json.loads((HERE.parent / "references" / "rules" / "exclusivity-rules.json").read_text())
            for r in rules["rules"]:
                if r["id"] == "US-NCE-5Y":
                    r["status"] = "PARTIAL"
            p = Path(td) / "r.json"
            p.write_text(json.dumps(rules))
            out = ex.run(us_case(approval_date="2020-05-10", nce=True), rules_path=p)
            self.assertTrue(any("US-NCE-5Y" in c for c in out["checks"]))
            self.assertIsNone(out["markets"]["US"]["effective"]["regulatory_end"])

    def test_every_rule_has_status_and_passage(self):
        rules = json.loads((HERE.parent / "references" / "rules" / "exclusivity-rules.json").read_text())["rules"]
        for r in rules:
            self.assertIn(r["status"], ("VERIFIED", "PARTIAL", "[CHECK]"), r["id"])
            self.assertTrue(r["passage"].strip(), r["id"])

    def test_cli_exit_codes(self):
        f = HERE.parent / "evals" / "fixtures" / "good-exclusivity-input.json"
        r = subprocess.run([sys.executable, str(HERE / "exclusivity_dates.py"), str(f)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        r = subprocess.run([sys.executable, str(HERE / "exclusivity_dates.py"), "/nonexistent.json"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


def good_register():
    """The v2 good register: carries IP-01 to IP-09, search scope, options, decisions, ranking stability and pointers."""
    return json.loads((HERE.parent / "evals" / "fixtures" / "good-register-v3.json").read_text())


class TestRegister(unittest.TestCase):
    def codes(self, reg):
        return {c for c, _ in vr.run(reg)["errors"]}

    def test_good_register_passes_and_is_unsigned(self):
        out = vr.run(good_register())
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["status"], "UNSIGNED")

    def test_signed_when_reviewer_present(self):
        r = good_register()
        r["reviewer"] = {"name": "FICTIONAL Counsel", "date": "2026-11-07"}
        self.assertEqual(vr.run(r)["status"], "SIGNED")

    def test_fto_conclusion_phrases_are_rejected(self):
        for phrase in ("The asset is free to operate in the US.", "The product does not infringe P2.", "No blocking patents were found.",
                       "Freedom to operate is clear.", "The asset is unencumbered."):
            r = good_register()
            r["questions_for_counsel"].append(phrase)
            self.assertIn("E_FTO_CONCLUSION", self.codes(r), phrase)

    def test_fto_question_wording_is_allowed(self):
        r = good_register()
        r["questions_for_counsel"].append("Please give a freedom-to-operate opinion on P2 for the US launch.")
        self.assertNotIn("E_FTO_CONCLUSION", self.codes(r))

    def test_fto_field_must_say_human_only(self):
        r = good_register()
        r["fto_opinion"] = "clear"
        self.assertIn("E_FTO_FIELD", self.codes(r))

    def test_unknown_rejected(self):
        r = good_register()
        r["gaps"][0]["missing"] = "unknown"
        self.assertIn("E_UNKNOWN", self.codes(r))

    def test_unsourced_family_and_bad_claim_type(self):
        r = good_register()
        r["families"][0]["source"] = []
        r["families"][0]["claim_types"] = ["use"]
        self.assertTrue({"E_SOURCE", "E_CLAIM_TYPE"} <= self.codes(r))

    def test_check_marker_counts_as_source(self):
        r = good_register()
        r["families"][0]["source"] = "[CHECK]"
        self.assertNotIn("E_SOURCE", self.codes(r))

    def test_obligation_needs_source(self):
        r = good_register()
        del r["ownership"][0]["license_in"]["obligations"][0]["source"]
        self.assertIn("E_OBLIGATION", self.codes(r))

    def test_failure_modes_must_be_screened(self):
        r = good_register()
        r["failure_mode_screen"].pop()
        self.assertIn("E_FM_UNRESOLVED", self.codes(r))
        r = good_register()
        r["failure_mode_screen"][1].pop("register_ref")
        self.assertIn("E_FM_UNRESOLVED", self.codes(r))

    def test_questions_required_and_market_scope(self):
        r = good_register()
        r["questions_for_counsel"] = []
        r["markets"] = ["US", "JP"]
        self.assertTrue({"E_QUESTIONS", "E_MARKET"} <= self.codes(r))

class TestRulesMatchRegisteredPassages(unittest.TestCase):
    """Every enabled rule points to registered passages, and the number it applies appears in them."""

    @classmethod
    def setUpClass(cls):
        reg = json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"] for e in reg["passages"]}
        cls.rules = {r["id"]: r for r in json.loads((HERE.parent / "references" / "rules" / "exclusivity-rules.json").read_text())["rules"]}

    def text(self, rid):
        return " ".join(self.p[i] for i in self.rules[rid]["passage_ids"])

    def test_every_enabled_rule_has_resolving_passage_ids(self):
        for rid, r in self.rules.items():
            if r["status"] == "VERIFIED":
                self.assertTrue(r["passage_ids"], rid)
                for pid in r["passage_ids"]:
                    self.assertIn(pid, self.p, rid)

    def test_numbers_appear_in_passages(self):
        expect = {"US-NCE-5Y": "(NCE) – 5 years", "US-NCI-3Y": "– 3 years", "US-ODE-7Y": "seven years", "US-BIO-12Y": "12 years after the date on which the reference product",
                  "US-BIO-4Y-FILING": "4 years after the date on which the reference product", "US-PED-6M-PATENT": "six months after the date the patent expires",
                  "US-GAIN-5Y": "extended by 5 years", "US-PTE-CAP-5Y": "may not exceed five years", "US-PTE-CAP-14Y": "fourteen years",
                  "US-PTE-TESTING-HALF": "one-half of the time remaining", "US-PTE-DEADLINE-60D": "sixty-day period", "EU-DP-8Y": "eight-year period of data protection",
                  "EU-MP-10Y": "ten years have elapsed", "EU-MP-11Y": "maximum of eleven years", "EU-ORPHAN-10Y": "10 years", "EU-ORPHAN-12Y": "twelve years",
                  "EU-ORPHAN-6Y": "six years", "EU-SPC-DURATION": "reduced by a period of five years", "EU-SPC-PED-6M": "extended by six months", "EU-SPC-FILING-6M": "within six months"}
        for rid, s in expect.items():
            self.assertIn(s, self.text(rid), rid)

    def test_bio_ped_and_gain_text(self):
        self.assertIn("4 years and 6 months rather than 4 years and 12 years and 6 months rather than 12 years", self.text("US-BIO-PED"))
        self.assertIn("section 262(a) of title 42", self.text("US-GAIN-5Y"))
        self.assertIn("in addition to any extension", self.text("US-GAIN-5Y"))

    def test_nce1_stays_disabled_with_gap_stated(self):
        self.assertEqual(self.rules["US-NCE1-4Y"]["status"], "[CHECK]")
        self.assertIn("Gap stated", self.rules["US-NCE1-4Y"]["passage"])
        # Primary text is registered (S19 / VP-C-189); arithmetic stays off
        self.assertIn("VP-C-189", self.rules["US-NCE1-4Y"]["passage"])
        self.assertFalse(self.rules["US-NCE1-4Y"].get("passage_ids"))


class TestRuleSourcesMatchMethodStandards(unittest.TestCase):
    """G2-12: each rule's source ids are the method-standards rows whose Passage ids cover the rule's passages."""

    @classmethod
    def setUpClass(cls):
        cls.rules = json.loads((HERE.parent / "references" / "rules" / "exclusivity-rules.json").read_text())["rules"]
        cls.cover = {}
        for line in (HERE.parent / "references" / "method-standards.md").read_text().splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 6 or not re.match(r"^S\d+[a-z]?$", cells[0]):
                continue
            ids = set()
            for a, b in re.findall(r"VP-C-(\d{3})(?:\s+to\s+VP-C-(\d{3}))?", cells[4]):
                ids |= {f"VP-C-{n:03d}" for n in range(int(a), int(b or a) + 1)}
            cls.cover[cells[0]] = ids

    def test_sources_cover_passages(self):
        for r in self.rules:
            if not r.get("passage_ids"):
                continue
            srcs = [x.strip() for x in r["source"].split(",")]
            for s_ in srcs:
                self.assertIn(s_, self.cover, r["id"])
                self.assertTrue(self.cover[s_] & set(r["passage_ids"]), f"{r['id']}: source {s_} covers none of its passages")
            for pid in r["passage_ids"]:
                self.assertTrue(any(pid in self.cover[s_] for s_ in srcs), f"{r['id']}: {pid} not covered by {srcs}")

    def test_audit_corrections(self):
        by = {r["id"]: r["source"] for r in self.rules}
        self.assertEqual(by["US-BIO-12Y"], "S4")
        self.assertEqual(by["US-BIO-4Y-FILING"], "S4")
        self.assertEqual(by["US-BIO-PED"], "S4")
        self.assertEqual(by["US-PED-6M-EXCL"], "S1,S3")
        self.assertEqual(by["US-PED-6M-PATENT"], "S3")
        self.assertEqual(by["US-GAIN-5Y"], "S1,S5")
        self.assertTrue(by["US-ODE-7Y"].startswith("S1,S6"))

    def test_reading_rules_are_tagged(self):
        by = {r["id"]: r for r in self.rules}
        for rid in ("US-PTE-AFTER-ISSUE", "US-PTE-APPROVAL-PHASE-FULL"):
            self.assertTrue(by[rid].get("reading"), rid)
        out = ex.run(GOOD)["markets"]["US"]["patents"][0]["extension"]
        self.assertTrue(any(x.startswith("READING (counsel confirms)") for x in out["readings"]))


class TestPteEligibility(unittest.TestCase):
    """G2-W-C1: 35 U.S.C. 156(a) conditions (VP-C-200 to VP-C-202)."""

    def test_missing_inputs_make_extension_conditional(self):
        out = ex.run(pte_case("2025-01-01", "2010-01-01", "2014-01-01", "2015-01-01"))
        ext = out["markets"]["US"]["patents"][0]["extension"]
        self.assertTrue(ext["status"].startswith("CONDITIONAL"))
        self.assertIsNotNone(ext["new_expiry"])
        self.assertTrue(any(g["field"].startswith("pte eligibility") for g in out["gaps"]))

    def test_all_met(self):
        d = pte_case("2025-01-01", "2010-01-01", "2014-01-01", "2015-01-01", first_permitted_marketing=True,
                     previously_extended=False, applicant_is_owner_of_record=True)
        d["patents"][0]["pta_days"] = 0
        ext = ex.run(d)["markets"]["US"]["patents"][0]["extension"]
        self.assertEqual(ext["status"], "eligibility inputs met")
        self.assertEqual(set(ext["eligibility"].values()), {"met"})

    def test_not_first_marketing_or_previously_extended_blocks(self):
        for kw in ({"first_permitted_marketing": False}, {"previously_extended": True}, {"applicant_is_owner_of_record": False}):
            out = ex.run(pte_case("2025-01-01", "2010-01-01", "2014-01-01", "2015-01-01", **kw))
            row = out["markets"]["US"]["patents"][0]
            self.assertIsNone(row["extension"]["new_expiry"], kw)
            self.assertEqual(row["final_expiry"], "2025-01-01", kw)
            self.assertTrue(any("US-PTE-ELIGIBILITY" in f for f in out["flags"]), kw)

    def test_application_after_expiry_blocks(self):
        d = pte_case("2014-06-01", "2010-01-01", "2014-01-01", "2015-01-01")
        out = ex.run(d)
        self.assertIsNone(out["markets"]["US"]["patents"][0]["extension"]["new_expiry"])

    def test_passages(self):
        reg = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        self.assertIn("first permitted commercial marketing or use", reg["VP-C-202"])
        self.assertIn("has never been extended", reg["VP-C-200"])
        self.assertIn("which shall include any patent term adjustment granted under section 154(b)", reg["VP-C-200"])


class TestPtaAndTerminalDisclaimer(unittest.TestCase):
    """G2-W-C2: PTA is part of the base expiry (156(a)); a terminal disclaimer limits it (154(b)(2)(B), 253(b))."""

    def test_pta_added_before_extension(self):
        d = pte_case("2025-01-01", "2010-01-01", "2014-01-01", "2015-01-01")
        base = ex.run(d)["markets"]["US"]["patents"][0]
        d["patents"][0]["pta_days"] = 100
        row = ex.run(d)["markets"]["US"]["patents"][0]
        self.assertEqual(row["base_expiry"], "2025-04-11")
        self.assertEqual(date.fromisoformat(row["final_expiry"]) - date.fromisoformat(base["final_expiry"]), date(2025, 4, 11) - date(2025, 1, 1))

    def test_missing_pta_is_a_gap(self):
        out = ex.run(GOOD)
        self.assertTrue(any(g["field"].startswith("pta_days for P1") for g in out["gaps"]))

    def test_terminal_disclaimer_limits_base(self):
        d = {"asset": {"name": "FICTIONAL", "type": "small_molecule"}, "markets": ["US"], "us": {},
             "patents": [{"id": "P1", "family": "F", "jurisdiction": "US", "claim_types": ["composition"], "expiry": "2030-01-01",
                          "pta_days": 400, "terminal_disclaimer_date": "2030-06-30"}]}
        row = ex.run(d)["markets"]["US"]["patents"][0]
        self.assertEqual(row["base_expiry"], "2030-06-30")
        self.assertTrue(any("[CHECK]" in n for n in row["notes"]))

    def test_negative_pta_rejected(self):
        d = {"asset": {"name": "FICTIONAL", "type": "small_molecule"}, "markets": ["US"], "us": {},
             "patents": [{"id": "P1", "family": "F", "jurisdiction": "US", "claim_types": ["composition"], "expiry": "2030-01-01", "pta_days": -1}]}
        with self.assertRaises(ex.RuleError):
            ex.run(d)


class TestIndicationScope(unittest.TestCase):
    """G2-W-C4: indication-limited periods are kept apart from asset-level dates (VP-C-210, VP-C-211, VP-C-080)."""

    def test_orphan_sets_combined_date_but_not_asset_scope(self):
        d = us_case(approval_date="2024-01-01", orphan=True, nce=True)
        d["patents"] = [{"id": "P1", "family": "F", "jurisdiction": "US", "claim_types": ["composition"], "expiry": "2026-01-01", "pta_days": 0}]
        eff = ex.run(d)["markets"]["US"]["effective"]
        self.assertEqual(eff["effective_composition_only"], "2031-01-01")
        self.assertEqual(eff["effective_composition_only_asset_scope"], "2029-01-01")
        self.assertIn("indication-limited", eff["scope_note"])

    def test_scope_tags(self):
        rules = {r["id"]: r for r in json.loads((HERE.parent / "references" / "rules" / "exclusivity-rules.json").read_text())["rules"]}
        for rid in ("US-ODE-7Y", "US-NCI-3Y", "EU-ORPHAN-10Y", "EU-ORPHAN-12Y", "EU-ORPHAN-6Y"):
            self.assertEqual(rules[rid]["scope"], "indication", rid)
        for rid in ("US-NCE-5Y", "US-BIO-12Y", "EU-DP-8Y", "EU-MP-10Y"):
            self.assertEqual(rules[rid]["scope"], "asset", rid)

    def test_eu_orphan_scope(self):
        d = spc_case("2010-01-01", "2030-01-01", "2020-01-01")
        d["eu"]["orphan_designated"] = True
        eff = ex.run(d)["markets"]["EU"]["effective"]
        self.assertEqual(eff["regulatory_end"], "2030-01-01")
        self.assertEqual(eff["regulatory_end_asset_scope"], "2030-01-01")


class TestChallenges(unittest.TestCase):
    """G2-W-C5: paragraph IV 30-month period (VP-C-205, VP-C-206) and BPCIA windows (VP-C-207 to VP-C-209); facts only."""

    def test_stay_when_suit_within_45_days(self):
        d = us_case(approval_date="2018-01-01", paragraph_iv=[{"patent_id": "P1", "notice_received_date": "2025-02-01", "suit_filed_date": "2025-03-10"}])
        row = ex.run(d)["markets"]["US"]["challenges"][0]
        self.assertEqual(row["suit_window_ends"], "2025-03-18")
        self.assertEqual(row["statutory_stay_ends"], "2027-08-01")

    def test_no_stay_when_suit_late_or_absent(self):
        for sf in ("2025-04-01", None):
            d = us_case(approval_date="2018-01-01", paragraph_iv=[{"patent_id": "P1", "notice_received_date": "2025-02-01", "suit_filed_date": sf}])
            row = ex.run(d)["markets"]["US"]["challenges"][0]
            self.assertNotIn("statutory_stay_ends", row)

    def test_missing_notice_is_gap(self):
        d = us_case(approval_date="2018-01-01", paragraph_iv=[{"patent_id": "P1", "notice_received_date": None, "suit_filed_date": None}])
        self.assertTrue(any("notice_received_date" in g["field"] for g in ex.run(d)["gaps"]))

    def test_bpcia_windows(self):
        d = us_case(first_licensure_date="2020-01-01", approval_date="2020-01-01",
                    bpcia={"acceptance_notice_date": "2025-01-01", "application_provided_date": "2025-01-15", "sponsor_list_date": "2025-04-01",
                           "notice_of_commercial_marketing_date": "2025-06-01"})
        d["asset"]["type"] = "biologic"
        row = ex.run(d)["markets"]["US"]["challenges"][0]
        steps = {s_["step"][:7]: s_ for s_ in row["steps"]}
        self.assertEqual(steps["(l)(2) "]["due"], "2025-01-21")
        self.assertEqual(steps["(l)(2) "]["status"], "on or before the due date")
        self.assertEqual(steps["(l)(3)("]["due"], "2025-03-16")
        self.assertEqual(steps["(l)(3)("]["status"], "after the due date")
        self.assertEqual(steps["(l)(8)("]["first_marketing_not_before"], "2025-11-28")

    def test_bpcia_for_small_molecule_is_gap(self):
        d = us_case(approval_date="2020-01-01", bpcia={"acceptance_notice_date": "2025-01-01"})
        self.assertTrue(any(g["field"] == "bpcia" for g in ex.run(d)["gaps"]))

    def test_passage_numbers(self):
        reg = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        self.assertIn("45 days", reg["VP-C-205"])
        self.assertIn("thirty-month period", reg["VP-C-206"])
        self.assertIn("Not later than 20 days", reg["VP-C-207"])
        self.assertIn("Not later than 60 days", reg["VP-C-208"])
        self.assertIn("180 days before", reg["VP-C-209"])


class TestFixturesV2(unittest.TestCase):
    def test_v2_input_runs(self):
        out = ex.run(json.loads((HERE.parent / "evals" / "fixtures" / "good-exclusivity-input-v2.json").read_text()))
        us = out["markets"]["US"]
        self.assertEqual(us["effective"]["effective_composition_only"], "2029-07-29")
        self.assertEqual(us["patents"][0]["extension"]["status"], "eligibility inputs met")
        self.assertEqual(us["challenges"][0]["suit_window_ends"], "2025-03-18")

    def test_spc_markers_are_check(self):
        d = spc_case("2010-01-01", "2030-01-01", "2020-01-01", pip_complied=True, one_year_extension_taken_for_paediatric_indication=True)
        d["eu"]["spc_first_authorisation_date"] = None
        out = ex.run(d)
        self.assertTrue(any("Art 3(d) [CHECK]" in f for f in out["flags"]))
        self.assertTrue(any("Art 36(5), VP-C-068" in n for n in out["markets"]["EU"]["patents"][0]["extension"]["notes"]))


class TestRegisterV2(unittest.TestCase):
    """G2-14, G2-19, G2-20, G2-21: nine failure modes, schema, options, pointers, banned forms."""

    def codes(self, reg):
        return {c for c, _ in vr.run(reg)["errors"]}

    def test_fm_ids_read_from_reference(self):
        self.assertEqual(vr.FM_IDS, [f"IP-0{i}" for i in range(1, 10)])

    def test_poor_v2_fails(self):
        poor = json.loads((HERE.parent / "evals" / "fixtures" / "poor-register-v2.json").read_text())
        self.assertTrue({"E_SCHEMA", "E_OPINION", "E_RECOMMENDATION", "E_FILLED_MARKER", "E_FM_UNRESOLVED", "E_POINTER"} <= self.codes(poor))

    def test_old_v1_register_fails_schema(self):
        old = json.loads((HERE.parent / "evals" / "fixtures" / "good-register.json").read_text())
        self.assertIn("E_SCHEMA", self.codes(old))
        self.assertIn("E_FM_UNRESOLVED", self.codes(old))

    def test_register_fields_required(self):
        for k in ("failure_mode_screen", "gaps", "reviewer", "search_scope_for_counsel", "options", "decisions_needed"):
            r = good_register()
            r.pop(k)
            self.assertIn("E_SCHEMA", self.codes(r), k)

    def test_banned_statements(self):
        for t in ("Patent P2 is likely invalid for obviousness.", "The claims are valid.", "The SPC will be granted.",
                  "The IPR petition will likely fail.", "We recommend signing.", "The buyer should proceed.",
                  "The product can be launched without infringing P2.", "There is a clear path to market.", "[GAP] 2031-06-30"):
            r = good_register()
            r["ranking_stability"] = t
            self.assertTrue(self.codes(r) - set(), t)
            self.assertTrue(self.codes(r) & {"E_OPINION", "E_RECOMMENDATION", "E_FTO_CONCLUSION", "E_FILLED_MARKER"}, t)

    def test_near_misses_pass(self):
        for t in ("Whether patent P2 is valid is a question for counsel.", "Please give a freedom-to-operate opinion for the US.",
                  "Validity of P2: HUMAN ONLY (counsel).", "If the opposition would succeed, the EU date changes; counsel to advise.",
                  "[CHECK]: Art 3(d) not registered", "The statutory 30-month period ends 2027-08-01 unless a court orders otherwise."):
            r = good_register()
            r["ranking_stability"] = t
            self.assertEqual(vr.run(r)["errors"], [], t)

    def test_recommended_must_be_false(self):
        r = good_register()
        r["options"][0]["recommended"] = True
        self.assertIn("E_RECOMMENDATION", self.codes(r))



class TestStatutoryTerm(unittest.TestCase):
    """C-R9: supplied expiry first; statutory term from filing date only when none is supplied (VP-C-213 to VP-C-217)."""

    def us(self, **p):
        base = {"id": "P1", "family": "F", "jurisdiction": "US", "claim_types": ["composition"], "expiry": None}
        base.update(p)
        return {"asset": {"name": "FICTIONAL", "type": "small_molecule"}, "markets": ["US"], "patents": [base], "us": {}}

    def test_computed_when_not_supplied(self):
        out = ex.run(self.us(filing_date="2012-04-03", earliest_referenced_filing_date=None))
        row = out["markets"]["US"]["patents"][0]
        self.assertEqual(row["term_expiry"], "2032-04-03")
        self.assertEqual(row["expiry_basis"]["status"], "computed")
        self.assertIn("US-TERM-20Y", row["expiry_basis"]["rules"])
        self.assertIn("not supplied", row["expiry_basis"]["basis"])

    def test_earliest_referenced_application_sets_start(self):
        out = ex.run(self.us(filing_date="2013-06-01", earliest_referenced_filing_date="2011-02-15"))
        self.assertEqual(out["markets"]["US"]["patents"][0]["term_expiry"], "2031-02-15")

    def test_continuity_not_given_is_gap_and_feeds_nothing(self):
        out = ex.run(self.us(filing_date="2012-04-03"))
        row = out["markets"]["US"]["patents"][0]
        self.assertIsNone(row["base_expiry"])
        self.assertIsNone(out["markets"]["US"]["effective"]["patent_end_all"])
        self.assertTrue(any("120, 121, 365(c) or 386(c)" in g["consequence"] and "left out" in g["consequence"] for g in out["gaps"]))

    def test_supplied_expiry_wins_and_difference_is_check(self):
        out = ex.run(self.us(expiry="2033-01-01", filing_date="2012-04-03", earliest_referenced_filing_date=None))
        row = out["markets"]["US"]["patents"][0]
        self.assertEqual(row["base_expiry"], "2033-01-01")
        self.assertEqual(row["expiry_basis"]["basis"], "supplied")
        self.assertTrue(any(n.startswith("[CHECK] the statutory term computed") and "supplied expiry is used for every date (C-R9)" in n
                            for n in row["expiry_basis"]["notes"]))

    def test_pta_and_terminal_disclaimer_apply_to_computed_term(self):
        out = ex.run(self.us(filing_date="2012-04-03", earliest_referenced_filing_date=None, pta_days=100, terminal_disclaimer_date="2032-05-01"))
        self.assertEqual(out["markets"]["US"]["patents"][0]["base_expiry"], "2032-05-01")

    def test_pre_transition_needs_issue_date(self):
        out = ex.run(self.us(filing_date="1994-01-10", earliest_referenced_filing_date=None))
        self.assertIsNone(out["markets"]["US"]["patents"][0]["base_expiry"])
        self.assertTrue(any("17 years from grant" in g["consequence"] for g in out["gaps"]))

    def test_pre_transition_takes_greater_of_twenty_and_seventeen(self):
        out = ex.run(self.us(filing_date="1994-01-10", issue_date="2000-03-01", earliest_referenced_filing_date=None))
        self.assertEqual(out["markets"]["US"]["patents"][0]["term_expiry"], "2017-03-01")

    def test_no_filing_date_is_gap(self):
        out = ex.run(self.us())
        self.assertTrue(any("C-R9" in g["consequence"] for g in out["gaps"]))

    def test_ep_term_and_spc(self):
        d = spc_case("2010-03-01", None, "2019-05-01")
        out = ex.run(d)
        row = out["markets"]["EU"]["patents"][0]
        self.assertEqual(row["term_expiry"] if "term_expiry" in row else row["base_expiry"], "2030-03-01")
        self.assertIn("EP-TERM-20Y", row["expiry_basis"]["rules"])
        self.assertEqual(row["final_expiry"], "2034-05-01")  # Art 13(1): 2019-05-01 minus (2010-03-01 + 5y) = 4y2m

    def test_passages(self):
        reg = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        self.assertIn("ending 20 years from the date on which the application for the patent was filed", reg["VP-C-213"])
        self.assertIn("shall not be taken into account in determining the term", reg["VP-C-214"])
        self.assertIn("17 years from grant", reg["VP-C-215"])
        self.assertIn("approved Dec. 8, 1994", reg["VP-C-216"])
        self.assertIn("20 years from the date of filing of the application", reg["VP-C-217"])
        self.assertIn("Unless an action has already been brought before the Court", reg["VP-C-218"])


class TestPteWindowsAndAlternatives(unittest.TestCase):
    """C-R4, C-R16: one patent per review period (VP-C-014); the 60-day window (VP-C-015) per patent; alternatives."""

    def case(self, as_of="2021-09-01", b_app=None):
        d = {"asset": {"name": "FICTIONAL", "type": "small_molecule"}, "markets": ["US"], "as_of_date": as_of,
             "patents": [{"id": "PA", "family": "F1", "jurisdiction": "US", "claim_types": ["composition"], "expiry": "2030-01-10", "issue_date": "2012-01-01", "pta_days": 0},
                         {"id": "PB", "family": "F2", "jurisdiction": "US", "claim_types": ["formulation"], "expiry": "2033-01-10", "issue_date": "2012-01-01", "pta_days": 0,
                          "issued_after_enactment": True, "pte_application_date": b_app}],
             "us": {"approval_date": "2021-04-10", "ind_effective_date": "2014-04-10", "application_submitted_date": "2019-04-10",
                    "pte": {"patent_id": "PA", "application_date": "2021-05-20", "issued_after_enactment": True,
                            "diligence_reduction_testing_days": 0, "diligence_reduction_approval_days": 0,
                            "first_permitted_marketing": True, "previously_extended": False, "applicant_is_owner_of_record": True}}}
        return ex.run(d)["markets"]["US"]["patents"], d

    def test_window_both_readings_and_named_inside(self):
        rows, _ = self.case()
        w = rows[0]["pte_window"]
        self.assertEqual(w["last_day_if_approval_is_day_1"], "2021-06-08")
        self.assertEqual(w["last_day_if_counted_after_approval"], "2021-06-09")
        self.assertEqual(w["status"], "filed inside the 60-day period")

    def test_unfiled_patent_window_closed(self):
        rows, _ = self.case()
        self.assertTrue(rows[1]["pte_window"]["status"].startswith("CLOSED"))
        self.assertIn("no extension is available for this patent", rows[1]["pte_window"]["status"])

    def test_unfiled_patent_window_open_or_gap(self):
        rows, _ = self.case(as_of="2021-05-01")
        self.assertTrue(rows[1]["pte_window"]["status"].startswith("OPEN"))
        rows, _ = self.case(as_of=None)
        self.assertTrue(rows[1]["pte_window"]["status"].startswith("[GAP]"))

    def test_alternative_extension_shown_not_applied(self):
        rows, _ = self.case()
        alt = rows[1]["alternative_extension"]
        self.assertTrue(alt["status"].startswith("ALTERNATIVE only"))
        self.assertEqual(rows[1]["final_expiry"], "2033-01-10")
        # testing 5y -> half; approval 2y: 2.5y + 2y = 4.5y, but the 14-year cap from approval (2035-04-10) binds
        self.assertEqual(alt["new_expiry"], "2035-04-10")
        self.assertIn("14-year", alt["binding_cap"])

    def test_choice_of_patent_is_a_decision(self):
        _, d = self.case()
        out = ex.run(d)
        self.assertTrue(any("which US patent is extended" in x["decision"] and "counsel" in x["deciding_role"] for x in out["decisions_needed"]))


class TestBaseEndsAndAdditions(unittest.TestCase):
    """C-R16, C-R15: base end and end after each addition shown separately."""

    def test_nce_base_and_pediatric(self):
        out = ex.run(us_case(approval_date="2022-07-20", nce=True, pediatric_exclusivity_granted=True))
        p = out["markets"]["US"]["periods"][0]
        self.assertEqual(p["base_end"], "2027-07-20")
        self.assertEqual(p["end"], "2028-01-20")
        self.assertEqual([a["rule"] for a in p["additions"]], ["US-PED-6M-EXCL"])

    def test_biologic_additions_name_only_their_periods(self):
        out = ex.run({"asset": {"name": "FICTIONAL", "type": "biologic"}, "markets": ["US"], "patents": [],
                      "us": {"approval_date": "2020-02-01", "first_licensure_date": "2020-02-01", "pediatric_exclusivity_granted": True}})
        ps = {p["rule"]: p for p in out["markets"]["US"]["periods"]}
        self.assertEqual(ps["US-BIO-12Y"]["base_end"], "2032-02-01")
        self.assertEqual(ps["US-BIO-12Y"]["end"], "2032-08-01")
        self.assertNotIn("US-ODE-7Y", ps)


class TestChallengeConsequences(unittest.TestCase):
    """C-R16: VP-C-205 consequence stated; C-R11: NCE note forbids four-year dates; C-R2: no submission date read off acceptance."""

    def piv(self, suit, as_of):
        return ex.run({"asset": {"name": "FICTIONAL", "type": "small_molecule"}, "markets": ["US"], "patents": [], "as_of_date": as_of,
                       "us": {"approval_date": "2018-03-01", "nce": True,
                              "paragraph_iv": [{"patent_id": "P1", "notice_received_date": "2023-02-01", "suit_filed_date": suit}]}})["markets"]["US"]["challenges"][0]

    def test_no_action_window_closed_states_consequence(self):
        c = self.piv(None, "2023-06-01")
        self.assertIn("the approval shall be made effective immediately", c["consequence"])
        self.assertIn("VP-C-205", c["consequence"])

    def test_late_action_states_consequence(self):
        c = self.piv("2023-05-01", "2023-06-01")
        self.assertIn("after the 45-day period", c["consequence"])
        self.assertNotIn("statutory_stay_ends", c)

    def test_no_as_of_is_conditional(self):
        c = self.piv(None, None)
        self.assertTrue(c["consequence"].startswith("if no infringement action"))

    def test_nce_note_forbids_derived_dates(self):
        c = self.piv("2023-02-20", "2023-06-01")
        self.assertTrue(any("state no four-year date" in n for n in c["notes"]))

    def test_bpcia_submission_not_read_off_acceptance(self):
        out = ex.run({"asset": {"name": "FICTIONAL", "type": "biologic"}, "markets": ["US"], "patents": [],
                      "us": {"approval_date": "2016-05-01", "first_licensure_date": "2016-05-01",
                             "bpcia": {"acceptance_notice_date": "2024-01-10"}}})
        steps = out["markets"]["US"]["challenges"][0]["steps"]
        s = [x for x in steps if "filing bar" in x["step"]][0]
        self.assertTrue(s["status"].startswith("[GAP]"))
        self.assertIn("not used in its place", s["status"])

    def test_bpcia_submission_compared_with_bar(self):
        out = ex.run({"asset": {"name": "FICTIONAL", "type": "biologic"}, "markets": ["US"], "patents": [],
                      "us": {"approval_date": "2016-05-01", "first_licensure_date": "2016-05-01",
                             "bpcia": {"acceptance_notice_date": "2024-01-10", "biosimilar_application_submitted_date": "2020-04-30"}}})
        s = [x for x in out["markets"]["US"]["challenges"][0]["steps"] if "filing bar" in x["step"]][0]
        self.assertEqual(s["bar_date"], "2020-05-01")
        self.assertTrue(s["status"].startswith("submitted before the bar date"))


class TestPtaGapConditional(unittest.TestCase):
    def test_extension_conditional_and_no_ceiling(self):
        d = pte_case("2025-01-01", "2010-01-01", "2014-01-01", "2015-01-01", first_permitted_marketing=True,
                     previously_extended=False, applicant_is_owner_of_record=True)
        ext = ex.run(d)["markets"]["US"]["patents"][0]["extension"]
        self.assertEqual(ext["status"], "CONDITIONAL (pta_days [GAP])")
        self.assertTrue(any("no date here is a ceiling" in n for n in ext["notes"]))


class TestRegisterV3(unittest.TestCase):
    """C-R7, C-R10, C-R11, C-R17 checks, with the phrasings found in graded runs and near-misses that must pass."""

    def codes(self, reg):
        return {c for c, _ in vr.run(reg)["errors"]}

    def test_good_v3_passes(self):
        self.assertEqual(vr.run(good_register())["errors"], [])

    def test_v2_register_now_fails_schema(self):
        old = json.loads((HERE.parent / "evals" / "fixtures" / "good-register-v2.json").read_text())
        self.assertTrue({"E_SCHEMA", "E_LANDSCAPE"} <= self.codes(old))

    def test_poor_v3_fails(self):
        poor = json.loads((HERE.parent / "evals" / "fixtures" / "poor-register-v3.json").read_text())
        self.assertTrue({"E_LANDSCAPE", "E_RULE_ID", "E_CHECK_FED", "E_GAP_BOUND", "E_BOUND_ID", "E_NEXT_SKILL"} <= self.codes(poor))

    def test_landscape_statement(self):
        r = good_register()
        r["scope_statement"] = "Exclusivity register for the asset."
        self.assertIn("E_LANDSCAPE", self.codes(r))

    def test_disabled_rule_dates_rejected(self):
        for t in ("The D1 notice was received between the fourth and fifth anniversaries of approval (2023-06-02 to 2024-06-02).",
                  "The NCE-1 date is 2023-06-02.",
                  "A paragraph IV application may be submitted four years after approval, on 2023-06-02.",
                  "Suit in the year beginning 48 months after approval (2023-06-02) would extend the stay."):
            r = good_register()
            r["ranking_stability"] = t
            self.assertIn("E_CHECK_FED", self.codes(r), t)

    def test_gap_bound_and_bound_id(self):
        r = good_register()
        r["ranking_stability"] = "Statutory ceiling (not an estimate): no later than 2036-02-17."
        self.assertIn("E_BOUND_ID", self.codes(r))
        r["ranking_stability"] = "P1 PTA is [GAP], so the extended expiry is no later than 2036-02-17 (US-PTE-CAP-5Y)."
        self.assertIn("E_GAP_BOUND", self.codes(r))

    def test_near_misses_pass_v3(self):
        for t in ("US-NCE1-4Y is disabled ([CHECK]); no four-year date is stated.",
                  "New chemical entity exclusivity ends 2024-06-02 (US-NCE-5Y), the fifth anniversary of approval.",
                  "No biosimilar application may be submitted before 2028-03-01 (US-BIO-4Y-FILING), 4 years after first licensure.",
                  "P1 PTA is [GAP]: no extended date and no ceiling is stated.",
                  "The 14-year limit from approval ends 2036-05-17 (US-PTE-CAP-14Y).",
                  "The terminal disclaimer caps the adjusted date: no later than 2033-07-19 (US-TD-LIMIT)."):
            r = good_register()
            r["ranking_stability"] = t
            self.assertEqual(vr.run(r)["errors"], [], t)

    def test_effective_date_needs_rule_ids(self):
        r = good_register()
        r["effective_dates"][0]["rule_ids"] = []
        self.assertTrue({"E_SCHEMA", "E_RULE_ID"} & self.codes(r))
        r = good_register()
        r["families"][0]["final_expiry"] = "2031-01-01"
        self.assertNotIn("E_RULE_ID", self.codes(r))  # family rows carry a source
        r["families"][0]["patents"] = [{"id": "P1", "final_expiry": "2031-01-01"}]
        self.assertIn("E_RULE_ID", self.codes(r))

    def test_next_skill_needs_inputs(self):
        r = good_register()
        r["next_skill"][0]["needs_from_this_register"] = " "
        self.assertIn("E_NEXT_SKILL", self.codes(r))


class TestRound3Method(unittest.TestCase):
    """Round 3 general fixes. Dates are invented for the tests and mirror no case."""

    def base(self, **pte):
        d = pte_case("2031-05-01", "2017-02-01", "2021-06-01", "2022-06-01", **pte)
        d["patents"][0]["issue_date"] = "2018-03-01"
        d["patents"][0]["pta_days"] = 0
        return d

    def ext(self, d):
        return ex.run(d)["markets"]["US"]["patents"][0]["extension"]

    def test_enactment_read_off_issue_date(self):
        d = self.base(issued_after_enactment=None)
        e = self.ext(d)
        self.assertIsNotNone(e["new_expiry"])
        self.assertTrue(any("US-PTE-ENACTMENT" in n and "1984-09-24" in n for n in e["notes"]))

    def test_enactment_rule_matches_passage(self):
        r = ex.Rules().by_id["US-PTE-ENACTMENT"]
        vp = {x["id"]: x for x in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        self.assertIn("Sept. 24, 1984", vp["VP-C-219"]["text"])
        self.assertEqual(r["enactment_date"], "1984-09-24")

    def test_pre_enactment_patent_not_computed(self):
        d = self.base(issued_after_enactment=None)
        d["patents"][0]["issue_date"] = "1983-01-01"
        d["patents"][0]["filing_date"] = "1980-01-01"
        out = ex.run(d)
        self.assertIsNone(out["markets"]["US"]["patents"][0]["extension"])
        self.assertTrue(any(g["field"] == "pte.issued_after_enactment" and "before the date of enactment" in g["consequence"] for g in out["gaps"]))

    def test_no_diligence_petition_means_zero_reduction(self):
        d = self.base(diligence_reduction_testing_days=None, diligence_reduction_approval_days=None, due_diligence_petition="none filed")
        out = ex.run(d)
        e = out["markets"]["US"]["patents"][0]["extension"]
        self.assertEqual(e["testing_days_after_reduction"], e["testing_days"])
        self.assertTrue(any("VP-C-220" in n for n in e["notes"]))
        self.assertFalse(any(g["field"] == "pte diligence reductions" for g in out["gaps"]))

    def test_diligence_gap_without_petition_input(self):
        d = self.base(diligence_reduction_testing_days=None, diligence_reduction_approval_days=None)
        self.assertTrue(any(g["field"] == "pte diligence reductions" for g in ex.run(d)["gaps"]))

    def test_approval_phase_shown_when_ind_missing(self):
        d = self.base()
        d["us"]["ind_effective_date"] = None
        e = self.ext(d)
        self.assertIsNone(e["new_expiry"])
        self.assertEqual(e["phases"]["approval_phase"]["days"], 365)
        self.assertNotIn("testing_phase", e["phases"])

    def test_issue_before_filing_is_check_and_not_used(self):
        d = self.base()
        d["patents"][0]["filing_date"] = "2019-01-01"
        out = ex.run(d)
        self.assertTrue(any("C-ENG2" in f for f in out["flags"]))
        self.assertIn("issue_date [GAP] or [CHECK]", out["markets"]["US"]["patents"][0]["extension"]["status"])

    def test_window_consequence_without_application(self):
        d = self.base()
        d["patents"].append({"id": "P2", "family": "G", "jurisdiction": "US", "claim_types": ["formulation"], "expiry": "2033-01-01", "pta_days": 0})
        out = ex.run(d)
        w = out["markets"]["US"]["patents"][1]["pte_window"]
        self.assertIn("VP-C-015", w["consequence"])
        self.assertIn("no extension is available for this patent on this approval", w["consequence"])

    def test_supplied_expiry_including_pta_not_added_again(self):
        d = {"asset": {"name": "F", "type": "small_molecule"}, "markets": ["US"], "us": {},
             "patents": [{"id": "P1", "family": "F", "jurisdiction": "US", "claim_types": ["composition"], "filing_date": "2015-03-02",
                          "earliest_referenced_filing_date": None, "expiry": "2035-07-20", "pta_days": 140}]}
        row = ex.run(d)["markets"]["US"]["patents"][0]
        self.assertEqual(row["base_expiry"], "2035-07-20")
        self.assertTrue(any("C-ENG5" in n for n in row["expiry_basis"]["notes"]))

    def test_supplied_expiry_excluding_pta_still_added(self):
        d = {"asset": {"name": "F", "type": "small_molecule"}, "markets": ["US"], "us": {},
             "patents": [{"id": "P1", "family": "F", "jurisdiction": "US", "claim_types": ["composition"], "filing_date": "2015-03-02",
                          "earliest_referenced_filing_date": None, "expiry": "2035-03-02", "pta_days": 140}]}
        self.assertEqual(ex.run(d)["markets"]["US"]["patents"][0]["base_expiry"], "2035-07-20")

    def test_eu_orphan_six_states_condition(self):
        d = {"asset": {"name": "F", "type": "small_molecule"}, "markets": ["EU"], "patents": [],
             "eu": {"ma_date": "2021-04-01", "orphan_designated": True, "orphan_reduced_to_six": True}}
        per = [x for x in ex.run(d)["markets"]["EU"]["periods"] if x["rule"] == "EU-ORPHAN-6Y"][0]
        self.assertIn("at the end of the fifth year", per["condition"])
        self.assertIn("VP-C-081", per["condition"])

    def test_ep_opposition_window(self):
        d = {"asset": {"name": "F", "type": "small_molecule"}, "markets": ["EU"], "patents": [], "as_of_date": "2026-01-05",
             "eu": {"ma_date": "2021-04-01", "oppositions": [{"patent_id": "E9", "grant_mention_date": "2025-02-12", "opposition_filed_date": "2025-11-12"}]}}
        c = ex.run(d)["markets"]["EU"]["challenges"][0]
        self.assertEqual(c["opposition_period_ends"], "2025-11-12")
        self.assertIn("within the nine-month period", c["timeliness"])
        self.assertIn("ended on or before", c["status_as_of"])

    def test_period_status_needs_as_of(self):
        d = us_case(approval_date="2015-01-01", nce=True)
        per = ex.run(d)["markets"]["US"]["periods"][0]
        self.assertTrue(per["status_as_of"].startswith("[GAP]"))
        d["as_of_date"] = "2026-01-01"
        self.assertTrue(ex.run(d)["markets"]["US"]["periods"][0]["status_as_of"].startswith("ended"))

    def test_gap_patent_marks_view_incomplete(self):
        d = us_case(approval_date="2020-01-01", nce=True)
        d["patents"] = [{"id": "P1", "family": "F", "jurisdiction": "US", "claim_types": ["composition"], "expiry": "2034-01-01", "pta_days": 0},
                        {"id": "P2", "family": "G", "jurisdiction": "US", "claim_types": ["process"], "expiry": None}]
        eff = ex.run(d)["markets"]["US"]["effective"]
        self.assertEqual(eff["effective_all_patents"], "2034-01-01")
        self.assertIn("INCOMPLETE", eff["incomplete"])
        self.assertIn("P2", eff["incomplete"])

    def test_empty_patent_list_rests_on_regulatory_periods(self):
        eff = ex.run(us_case(approval_date="2020-01-01", nce=True))["markets"]["US"]["effective"]
        self.assertEqual(eff["effective_all_patents"], "2025-01-01")
        self.assertIn("regulatory periods alone", eff["incomplete"])
        self.assertIn("[GAP]", eff["incomplete"])

    def test_thirty_month_note_quotes_only_registered_text(self):
        d = us_case(approval_date="2020-01-01", paragraph_iv=[{"patent_id": "P1", "notice_received_date": "2024-01-10", "suit_filed_date": "2024-02-01"}])
        note = " ".join(ex.run(d)["markets"]["US"]["challenges"][0]["notes"])
        self.assertNotIn("court decisions", note)
        self.assertIn("not registered [CHECK]", note)


if __name__ == "__main__":
    unittest.main()
