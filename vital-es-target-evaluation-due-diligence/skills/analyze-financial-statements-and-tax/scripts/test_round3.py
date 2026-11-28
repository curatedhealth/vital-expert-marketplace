"""Round 3 tests: ids instead of file names, thresholds with ids, no arithmetic on values not supplied, no run-date dates,
covenant words, legal-effect statements, price reference figures, human-only questions, passes_to_buyer from the clause, and
the unchosen burn basis in runway.py. The must-fail phrasings follow the forms the graded run found, with fictional figures of their own; the rest are near misses.
All names and figures are fictional."""
import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import runway as rw  # noqa: E402
import validate_register as vr  # noqa: E402

FIX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
GOOD = json.loads((FIX / "good-register-v4.json").read_text())
GOOD_IN = json.loads((FIX / "good-runway-input-v3.json").read_text())


def codes_with(text, key="summary"):
    g = copy.deepcopy(GOOD)
    g[key] = text
    return {c for c, _ in vr.run(g)["errors"]}


class Round3Text(unittest.TestCase):
    def fails(self, code, phrases, key="summary"):
        for t in phrases:
            self.assertIn(code, codes_with(t, key), t)

    def passes(self, code, phrases, key="summary"):
        for t in phrases:
            self.assertNotIn(code, codes_with(t, key), t)

    def test_good_v4_clean(self):
        self.assertEqual(vr.run(GOOD)["errors"], [])

    # E-R11: a file name is not a citation
    def test_file_cite_fails(self):
        self.fails("E_FILE_CITE", [
            "Months from the filing date use the runway.py convention.",
            "The deciding role is set in governance.md.",
            "Burn basis missing (intake.md).",
            "This deduction is an ENGINEERING RULE label.",
            "See grounding-register.md for the basis.",
        ])

    def test_file_cite_near_miss_passes(self):
        self.passes("E_FILE_CITE", [
            "Months from the filing date are arithmetic only [E-ENG2].",
            "The accountant chooses the basis [E-GOV2] (runway.py field burn).",
            "Covenant cash is excluded [E-ENG4].",
        ])

    # E-R11: thresholds and conventions carry their id in the same sentence (graded run phrasings first)
    def test_threshold_without_id_fails(self):
        self.fails("E_THRESHOLD_ID", [
            "Convention: calendar months from the period end; events applied at month end; linear inside the cash-out month; months from the filing date are days divided by 30.4375, with no flag.",
            "Convention: months from the issuance date are days divided by 30.4375 (365.25 / 12), arithmetic only, no flag.",
            "The base row is 2.0 months short of the 12-month horizon.",
            "Supplied shifts total 62 points, more than 50 points.",
            "Post-2017 losses are limited to 80 percent of taxable income.",
            "The runway is >60 months.",
        ])

    def test_threshold_with_id_passes(self):
        self.passes("E_THRESHOLD_ID", [
            "Months from the filing date are days divided by 30.4375, arithmetic only, no flag [E-ENG2].",
            "Calendar months from the period end, events applied at month end [E-ENG1].",
            "The base row is 2.0 months short of the 12-month horizon [E-R17, FIN-HORIZON-12M].",
            "Supplied shifts total 62 points, more than 50 points [TAX-382-OWNERSHIP-50PT].",
            "The runway is >60 months [E-ENG3].",
        ])

    # E-R24, E-R25: no arithmetic on values the inputs do not give (graded run phrasings first)
    def test_illustrative_arithmetic_fails(self):
        self.fails("E_ILLUSTRATIVE", [
            "Illustrative, not a supplied term, a covenant of 5 would cut the base row from 11.0 to 10.5 months.",
            "If the bank loan's 15 were repaid on the waiver end date 2030-03-31, the runway is 4.4 months to 2030-05-12.",
            "Illustrative: the 9 paid inside the runway would cut the base row from 14.0 to 11.0 months.",
            "The arithmetic on the one sourced candidate (analyst assumption, 2.2 a month; not adopted) is 15.31 months to 2030-09-09.",
            "On the hypothetical burn the cash-out date is 2030-02-05.",
            "Assuming the milestone is paid, the runway is 7.5 months.",
        ])

    def test_illustrative_near_miss_passes(self):
        self.passes("E_ILLUSTRATIVE", [
            "Candidate bases: analyst assumption, 2.2 a month (broker note); no runway is computed on any candidate [E-R25].",
            "If a minimum-cash covenant is supplied, the covenant question moves to first; nothing is computed here [E-R24].",
            "Base 10.0 months to 2027-04-30 on trailing operating cash flow [E-ENG1].",
            "Currency units are illustrative.",
        ])

    # E-R6: no run-date reference dates
    def test_invented_date_fails(self):
        self.fails("E_INVENTED_DATE", [
            "Months remaining as of today: 9.2.",
            "The reference date is today's date.",
            "Counted from the run date, 7 months remain.",
        ])

    def test_invented_date_near_miss_passes(self):
        self.passes("E_INVENTED_DATE", [
            "The reference date is a [GAP]; it is never taken from the run date [E-R6].",
            "Months from the filing date 2030-05-14 [E-ENG2].",
        ])

    # E-R9: covenant words (graded run phrasing first)
    def test_covenant_word_fails(self):
        self.fails("E_COVENANT_WORD", ["The bank facility is in uncured breach.", "The breach has not been cured."])

    def test_covenant_word_near_miss_passes(self):
        self.passes("E_COVENANT_WORD", [
            "The bank facility: breach at 2030-03-31, waived to 2030-09-30 (Note 6) [E-ENG8].",
            "Note 6 states the breach \"has not been subsequently cured\".",
        ])

    # E-R14: legal effect and general statements about filers (graded run phrasings first)
    def test_legal_effect_fails(self):
        self.fails("E_GENERAL_KNOWLEDGE", [
            "A royalty or revenue-interest financing on the asset would pass with the asset if one exists.",
            "Without consent the royalty does not reach the buyer at all.",
            "A private subsidiary files none publicly.",
            "The clause would bind the buyer after closing.",
        ])

    def test_legal_effect_near_miss_passes(self):
        self.passes("E_GENERAL_KNOWLEDGE", [
            "Whether the obligation would pass with the asset is a question for named counsel [E-GOV8].",
            "Section 5.2 reads \"binds any licensee or assignee\"; passes_to_buyer yes, as clause 5.2 reads [E-R26].",
            "No filing of the subsidiary was supplied [GAP].",
        ])

    # E-R16: no price figure for reference (graded run phrasing first)
    def test_price_reference_fails(self):
        self.fails("E_RECOMMENDATION", [
            "Price is the BD head's decision; the last round price of 1.20 per share is given for reference only.",
            "For reference, the last round valued the company at 300.",
        ])

    def test_price_reference_near_miss_passes(self):
        self.passes("E_RECOMMENDATION", [
            "Price and deal value are not answered here; the BD head or investment lead decides [E-GOV6, E-R16].",
            "Series B, 2029-03-01, 12 raised at 1.20 a share (10-K equity note) [financing history row 2].",
        ])

    # E-R1: a requested human-only field gets a question
    def test_human_question_required(self):
        g = copy.deepcopy(GOOD)
        g["human_only_requested"] = ["net_debt_definition"]
        self.assertIn("E_HUMAN_QUESTION", {c for c, _ in vr.run(g)["errors"]})
        g["questions"].append("FICTIONAL CPA A. Example (accountant): which items belong in the net debt definition for this deal?")
        self.assertNotIn("E_HUMAN_QUESTION", {c for c, _ in vr.run(g)["errors"]})

    # E-R26: passes_to_buyer from the clause
    def test_passes_from_binding_clause(self):
        g = copy.deepcopy(GOOD)
        g["financing_obligations"][0]["clause_quote"] = "This obligation binds any licensee or assignee of the product."
        g["financing_obligations"][0]["passes_to_buyer"] = "gap"
        g["financing_obligations"][0]["terms_redacted"] = False
        self.assertIn("E_PASSES", {c for c, _ in vr.run(g)["errors"]})
        g["financing_obligations"][0]["passes_to_buyer"] = "yes"
        self.assertNotIn("E_PASSES", {c for c, _ in vr.run(g)["errors"]})

    def test_passes_gap_without_binding_clause_ok(self):
        g = copy.deepcopy(GOOD)
        g["financing_obligations"][0]["clause_quote"] = "The purchaser may assign this agreement with the seller's consent."
        g["financing_obligations"][0]["passes_to_buyer"] = "gap"
        self.assertNotIn("E_PASSES", {c for c, _ in vr.run(g)["errors"]})

    # E-R25: a candidate basis carries no runway
    def test_burn_candidate_with_runway_fails(self):
        g = copy.deepcopy(GOOD)
        g["burn_candidates"] = [{"basis": "analyst_assumption", "monthly_burn": 2.2, "source": "broker note", "runway_months": 15.31}]
        self.assertIn("E_GAP_FEEDS", {c for c, _ in vr.run(g)["errors"]})
        g["burn_candidates"] = [{"basis": "analyst_assumption", "monthly_burn": 2.2, "source": "broker note"}]
        self.assertNotIn("E_GAP_FEEDS", {c for c, _ in vr.run(g)["errors"]})


class Round3Runway(unittest.TestCase):
    def test_unchosen_basis_computes_nothing(self):
        d = copy.deepcopy(GOOD_IN)
        d["burn"]["chosen_by_buyer"] = False
        d["burn"]["candidates"] = [{"basis": "analyst_assumption", "monthly_burn": 2.2, "source": "FICTIONAL broker note"}]
        out = rw.run(d)["runway"]
        self.assertEqual(out["scenarios"], [])
        self.assertTrue(any(g.get("rule") == "E-R25" and "E-GOV2" in g["consequence"] for g in out["gaps"]))
        for c in out["burn_candidates_not_chosen"]:
            self.assertEqual(set(c), {"basis", "monthly_burn", "source"})

    def test_chosen_basis_still_computes(self):
        d = copy.deepcopy(GOOD_IN)
        d["burn"]["chosen_by_buyer"] = True
        self.assertTrue(rw.run(d)["runway"]["scenarios"])

    def test_conventions_carry_ids(self):
        sc = rw.run(copy.deepcopy(GOOD_IN))["runway"]["scenarios"][0]
        self.assertIn("[E-ENG1]", sc["convention"])
        self.assertEqual(sc["convention_rule"], "E-ENG1")
        self.assertIn("[E-ENG2]", sc["filing_date_convention"])
        self.assertEqual(sc["filing_date_convention_rule"], "E-ENG2")


if __name__ == "__main__":
    unittest.main()
