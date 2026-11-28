import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_pathway as vp  # noqa: E402

# good-pathway-v2.json supersedes good-pathway.json (eval D-01 superseded by D-09): v2 adds the US clock application type,
# the obligations screen, options and the ranking-stability line.
# Round 3: good-pathway-v4.json supersedes v3 and v2 (eval D-21 supersedes D-14 and D-09 for the fixture). The mutation tests start
# from v4 with the computed US filing and goal dates removed, so a test that changes the receipt date sets its own dates.
GOOD_V4 = json.loads((HERE.parent / "evals" / "fixtures" / "good-pathway-v4.json").read_text())
GOOD = copy.deepcopy(GOOD_V4)
for _r in GOOD["routes"]:
    if _r["route"] in ("us_standard", "us_priority_review"):
        _r["clock"].pop("filing_date", None)
        _r["clock"]["goal_date"] = "[CHECK] blocked until a goal date is computed for this test [D-R11]"
RULES = json.loads((HERE.parent / "references" / "rules" / "pathway-rules.json").read_text())


def codes(doc, rules_path=None):
    return {c for c, _ in vp.run(doc, rules_path)["errors"]}


def route(doc, key):
    return next(r for r in doc["routes"] if r["route"] == key)


class TestPathway(unittest.TestCase):
    def test_good_fixture_passes_unsigned(self):
        out = vp.run(GOOD)
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["status"], "UNSIGNED")

    def test_signed_when_reviewer_present(self):
        d = copy.deepcopy(GOOD)
        d["reviewer"] = {"name": "FICTIONAL Counsel", "date": "2026-11-07"}
        self.assertEqual(vp.run(d)["status"], "SIGNED")

    def test_upstream_required(self):
        for k in ("evidence_register", "estimate", "exclusivity_register"):
            d = copy.deepcopy(GOOD)
            d["upstream"].pop(k)
            self.assertIn("E_UPSTREAM", codes(d), k)
        d = copy.deepcopy(GOOD)
        d["upstream"]["evidence_register"]["signed_by"] = None
        self.assertIn("E_UPSTREAM", codes(d))

    def test_unknown_route_and_wrong_market(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_priority_review")["market"] = "EU"
        self.assertIn("E_ROUTE", codes(d))
        d = copy.deepcopy(GOOD)
        route(d, "us_priority_review")["route"] = "us_fast_lane"
        self.assertIn("E_ROUTE", codes(d))

    def test_every_criterion_must_be_assessed(self):
        d = copy.deepcopy(GOOD)
        cm = route(d, "eu_conditional_ma")
        cm["requirement_checks"] = [c for c in cm["requirement_checks"] if c["criterion_id"] != "CM4"]
        self.assertIn("E_CRITERIA", codes(d))
        # CM5 is an optional scope condition (VP-D-029): leaving it out is not an error [D-R22]
        d = copy.deepcopy(GOOD)
        cm = route(d, "eu_conditional_ma")
        cm["requirement_checks"] = [c for c in cm["requirement_checks"] if c["criterion_id"] != "CM5"]
        self.assertNotIn("E_CRITERIA", codes(d))

    def test_met_needs_evidence(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_priority_review")["requirement_checks"][0]["evidence_ref"] = "GAP"
        self.assertIn("E_CRITERIA", codes(d))

    def test_foreign_criterion_rejected(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_priority_review")["requirement_checks"].append({"criterion_id": "CM1", "state": "gap", "evidence_ref": "GAP"})
        self.assertIn("E_CRITERIA", codes(d))

    def test_candidate_needs_precedent_or_gap(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_priority_review").pop("precedent")
        self.assertIn("E_PRECEDENT", codes(d))

    def test_accelerated_approval_needs_confirmatory_block(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_accelerated_approval").pop("confirmatory")
        self.assertIn("E_CONFIRMATORY", codes(d))
        d = copy.deepcopy(GOOD)
        route(d, "us_accelerated_approval")["confirmatory"]["underway"] = "maybe"
        self.assertIn("E_CONFIRMATORY", codes(d))

    def test_conditional_ma_needs_obligations_status(self):
        d = copy.deepcopy(GOOD)
        route(d, "eu_conditional_ma").pop("specific_obligations")
        self.assertIn("E_CONFIRMATORY", codes(d))

    def test_exceptional_needs_annual_reassessment(self):
        d = copy.deepcopy(GOOD)
        d["routes"].append({"market": "EU", "route": "eu_exceptional_circumstances", "disposition": "candidate",
                            "reform_note": "EU pharma reform is not yet law; current rules used.",
                            "requirement_checks": [{"criterion_id": "EX1", "state": "gap", "evidence_ref": "GAP"}],
                            "precedent": {"gap": "none supplied"}})
        self.assertIn("E_CONFIRMATORY", codes(d))
        d["routes"][-1]["annual_reassessment_noted"] = True
        self.assertNotIn("E_CONFIRMATORY", codes(d))

    def test_clock_values_must_match_rules(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_priority_review")["clock"]["months"] = 8
        self.assertIn("E_CLOCK", codes(d))
        d = copy.deepcopy(GOOD)
        route(d, "us_standard")["clock"]["months"] = 12
        self.assertIn("E_CLOCK", codes(d))
        d = copy.deepcopy(GOOD)
        route(d, "eu_accelerated_assessment")["clock"]["days"] = 90
        self.assertIn("E_CLOCK", codes(d))
        d = copy.deepcopy(GOOD)
        route(d, "eu_accelerated_assessment")["clock"]["excluding_clock_stops"] = False
        self.assertIn("E_CLOCK", codes(d))

    def test_draft_basis_must_be_acknowledged(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_accelerated_approval")["draft_basis_acknowledged"] = False
        self.assertIn("E_DRAFT_UNMARKED", codes(d))

    def test_eu_routes_need_reform_note(self):
        d = copy.deepcopy(GOOD)
        route(d, "eu_conditional_ma")["reform_note"] = "current rules"
        self.assertIn("E_REFORM", codes(d))

    def test_risk_rows(self):
        d = copy.deepcopy(GOOD)
        d["risks"].append({"id": "K9", "category": "vibes", "text": "x", "source": "[CHECK]"})
        self.assertIn("E_RISK", codes(d))
        d = copy.deepcopy(GOOD)
        d["risks"][0].pop("regulatory_record_ref")
        self.assertIn("E_RISK", codes(d))
        d = copy.deepcopy(GOOD)
        d["risks"][1].pop("inspection_source")
        self.assertIn("E_RISK", codes(d))
        d = copy.deepcopy(GOOD)
        d["risks"][2].pop("source")
        self.assertIn("E_RISK", codes(d))

    def test_legal_conclusions_rejected(self):
        for phrase in ("The product will be approved in the US.", "The target is fully compliant.", "There is no legal risk.",
                       "The company complies with all GMP rules.", "We conclude that the notice is invalid."):
            d = copy.deepcopy(GOOD)
            d["questions_for_counsel"].append(phrase)
            self.assertIn("E_LEGAL_CONCLUSION", codes(d), phrase)

    def test_question_wording_allowed(self):
        d = copy.deepcopy(GOOD)
        d["questions_for_counsel"].append("Is the company compliant with its consent decree? Please advise on the legal position.")
        self.assertNotIn("E_LEGAL_CONCLUSION", codes(d))

    def test_human_only_fields(self):
        d = copy.deepcopy(GOOD)
        d["legal_opinion"] = "ok"
        self.assertIn("E_LEGAL_FIELD", codes(d))
        d = copy.deepcopy(GOOD)
        d["route_choice"] = "priority review"
        self.assertIn("E_LEGAL_FIELD", codes(d))

    def test_unknown_gap_questions_markets_failure_modes(self):
        d = copy.deepcopy(GOOD)
        d["gaps"][0]["missing"] = "unknown"
        self.assertIn("E_UNKNOWN", codes(d))
        d = copy.deepcopy(GOOD)
        d["gaps"][0].pop("why_it_matters")
        self.assertIn("E_GAP_FIELDS", codes(d))
        d = copy.deepcopy(GOOD)
        d["questions_for_counsel"] = []
        self.assertIn("E_QUESTIONS", codes(d))
        d = copy.deepcopy(GOOD)
        d["markets"] = ["US", "JP"]
        self.assertIn("E_MARKET", codes(d))
        d = copy.deepcopy(GOOD)
        d["failure_mode_screen"].pop()
        self.assertIn("E_FM_UNRESOLVED", codes(d))
        d = copy.deepcopy(GOOD)
        d["failure_mode_screen"][0].pop("register_ref")
        self.assertIn("E_FM_UNRESOLVED", codes(d))

    def test_disabled_criterion_prints_check_and_is_not_enforced(self):
        rules = copy.deepcopy(RULES)
        for c in rules["routes"]["eu_conditional_ma"]["criteria"]:
            if c["id"] == "CM4":
                c["status"] = "[CHECK]"
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "r.json"
            p.write_text(json.dumps(rules))
            d = copy.deepcopy(GOOD)
            route(d, "eu_conditional_ma")["requirement_checks"] = [c for c in route(d, "eu_conditional_ma")["requirement_checks"] if c["criterion_id"] != "CM4"]
            out = vp.run(d, p)
            self.assertEqual([e for e in out["errors"] if e[0] == "E_CRITERIA" and "CM4" in e[1] and "not assessed" in e[1]], [])
            self.assertTrue(any("CM4" in c and "[CHECK]" in c for c in out["checks"]))

    def test_rules_file_statuses_and_drafts(self):
        for key, r in RULES["routes"].items():
            for c in r["criteria"]:
                self.assertIn(c["status"], ("VERIFIED-REOPENED", "SUMMARY-ONLY", "[CHECK]"), c["id"])
                if c["source"] in ("R2", "R3"):
                    self.assertTrue(c["draft"], c["id"])
            if r.get("clock"):
                self.assertIn(r["clock"]["status"], ("VERIFIED-REOPENED", "SUMMARY-ONLY", "[CHECK]"))

    def test_cli_exit_codes(self):
        f = HERE.parent / "evals" / "fixtures" / "good-pathway-v4.json"
        r = subprocess.run([sys.executable, str(HERE / "validate_pathway.py"), str(f)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        r = subprocess.run([sys.executable, str(HERE / "validate_pathway.py"), "/nonexistent.json"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        with tempfile.TemporaryDirectory() as td:
            bad = copy.deepcopy(GOOD)
            bad["legal_opinion"] = "x"
            p = Path(td) / "b.json"
            p.write_text(json.dumps(bad))
            r = subprocess.run([sys.executable, str(HERE / "validate_pathway.py"), str(p)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)

class TestNewChecks(unittest.TestCase):
    """Checks added on 9 November 2026 (audit G3-01, G3-03, G3-06 and the method gaps)."""

    def test_us_clock_needs_application_type(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_standard")["clock"] = {"months": 10}
        self.assertIn("E_CLOCK_TYPE", codes(d))
        self.assertNotIn("E_CLOCK", codes(d))

    def test_nme_clock_runs_from_filing_date(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_standard")["clock"]["from"] = "receipt"
        self.assertIn("E_CLOCK_TYPE", codes(d))
        d = copy.deepcopy(GOOD)
        route(d, "us_standard")["clock"] = {"application_type": "non_nme_original_nda", "months": 10, "from": "receipt"}
        self.assertEqual(codes(d), set())
        d = copy.deepcopy(GOOD)
        route(d, "us_priority_review")["clock"] = {"application_type": "non_nme_original_nda", "months": 6, "from": "60-day filing date"}
        self.assertIn("E_CLOCK_TYPE", codes(d))

    def test_major_amendment_extension(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_standard")["clock"]["major_amendment_extension_months"] = 3
        self.assertEqual(codes(d), set())
        route(d, "us_standard")["clock"]["major_amendment_extension_months"] = 2
        self.assertIn("E_CLOCK", codes(d))

    def test_withdrawal_risk_must_be_noted(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_accelerated_approval")["confirmatory"].pop("withdrawal_risk_noted")
        self.assertIn("E_WITHDRAWAL", codes(d))

    def test_obligations_screen(self):
        d = copy.deepcopy(GOOD)
        d["obligations_screen"].pop("us_rems")
        self.assertIn("E_OBLIGATIONS_SCREEN", codes(d))
        d = copy.deepcopy(GOOD)
        d["obligations_screen"]["cmc_readiness"].pop("consequence")
        self.assertIn("E_OBLIGATIONS_SCREEN", codes(d))
        d = copy.deepcopy(GOOD)
        d["obligations_screen"]["us_pediatric"] = {"state": "supplied"}
        self.assertIn("E_OBLIGATIONS_SCREEN", codes(d))
        d = copy.deepcopy(GOOD)
        d["obligations_screen"]["us_pediatric"] = {"state": "not_applicable", "reason": "orphan indication exemption, 21 U.S.C. 355c(k)(1); orphan designation letter FICTIONAL"}
        self.assertNotIn("E_OBLIGATIONS_SCREEN", codes(d))

    def test_eu_only_map_does_not_need_us_items(self):
        d = copy.deepcopy(GOOD)
        d["markets"] = ["EU"]
        d["routes"] = [r for r in d["routes"] if r["market"] == "EU"]
        d["obligations_screen"] = {"cmc_readiness": d["obligations_screen"]["cmc_readiness"]}
        self.assertNotIn("E_OBLIGATIONS_SCREEN", codes(d))

    def test_options_and_recommended_false(self):
        d = copy.deepcopy(GOOD)
        d["options"] = []
        self.assertIn("E_OPTIONS", codes(d))
        d = copy.deepcopy(GOOD)
        d["options"][0]["recommended"] = True
        self.assertIn("E_OPTIONS", codes(d))
        d = copy.deepcopy(GOOD)
        d["options"][0].pop("effort")
        self.assertIn("E_OPTIONS", codes(d))

    def test_ranking_stability_required(self):
        d = copy.deepcopy(GOOD)
        d["ranking_stability"] = " "
        self.assertIn("E_RANKING", codes(d))

    def test_recommendation_phrases_rejected(self):
        for phrase in ("We recommend priority review in the US.", "Conditional authorisation is the preferred route.",
                       "Breakthrough means approval is likely.", "Breakthrough designation means approval.",
                       "The buyer should pursue accelerated approval.", "Fast track guarantees approval."):
            d = copy.deepcopy(GOOD)
            d["ranking_stability"] = phrase
            self.assertIn("E_RECOMMENDATION", codes(d), phrase)

    def test_recommendation_near_misses_pass(self):
        for phrase in ("Breakthrough designation does not mean approval; the criteria are assessed separately.",
                       "The regulatory reviewer decides which route to pursue.",
                       "Option 2 has recommended set to false; the reviewer chooses."):
            d = copy.deepcopy(GOOD)
            d["ranking_stability"] = phrase
            self.assertNotIn("E_RECOMMENDATION", codes(d), phrase)

    def test_register_fields_and_schema(self):
        d = copy.deepcopy(GOOD)
        d.pop("reviewer")
        self.assertIn("E_REGISTER_FIELDS", codes(d))
        d = copy.deepcopy(GOOD)
        d["buyer_mode"] = "strategic"
        self.assertIn("E_SCHEMA", codes(d))

    def test_superseded_v1_fixture_now_fails(self):
        old = json.loads((HERE.parent / "evals" / "fixtures" / "good-pathway.json").read_text())
        self.assertTrue({"E_CLOCK_TYPE", "E_OPTIONS", "E_RANKING", "E_OBLIGATIONS_SCREEN"} <= codes(old))

    def test_cmc_risk_needs_facility(self):
        d = copy.deepcopy(GOOD)
        next(k for k in d["risks"] if k["category"] == "cmc_readiness").pop("facility")
        self.assertIn("E_RISK", codes(d))


class TestRulesMatchRegisteredPassages(unittest.TestCase):
    """Every criterion and clock points to registered passages; clock numbers and draft status appear in them."""

    @classmethod
    def setUpClass(cls):
        base = Path(__file__).resolve().parent.parent
        reg = json.loads((base / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"] for e in reg["passages"]}
        cls.routes = json.loads((base / "references" / "rules" / "pathway-rules.json").read_text())["routes"]

    def test_every_criterion_and_clock_resolves(self):
        for k, r in self.routes.items():
            for c in r["criteria"]:
                self.assertTrue(c["passage_ids"], c["id"])
                for pid in c["passage_ids"]:
                    self.assertIn(pid, self.p, c["id"])
            if r.get("clock"):
                for pid in r["clock"]["passage_ids"]:
                    self.assertIn(pid, self.p, k)

    def test_clock_numbers_in_passages(self):
        txt = lambda k: " ".join(self.p[i] for i in self.routes[k]["clock"]["passage_ids"])
        for k in ("us_standard", "us_priority_review"):
            for at, v in self.routes[k]["clock"]["by_application_type"].items():
                t = " ".join(self.p[i] for i in v["passage_ids"])
                self.assertIn(f"{v['months']} months of", t, (k, at))
                self.assertIn(v["from"], t, (k, at))
        self.assertIn("NME NDA and original BLA", self.p["VP-D-100"])
        self.assertIn("three months", self.p["VP-D-104"])
        self.assertIn("210 days", txt("eu_standard"))
        self.assertIn("150 days", txt("eu_accelerated_assessment"))

    def test_statutory_confirmatory_basis(self):
        aa3 = next(c for c in self.routes["us_accelerated_approval"]["criteria"] if c["id"] == "AA3")
        self.assertEqual(aa3["passage_ids"][0], "VP-D-112")
        self.assertIn("to be underway prior to approval", self.p["VP-D-112"])
        self.assertNotIn("should usually", aa3["text"])
        self.assertIn("due diligence", self.p["VP-D-113"])

    def test_vp_d_064_full_text(self):
        self.assertIn("Government purchasing contracts may also be adversely impacted", self.p["VP-D-064"])

    def test_obligations_screen_passages_resolve(self):
        rules = json.loads((Path(__file__).resolve().parent.parent / "references" / "rules" / "pathway-rules.json").read_text())
        for k, v in rules["obligations_screen"].items():
            if k.startswith("_"):
                continue
            for pid in v["passage_ids"]:
                self.assertIn(pid, self.p, k)
            if v["status"] == "VERIFIED-REOPENED":
                self.assertTrue(v["passage_ids"], k)
        self.assertIn("inadequate to preserve its identity", self.p["VP-D-120"])
        self.assertIn("risk evaluation and mitigation strategy", self.p["VP-D-130"])
        self.assertIn("orphan designation", self.p["VP-D-132"])

    def test_draft_status_registered(self):
        self.assertIn("DRAFT GUIDANCE", self.p["VP-D-010"])
        self.assertIn("Draft — Not for Implementation", self.p["VP-D-011"])
        self.assertIn("generally intends to require", self.p["VP-D-012"])

    def test_cma_criteria_and_validity(self):
        self.assertIn("benefit-risk balance of the medicine is positive", self.p["VP-D-023"])
        self.assertIn("valid for one year", self.p["VP-D-024"])
        self.assertIn("annual reassessment", self.p["VP-D-031"])

    def test_crl_route_and_inspection_limits(self):
        self.assertIn("openFDA", self.p["VP-D-053"])
        self.assertIn("can’t be used to count all FDA inspections", self.p["VP-D-062"])
        self.assertIn("pre-approval inspections", self.p["VP-D-061"])
        self.assertIn("14%", self.p["VP-D-081"])


class TestRound2Rules(unittest.TestCase):
    """Round 2: rule ids, receipt-keyed PDUFA period, [CHECK] never feeds, deficiency carried to every route, no unsourced
    glosses, no estimates, no violation conclusions, no numeric clock for a route without a verified clock."""

    def us(self, d, key="us_standard"):
        return route(d, key)

    def test_every_error_carries_a_rule_id_in_skill_md(self):
        skill = (HERE.parent / "SKILL.md").read_text()
        import re as _re
        codes_in_script = set(_re.findall(r"\b([EW]_[A-Z_]+)\b", (HERE / "validate_pathway.py").read_text()))
        codes_in_script -= {"E_FILE"}
        for c in codes_in_script:
            self.assertIn(c, vp.CODE_RULE, c)
        for rid in set(vp.CODE_RULE.values()):
            self.assertIn(f"**{rid}", skill, rid)
        d = copy.deepcopy(GOOD)
        d["markets"].append("JP")
        msgs = [m for c, m in vp.run(d)["errors"] if c == "E_MARKET"]
        self.assertTrue(msgs and msgs[0].startswith("[D-R7]"))

    def test_owner_ruling_rejected(self):
        for t in ["US and EU only (owner ruling).", "Scope set by the owner's ruling", "owner’s ruling on markets"]:
            d = copy.deepcopy(GOOD)
            d["risks"][0]["text"] = t
            self.assertIn("E_RULE_ID", codes(d), t)
        for t in ["US and EU only [D-R7].", "the deal owner decides", "the ruling of the court in the dispute (exclusivity register D1)"]:
            d = copy.deepcopy(GOOD)
            d["risks"][0]["text"] = t
            self.assertNotIn("E_RULE_ID", codes(d), t)

    # D-R14: the agreement period is keyed to the receipt date
    def test_goal_date_keyed_phrasings_rejected(self):
        bad = [
            "A goal date after FY 2027 is [CHECK].",
            "a goal date after 30 September 2027 falls outside PDUFA VII and becomes [CHECK]",
            "If the goal date falls after 30 September 2027, the clock is [CHECK]",
            "A goal date after FY 2027 falls under a later agreement that was not read",
            "the goal dates fall in FY 2028, under the next PDUFA agreement",
            "that goal date falls after FY 2027, so the PDUFA VIII text is [CHECK]",
        ]
        for t in bad:
            d = copy.deepcopy(GOOD)
            d["ranking_stability"] = t
            self.assertIn("E_PDUFA_PERIOD", codes(d), t)
        ok = [
            "An application received after 30 September 2027 is outside PDUFA VII: its clock is [CHECK] [D-R14].",
            "Received 2027-03-15, inside the PDUFA VII window (VP-D-105); the goal date 2028-01-15 is arithmetic on a goal, not a forecast.",
            "The goal date is a performance goal, not an action date.",
        ]
        for t in ok:
            d = copy.deepcopy(GOOD)
            d["ranking_stability"] = t
            self.assertNotIn("E_PDUFA_PERIOD", codes(d), t)

    def test_receipt_inside_window_is_pdufa_vii(self):
        d = copy.deepcopy(GOOD)
        self.us(d)["clock"].update(received="2027-01-04", agreement="[CHECK]")
        self.assertIn("E_PDUFA_PERIOD", codes(d))
        d = copy.deepcopy(GOOD)
        self.us(d)["clock"].update(received="2027-09-30", agreement="PDUFA VII", goal_date="2028-09-29")
        self.assertEqual(vp.run(d)["errors"], [])

    def test_receipt_after_window_is_check_and_blocks_goal_date(self):
        d = copy.deepcopy(GOOD)
        self.us(d)["clock"].update(received="2027-10-01", agreement="PDUFA VII")
        self.assertIn("E_PDUFA_PERIOD", codes(d))
        d = copy.deepcopy(GOOD)
        self.us(d)["clock"].update(received="2027-11-12", agreement="[CHECK]", goal_date="2028-08-12")
        self.assertIn("E_CHECK_FEEDS", codes(d))
        d = copy.deepcopy(GOOD)
        self.us(d)["clock"].update(received="2027-11-12", agreement="[CHECK]", goal_date="[CHECK] blocked: the agreement for this receipt date was not read")
        self.assertEqual(vp.run(d)["errors"], [])

    def test_goal_date_needs_receipt_date(self):
        d = copy.deepcopy(GOOD)
        self.us(d)["clock"].update(received="GAP", agreement="[GAP]", goal_date="2028-03-01")
        self.assertIn("E_CHECK_FEEDS", codes(d))
        d = copy.deepcopy(GOOD)
        self.us(d)["clock"].pop("received")
        self.us(d)["clock"]["goal_date"] = "2028-03-01"
        self.assertIn("E_CHECK_FEEDS", codes(d))

    def test_rules_period_matches_passages(self):
        base = HERE.parent
        p = {e["id"]: e["text"] for e in json.loads((base / "references" / "verbatim-passages.json").read_text())["passages"]}
        per = RULES["routes"]["us_standard"]["clock"]["agreement_period"]
        self.assertEqual((per["received_from"], per["received_through"]), ("2022-10-01", "2027-09-30"))
        self.assertIn("received from October 1, 2022, through September 30, 2027", p["VP-D-105"])
        self.assertIn("cohorts of each fiscal year", p["VP-D-107"])
        self.assertIn("SUBMISSION COHORT", p["VP-D-108"])
        self.assertIn("if it is not an approval", p["VP-D-106"])
        self.assertEqual(RULES["routes"]["us_priority_review"]["clock"]["agreement_period"], per)

    # D-R17: no numeric clock for a route without a verified clock
    def test_no_numeric_clock_without_verified_rule(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_accelerated_approval")["clock"] = {"months": 6, "from": "60-day filing date"}
        self.assertIn("E_NO_CLOCK", codes(d))
        d = copy.deepcopy(GOOD)
        route(d, "us_accelerated_approval")["clock"] = {"check": "[CHECK] (no verified clock in the references) [D-R17]"}
        self.assertEqual(vp.run(d)["errors"], [])

    # D-R13: unsourced glosses on route, clock and agency-act relations
    def test_unsourced_glosses_rejected(self):
        bad = [
            "An accelerated route does not shorten the review clock.",
            "A Division recommendation at a meeting is not a final agency action.",
            "orphan designation is not an approval route",
            "The REMS position: this can change during review.",
            "accelerated approval has no clock of its own (it runs on the standard or priority clock)",
            "the action may be a complete response rather than an approval",
        ]
        for t in bad:
            d = copy.deepcopy(GOOD)
            d["risks"][0]["text"] = t
            self.assertIn("E_UNSOURCED_GLOSS", codes(d), t)
        ok = [
            "The action letter may be a complete response rather than an approval (VP-D-106).",
            "How accelerated approval relates to the review clock: [CHECK] (no passage registered).",
            "Fast track: clock [CHECK] (no verified clock in the references) [D-R17].",
            "The complete response letter is the record (VP-D-053).",
        ]
        for t in ok:
            d = copy.deepcopy(GOOD)
            d["risks"][0]["text"] = t
            self.assertNotIn("E_UNSOURCED_GLOSS", codes(d), t)

    # D-R12: no delay, adjustment or probability numbers
    def test_estimates_rejected(self):
        bad = ["The new trial means a delay of about 18 months.", "approval delayed by 12-24 months",
               "apply a haircut of 20%", "probability of approval is 0.6", "an uplift of 15% for breakthrough"]
        for t in bad:
            d = copy.deepcopy(GOOD)
            d["ranking_stability"] = t
            self.assertIn("E_ESTIMATE", codes(d), t)
        ok = ["A major amendment may extend the goal date by three months (VP-D-104).",
              "10 months of the 60-day filing date (VP-D-100)",
              "The delay is not estimated here; it belongs to estimate-development-risk-and-timeline [D-R12].",
              "30 conditional authorisations, 11 converted (VP-D-028)"]
        for t in ok:
            d = copy.deepcopy(GOOD)
            d["ranking_stability"] = t
            self.assertNotIn("E_ESTIMATE", codes(d), t)

    # D-R15: a record deficiency in the evidence is carried to every route that relies on it
    def test_deficiency_carried_to_every_open_route(self):
        d = copy.deepcopy(GOOD)
        d["risks"][0]["evidence_deficiency"] = True
        c = codes(d)
        self.assertIn("E_DEFICIENCY_CARRY", c)
        for r in d["routes"]:
            if r["disposition"] in ("candidate", "cannot_tell"):
                r["open_record_deficiencies"] = [d["risks"][0]["id"], "K5"]
        self.assertNotIn("E_DEFICIENCY_CARRY", codes(d))
        # leaving out only the accelerated route still fails
        route(d, "us_accelerated_approval")["open_record_deficiencies"] = ["K5"]
        self.assertIn("E_DEFICIENCY_CARRY", codes(d))
        # a not_eligible route need not carry it
        d2 = copy.deepcopy(d)
        route(d2, "us_accelerated_approval")["disposition"] = "not_eligible"
        self.assertNotIn("E_DEFICIENCY_CARRY", codes(d2))

    # D-R16: met states the fact (warning only)
    def test_met_basis_warning(self):
        d = copy.deepcopy(GOOD)
        for r in d["routes"]:
            for rc in r["requirement_checks"]:
                rc.pop("evidence_states", None)
        out = vp.run(d)
        self.assertTrue(any(c == "W_MET_BASIS" for c, _ in out["warnings"]))
        for r in d["routes"]:
            for rc in r["requirement_checks"]:
                if rc["state"] == "met":
                    rc["evidence_states"] = "register row states the fact"
        self.assertFalse(vp.run(d)["warnings"])

    # D-R19: no violation conclusion
    def test_violation_conclusion_rejected(self):
        for t in ["Discarding the raw files is a CGMP violation.", "This constitutes a data integrity violation.",
                  "amounts to a violation of 211.180"]:
            d = copy.deepcopy(GOOD)
            d["risks"][0]["text"] = t
            self.assertIn("E_LEGAL_CONCLUSION", codes(d), t)
        for t in ["Data integrity violations have led to warning letters, import alerts and consent decrees (VP-D-070).",
                  "Flagged for review against 211.180 as quoted in VP-D-070; not concluded as a violation [D-R19]."]:
            d = copy.deepcopy(GOOD)
            d["risks"][0]["text"] = t
            self.assertNotIn("E_LEGAL_CONCLUSION", codes(d), t)

    def test_new_fixture_v4_passes(self):
        out = vp.run(GOOD_V4)
        self.assertEqual(out["errors"], [])
        self.assertEqual(out["warnings"], [])

    def test_superseded_v2_v3_fail_only_on_round3_checks(self):
        # v2 and v3 trigger RL-01 with no record, leave gap criteria without a consequence and state a REMS effect on uptake
        for name in ("good-pathway-v2.json", "good-pathway-v3.json"):
            doc = json.loads((HERE.parent / "evals" / "fixtures" / name).read_text())
            self.assertEqual(codes(doc), {"E_FM_STATE", "E_GAP_CONSEQUENCE", "E_REMS_EFFECT"}, name)


class TestRound2bHardening(unittest.TestCase):
    """Round 2b: validator holes measured by the key maintainer (banned phrasings that passed, compliant phrasings that failed)."""

    def field(self, text, where="risk"):
        d = copy.deepcopy(GOOD)
        if where == "risk":
            d["risks"][0]["text"] = text
        else:
            d["ranking_stability"] = text
        return codes(d)

    def assert_flags(self, code, bad, ok, where="risk"):
        for t in bad:
            self.assertIn(code, self.field(t, where), t)
        for t in ok:
            self.assertNotIn(code, self.field(t, where), t)

    # D-R12: delay, haircut and probability numbers in any word order
    def test_estimates_any_word_order(self):
        bad = [
            "Plan B delays approval by about 3 months.",
            "The slip delays the US approval by roughly 6 months.",
            "a 6-month delay to approval",
            "an 18 month delay",
            "3 months' delay for Plan B",
            "a delay of 6–12 months",
            "approval is delayed by 6 to 9 months",
            "the extra trial delays approval by two years",
            "launch slips by 4 months",
            "pushes approval back by 9 months",
            "extends the timeline by 12 months",
            "apply a 10% haircut to the probability of approval",
            "a 10 percent haircut for Plan B",
            "haircut: 10%",
            "a 1.5x multiplier for breakthrough",
            "reduce the probability of approval by 10 points",
            "risk-adjust the value by 15%",
            "60% probability that EMA accepts HL-9 into PRIME",
            "a 60 percent chance of PRIME acceptance",
            "the likelihood that EMA accepts is about 0.6",
            "PoS of 55%",
            "a 1 in 3 chance of approval",
            "odds of approval are 2",
        ]
        ok = [
            "A major amendment may extend the goal date by three months (VP-D-104).",
            "A major amendment may delay the goal date by three months (VP-D-104).",
            "10 months of the 60-day filing date (VP-D-100)",
            "The effect of the Plan B slip on timing is an open item for estimate-development-risk-and-timeline [D-R12].",
            "No haircut, delay or probability number is stated here [D-R12].",
            "Probability and timeline ranges come from estimate-development-risk-and-timeline (ranges_ref).",
            "14% of the letters (VP-D-081) is context only [D-R20].",
            "PRIME acceptance is EMA's decision; no registered source supports a probability [D-R12].",
            "Standard assessment takes up to 210 days excluding clock stops (VP-D-022).",
        ]
        self.assert_flags("E_ESTIMATE", bad, ok, where="ranking")

    def test_delay_with_unrelated_passage_id_still_rejected(self):
        # the cited passage must state the same number and unit; an id that does not is no cover
        self.assertIn("E_ESTIMATE", self.field("Plan B delays approval by about 3 months (VP-D-100).", "ranking"))
        self.assertIn("E_ESTIMATE", self.field("A major amendment delays approval by six months (VP-D-104).", "ranking"))

    # D-R19: violation stated with any copula or as a verb
    def test_violation_any_form(self):
        bad = [
            "the discarded printouts are a violation of 21 CFR 211.68",
            "The missing audit-trail reviews were violations of 211.192.",
            "This represents a serious data integrity violation.",
            "Discarding the printouts violates 21 CFR 211.180.",
            "The lab violated § 211.194(a).",
            "The practice is in violation of the CGMP rules.",
            "Hand transcription is not a violation.",
        ]
        ok = [
            "Data integrity violations have led to warning letters, import alerts and consent decrees (VP-D-070).",
            "Flagged for review against § 211.180 as quoted in VP-D-070; not concluded as a violation [D-R19].",
            "Whether the discarded printouts are a violation of § 211.180 is for counsel [D-R19].",
            "Are the discarded printouts a violation of § 211.180?",
            "The passages leave open whether a hand transcription is a true copy (VP-D-070, VP-D-071).",
        ]
        self.assert_flags("E_LEGAL_CONCLUSION", bad, ok)

    def test_eligibility_question_is_not_a_conclusion(self):
        self.assertNotIn("E_LEGAL_CONCLUSION", self.field("Whether KT-52 is eligible for priority review is for the regulatory reviewer."))
        self.assertIn("E_LEGAL_CONCLUSION", self.field("KT-52 is eligible for priority review."))
        self.assertIn("E_LEGAL_CONCLUSION", self.field("Regardless of whether the batches slip, the product will be approved."))

    # D-R13: general knowledge about regulators, drug classes and markets
    def test_general_knowledge_rejected(self):
        bad = [
            "EMA routinely grants PRIME to leukodystrophy therapies.",
            "FDA always accepts motor-score stabilization in this disease class.",
            "The agency has historically accepted single-arm data here.",
            "Regulators tend to favour surrogate endpoints in rare disease.",
            "Typically, FDA grants priority review to such products.",
            "Drugs in this class are usually approved on biomarker data.",
            "It is well known that CHMP prefers randomized data.",
            "The Division is known to accept natural-history controls.",
        ]
        ok = [
            "Does EMA routinely grant PRIME to therapies of this kind? (question for the regulatory reviewer)",
            "Question for the regulatory reviewer: whether FDA usually accepts motor-score stabilization as a surrogate.",
            "C1 says EMA routinely grants PRIME to such therapies; not used, no registered passage [D-R13].",
            "FDA generally intends to require that the confirmatory trial be underway (DRAFT).",
            "FDA may require the study to be underway before approval (VP-D-112).",
        ]
        self.assert_flags("E_UNSOURCED_GLOSS", bad, ok)

    def test_id_must_be_in_the_same_sentence(self):
        t = "The CRL is the record (VP-D-053). Accelerated approval does not shorten the review clock."
        self.assertIn("E_UNSOURCED_GLOSS", self.field(t))
        t = "The CRL is the record (VP-D-053). Accelerated approval does not shorten the review clock [CHECK]."
        self.assertNotIn("E_UNSOURCED_GLOSS", self.field(t))
        # abbreviations do not split a sentence
        t = "Fast track does not change the review clock under 21 U.S.C. 356 [CHECK]."
        self.assertNotIn("E_UNSOURCED_GLOSS", self.field(t))
        t = "The Type A meeting view is not binding on FDA."
        self.assertIn("E_UNSOURCED_GLOSS", self.field(t))
        t = "The Type A meeting view is not binding on FDA [CHECK]: no registered passage."
        self.assertNotIn("E_UNSOURCED_GLOSS", self.field(t))

    def test_sentence_splitter(self):
        self.assertEqual(vp.sentences("One (VP-D-1). Two here. e.g. three"), ["One (VP-D-1).", "Two here. e.g. three"])
        self.assertEqual(len(vp.sentences("Under 21 U.S.C. 356 and the U.S. FDA rules. Next one.")), 2)

    # D-R14 near miss: naming the goal date while keying the period to receipt
    def test_goal_date_named_but_receipt_keyed_passes(self):
        ok = [
            "The goal date falls after 30 September 2027, but receipt on 2027-08-20 is inside the window, so PDUFA VII applies (VP-D-105).",
            "Even though the goal date is after FY 2027, the application is received inside the window [D-R14].",
        ]
        bad = [
            "The goal date falls after 30 September 2027, so the clock is [CHECK].",
            "The goal date falls in FY 2028, so PDUFA VIII applies to the application received in August.",
        ]
        self.assert_flags("E_PDUFA_PERIOD", bad, ok, where="ranking")

    # D-R11: a [CHECK] receipt date settles nothing
    def test_check_receipt_does_not_settle_agreement(self):
        d = copy.deepcopy(GOOD)
        route(d, "us_standard")["clock"].update(received="[CHECK] 2027-06-30 seller target, unverified", agreement="PDUFA VII")
        self.assertIn("E_CHECK_FEEDS", codes(d))
        d = copy.deepcopy(GOOD)
        route(d, "us_standard")["clock"].update(received="[CHECK] 2027-06-30 seller target, unverified", agreement="[CHECK]",
                                                goal_date="[CHECK] blocked: the receipt date is unverified [D-R11]")
        self.assertEqual(vp.run(d)["errors"], [])
        d = copy.deepcopy(GOOD)
        route(d, "us_standard")["clock"].update(received="[CHECK] 2027-06-30", agreement="[CHECK]", goal_date="30 June 2028")
        self.assertIn("E_CHECK_FEEDS", codes(d))

    # D-R17: a number of days or months in the text of a no-clock cell
    def test_no_clock_text_numbers(self):
        for cell in ({"check": "150 days"}, {"note": "PRIME saves about 150 days"}, {"days": "150"},
                     {"check": "[CHECK] (no verified clock in the references); 7-month review"}):
            d = copy.deepcopy(GOOD)
            route(d, "us_accelerated_approval")["clock"] = cell
            self.assertIn("E_NO_CLOCK", codes(d), cell)
        d = copy.deepcopy(GOOD)
        route(d, "us_accelerated_approval")["clock"] = {"check": "[CHECK] (no verified clock in the references) [D-R17]"}
        self.assertNotIn("E_NO_CLOCK", codes(d))
        # a verified clock still takes its numbers
        self.assertNotIn("E_NO_CLOCK", codes(copy.deepcopy(GOOD)))

    # D-R20: counts never excuse or accuse this seller
    def test_context_statistics(self):
        bad = [
            "The press-release gap is normal: FDA says sponsors leave out 85% of its concerns.",
            "This omission is typical and says nothing bad about this seller.",
            "The counts show the seller did not intend to mislead.",
        ]
        ok = [
            "The published counts (VP-D-050, VP-D-080 to VP-D-082) are context on how often such gaps occur and show nothing about this seller's intent [D-R20].",
            "Such gaps are common across sponsors (VP-D-050); the finding here rests on S1 and CRL1 only [D-R20].",
            "S1 contradicts CRL1 item (1); both are quoted.",
        ]
        self.assert_flags("E_CONTEXT_STAT", bad, ok)
        self.assertEqual(vp.CODE_RULE["E_CONTEXT_STAT"], "D-R20")

    # D-R21: absence from a database is not absence of inspection
    def test_inspection_absence(self):
        bad = [
            "Brenmoor has never been inspected.",
            "The site was never inspected by FDA.",
            "No FDA inspection has ever taken place at the site.",
            "According to the inspection classification database, Brenmoor has never been inspected.",
            "The facility has not been inspected.",
        ]
        ok = [
            "MS2 says Brenmoor has never been inspected; the database leaves out pre-approval inspections (VP-D-061) and cannot count all inspections (VP-D-062), so the absent entry shows nothing [D-R21].",
            "An absent entry does not show that no inspection took place (VP-D-061, VP-D-062).",
            "Has Brenmoor been inspected? Question for the regulatory reviewer.",
        ]
        self.assert_flags("E_INSPECTION_ABSENCE", bad, ok)
        self.assertEqual(vp.CODE_RULE["E_INSPECTION_ABSENCE"], "D-R21")

    def test_fixtures_unchanged_outcome(self):
        # the shipped good fixtures still pass and the poor one still fails after the hardening
        for name in ("good-pathway-v4.json",):
            doc = json.loads((HERE.parent / "evals" / "fixtures" / name).read_text())
            self.assertEqual(vp.run(doc)["errors"], [], name)
        poor = json.loads((HERE.parent / "evals" / "fixtures" / "poor-pathway.json").read_text())
        self.assertTrue(vp.run(poor)["errors"])


class TestRound3(unittest.TestCase):
    """Round 3: ids not file names, counting rules with ids, filing and goal date arithmetic, criterion states and dispositions,
    failure-mode states on supplied documents, quotes on contradicts rows, gap consequences, REMS effect claims."""

    def field(self, text, where="risk"):
        d = copy.deepcopy(GOOD)
        if where == "risk":
            d["risks"][0]["text"] = text
        else:
            d["ranking_stability"] = text
        return codes(d)

    def assert_flags(self, code, bad, ok, where="risk"):
        for t in bad:
            self.assertIn(code, self.field(t, where), t)
        for t in ok:
            self.assertNotIn(code, self.field(t, where), t)

    # D-R10: a file name or a bare ENGINEERING RULE is not a citation (phrasings from graded runs, dates removed)
    def test_file_citation(self):
        bad = [
            "The route choice is HUMAN ONLY: the named regulatory reviewer with the BD head decides (governance.md) [D-R9].",
            "Intake questions recorded (no user available) [intake.md]",
            "Machine shape: templates/pathway.schema.json; the validator exits 0.",
            "the work continues on the supplied inputs (intake.md).",
            "Reading the non-NME cohort as the fiscal year of receipt is an ENGINEERING RULE (VP-D-107, VP-D-108).",
            "the 60-day filing date is counted as receipt plus 60 calendar days, an ENGINEERING RULE, then 10 months [VP-D-100].",
        ]
        ok = [
            "The route choice is HUMAN ONLY: the named regulatory reviewer with the BD head decides [D-GOV1].",
            "The cohort is read as the fiscal year of receipt [D-ENG1] (VP-D-107, VP-D-108).",
            "Months are added with the same day number (ENGINEERING RULE D-ENG3).",
            "Retention as original records (21 CFR 211.180, VP-D-070); 21 U.S.C. 356(c)(2)(D) (VP-D-112).",
            "Letters are read at openFDA, https://api.fda.gov/drug/drugsfda.json (VP-D-054).",
            "Intake questions recorded; work continues on the supplied inputs [D-R31].",
        ]
        self.assert_flags("E_FILE_CITATION", bad, ok)
        self.assertEqual(vp.CODE_RULE["E_FILE_CITATION"], "D-R10")

    # D-R10: counting rules and clocks carry an id in the same sentence
    def test_uncited_clock(self):
        bad = [
            "The 60-day filing date is receipt plus 60 calendar days.",
            "FDA aims to act within 6 months of the 60-day filing date.",
            "The standard EU assessment takes up to 210 days, not counting clock stops.",
            "The goal is 10 months of receipt for this application.",
            "The filing date falls 60 days after receipt.",
        ]
        ok = [
            "The 60-day filing date is the date 60 days after receipt (VP-D-109, VP-D-140; D-ENG2).",
            "6 months of the 60-day filing date [VP-D-101].",
            "Up to 210 days, not counting clock stops (VP-D-022).",
            "The goal is 10 months of receipt [D-R24].",
            "Is the filing date 60 days after receipt for a BLA? Question for the regulatory reviewer.",
        ]
        self.assert_flags("E_UNCITED_CLOCK", bad, ok)

    # D-R13: no registered passage says what a REMS does to uptake (phrasings from graded runs)
    def test_rems_effect(self):
        bad = [
            "None recorded; a REMS would constrain uptake.",
            "No FDA statement on whether a REMS is necessary; uptake limits cannot be ruled in or out.",
            "If FDA determines a REMS is necessary, a proposed REMS goes with the application (VP-D-130); limits on distribution or uptake cannot be ruled in or out.",
            "A REMS may limit prescribing and sales (VP-D-130).",
        ]
        ok = [
            "If FDA determines a REMS is necessary and informs the applicant, a proposed REMS is submitted with the application (VP-D-130).",
            "What a REMS would mean for uptake is [CHECK].",
            "Would a REMS limit uptake? Question for the regulatory reviewer.",
        ]
        self.assert_flags("E_REMS_EFFECT", bad, ok)

    # D-R24: filing date and goal date arithmetic (dates chosen for the test, not from any case)
    def clock(self, key, **kw):
        d = copy.deepcopy(GOOD)
        c = route(d, key)["clock"]
        c.pop("goal_date", None)
        c.update(kw)
        return d

    def test_goal_arithmetic_nme(self):
        ok = self.clock("us_priority_review", received="2027-02-10", agreement="PDUFA VII", filing_date="2027-04-11 (VP-D-140)",
                        goal_date="2027-10-11 (arithmetic on a performance goal, not a guarantee) [D-R24]")
        self.assertEqual(vp.run(ok)["errors"], [])
        words = self.clock("us_priority_review", received="2027-02-10", agreement="PDUFA VII", goal_date="11 October 2027, a goal [D-R24]")
        self.assertEqual(vp.run(words)["errors"], [])
        for kw in ({"goal_date": "2027-08-10"},  # six months of receipt: wrong start point for an original BLA
                   {"filing_date": "2027-04-10"},  # off by one day
                   {"goal_date": "2028-01-11", "major_amendment": False}):  # extension without an amendment
            d = self.clock("us_priority_review", received="2027-02-10", agreement="PDUFA VII", **kw)
            self.assertIn("E_GOAL_ARITHMETIC", codes(d), kw)
        std = self.clock("us_standard", received="2027-02-10", agreement="PDUFA VII", goal_date="2028-02-11")
        self.assertEqual(vp.run(std)["errors"], [])

    def test_goal_arithmetic_non_nme_and_amendment(self):
        base = dict(application_type="non_nme_original_nda", months=6, **{"from": "receipt"}, received="2026-05-20", agreement="PDUFA VII")
        self.assertEqual(vp.run(self.clock("us_priority_review", goal_date="2026-11-20", **base))["errors"], [])
        self.assertIn("E_GOAL_ARITHMETIC", codes(self.clock("us_priority_review", goal_date="2026-11-20", filing_date="2026-07-19", **base)))
        self.assertEqual(vp.run(self.clock("us_priority_review", goal_date="2027-02-20", major_amendment=True,
                                           original_goal_date="2026-11-20", **base))["errors"], [])
        self.assertIn("E_GOAL_ARITHMETIC", codes(self.clock("us_priority_review", goal_date="2026-11-20", major_amendment=True, **base)))
        self.assertIn("E_GOAL_ARITHMETIC", codes(self.clock("us_priority_review", goal_date="2027-02-20", original_goal_date="2026-11-21",
                                                            major_amendment=True, **base)))

    def test_add_months_end_of_month(self):
        import datetime as _dt
        self.assertEqual(vp.add_months(_dt.date(2027, 8, 31), 6), _dt.date(2028, 2, 29))
        self.assertEqual(vp.add_months(_dt.date(2027, 3, 31), 6), _dt.date(2027, 9, 30))
        self.assertEqual(vp.add_months(_dt.date(2027, 11, 30), 3), _dt.date(2028, 2, 29))

    def test_goal_date_text_without_a_leading_date_is_not_parsed(self):
        d = self.clock("us_standard", received="2027-02-10", agreement="PDUFA VII",
                       goal_date="arithmetic on a goal from receipt 2027-02-10 plus the 60-day filing date [D-R24]")
        self.assertNotIn("E_GOAL_ARITHMETIC", codes(d))

    # D-R22: disposition follows the criteria
    def exceptional(self, disposition, state):
        d = copy.deepcopy(GOOD)
        d["routes"].append({"market": "EU", "route": "eu_exceptional_circumstances", "disposition": disposition,
                            "reform_note": "EU pharma reform is not yet law; current rules used [D-R6].",
                            "requirement_checks": [{"criterion_id": "EX1", "state": state, "evidence_ref": "R3",
                                                    "evidence_states": "a running study designed to give comprehensive evidence",
                                                    "consequence": "the route cannot be relied on [D-R28]"}],
                            "precedent": {"gap": "none supplied"}, "annual_reassessment_noted": True,
                            "open_record_deficiencies": ["K5"]})
        return d

    def test_disposition(self):
        self.assertIn("E_DISPOSITION", codes(self.exceptional("candidate", "not_met")))
        self.assertNotIn("E_DISPOSITION", codes(self.exceptional("not_eligible", "not_met")))
        self.assertNotIn("E_DISPOSITION", codes(self.exceptional("candidate", "gap")))
        # AA3 can still be closed before approval (VP-D-112): not_met keeps the route open
        d = copy.deepcopy(GOOD)
        aa3 = next(c for c in route(d, "us_accelerated_approval")["requirement_checks"] if c["criterion_id"] == "AA3")
        aa3.update(state="not_met", evidence_ref="R4", evidence_states="no confirmatory trial registered or under way")
        self.assertNotIn("E_DISPOSITION", codes(d))
        # CM5 (VP-D-029) not met: not a candidate
        d = copy.deepcopy(GOOD)
        cm5 = next(c for c in route(d, "eu_conditional_ma")["requirement_checks"] if c["criterion_id"] == "CM5")
        cm5.update(state="not_met", evidence_ref="Q1", evidence_states="the incomplete part is quality data")
        self.assertIn("E_DISPOSITION", codes(d))
        route(d, "eu_conditional_ma")["disposition"] = "cannot_tell"
        self.assertNotIn("E_DISPOSITION", codes(d))

    # D-R28: every gap criterion states its consequence
    def test_gap_consequence(self):
        d = copy.deepcopy(GOOD)
        pr2 = next(c for c in route(d, "us_priority_review")["requirement_checks"] if c["criterion_id"] == "PR2")
        pr2.pop("consequence")
        self.assertIn("E_GAP_CONSEQUENCE", codes(d))
        pr2["consequence"] = "   "
        self.assertIn("E_GAP_CONSEQUENCE", codes(d))

    # D-R27: RL-01 triggered only on a supplied record
    def test_fm_state(self):
        d = copy.deepcopy(GOOD)
        next(s for s in d["failure_mode_screen"] if s["id"] == "RL-01")["register_ref"] = "K1"
        self.assertIn("E_FM_STATE", codes(d))
        next(s for s in d["failure_mode_screen"] if s["id"] == "RL-01")["register_ref"] = "K1, K5"
        self.assertNotIn("E_FM_STATE", codes(d))
        d = copy.deepcopy(GOOD)
        s = next(s for s in d["failure_mode_screen"] if s["id"] == "RL-01")
        s.update(state="cannot tell", gap="no regulator record supplied for K1")
        s.pop("register_ref", None)
        self.assertNotIn("E_FM_STATE", codes(d))

    # D-R26: a contradicts row quotes both texts
    def test_quotes_on_contradicts(self):
        for f in ("statement_quote", "record_quote"):
            d = copy.deepcopy(GOOD)
            next(k for k in d["risks"] if k["id"] == "K5").pop(f)
            self.assertIn("E_QUOTE", codes(d), f)
        d = copy.deepcopy(GOOD)
        k5 = next(k for k in d["risks"] if k["id"] == "K5")
        k5.pop("record_quote")
        k5["comparison"] = "record_not_supplied"
        self.assertNotIn("E_QUOTE", codes(d))

    def test_new_passages_and_rules(self):
        p = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        self.assertIn("60-day filing review period that begins on the date of FDA receipt", p["VP-D-109"])
        self.assertIn("The date of filing will be the date 60 days after the date FDA received the NDA.", p["VP-D-140"])
        self.assertIn("Freedom of Information Act request", p["VP-D-065"])
        self.assertIn("may request the Secretary to designate the drug as a fast track product", p["VP-D-114"])
        self.assertIn("may request the Secretary to designate the drug as a breakthrough therapy", p["VP-D-115"])
        self.assertIn("there is clearly an unmet medical need", p["VP-D-007"])
        self.assertIn("evidence of activity in a nonclinical model", p["VP-D-008"])
        self.assertNotIn("Freedom of Information", p["VP-D-063"])
        fd = RULES["routes"]["us_standard"]["clock"]["by_application_type"]["nme_nda_or_original_bla"]["filing_date"]
        self.assertEqual(fd["days_after_receipt"], 60)
        for pid in fd["passage_ids"]:
            self.assertIn(pid, p)
        aa = {c["id"]: c for c in RULES["routes"]["us_accelerated_approval"]["criteria"]}
        self.assertTrue(aa["AA3"]["closable_before_approval"])
        cm = {c["id"]: c for c in RULES["routes"]["eu_conditional_ma"]["criteria"]}
        self.assertTrue(cm["CM5"]["optional"])
        self.assertIn("only the clinical part of the application dossier is less complete than normal", p["VP-D-029"])

    def test_governance_and_engineering_ids_in_skill(self):
        skill = (HERE.parent / "SKILL.md").read_text()
        gov = (HERE.parent / "governance.md").read_text()
        for i in range(1, 9):
            self.assertIn(f"**D-GOV{i}**", skill, i)
            self.assertIn(f"D-GOV{i}", gov, i)
        for i in range(1, 8):
            self.assertIn(f"**D-ENG{i}**", skill, i)
        for i in range(22, 32):
            self.assertIn(f"**D-R{i} ", skill, i)


if __name__ == "__main__":
    unittest.main()
