"""Tests for check_register_md.py (C-ENG6). Must-fail phrasings are the kinds found unsourced in graded runs, with the
names and dates changed; near-misses must pass."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_register_md as cm  # noqa: E402

HDR_GAP = "Reviewer: UNSIGNED    Documents read as of: [GAP]\n\n"
HDR_DATE = "Reviewer: UNSIGNED    Documents read as of: 2027-01-10 [input: as_of_date]\n\n"


def codes(md, hdr=HDR_GAP):
    return [f["code"] for f in cm.check(hdr + md)["findings"]]


class TestMustFail(unittest.TestCase):
    def test_dates_sharing_one_skill_rule(self):
        self.assertIn("M_DATE_ID", codes("Ranking stability: US 2041-03-07 vs 2038-05-21; EU 2041-03-07 vs 2039-08-17 [C-R5].\n"))

    def test_investor_view_dates_without_ids(self):
        self.assertIn("M_DATE_ID", codes("Runway: composition-only runs to 2031-08-02; all patents to 2036-11-06.\n"))

    def test_gap_table_row_without_id(self):
        md = "| Id | Missing | Why it matters |\n|---|---|---|\n| G2 | claims of E4 | defines what the 2036-11-11 date protects |\n"
        self.assertIn("M_DATE_ID", codes(md))

    def test_options_cell_date_without_id(self):
        md = "| Gap | Option | Effort | Risk |\n|---|---|---|---|\n| G1 | ask the seller | low | the 2035-07-31 date may not stand |\n"
        self.assertIn("M_DATE_ID", codes(md))

    def test_clock_without_id(self):
        for t in ("Whether D3's 45 days passed without action.\n", "Whether the 60-day windows closed.\n",
                  "No biosimilar notice after the 20-day period.\n", "### Orphan exclusivity (orphan, reduced to six years)\n",
                  "Pediatric six months only on the 262(m)(2) periods.\n", "The reduction under Art 8(2) applies.\n"):
            self.assertIn("M_CLOCK_ID", codes(t), t)

    def test_file_name_as_citation(self):
        for t in ("Deciding role (governance.md): BD head.\n", "Intake rule (intake.md): continue on what was supplied.\n",
                  "Months are days / 30.4375 (runway.py convention).\n", "Status: ENGINEERING RULE label.\n",
                  "Reason in grounding-register.md.\n"):
            self.assertIn("M_FILE_CITE", codes(t), t)

    def test_unknown(self):
        self.assertIn("M_UNKNOWN", codes("P2 extension status and window status unknown [C-R11].\n"))

    def test_ended_without_as_of(self):
        for t in ("The three-year period [US-NCI-3Y] has ended.\n", "The three-year period ended 2027-03-15 [US-NCI-3Y].\n",
                  "The 60-day window [US-PTE-DEADLINE-60D] is closed.\n", "Window status: CLOSED [US-PTE-DEADLINE-60D].\n"):
            self.assertIn("M_ASOF", codes(t), t)

    def test_arithmetic_on_gap(self):
        for t in ("PTA [GAP] of 150 days gives 2040-12-10 [US-PTA-IN-BASE].\n",
                  "The candidate value (not adopted) + 30 days would end 2033-05-01 [US-PTE-PHASES].\n",
                  "IND date [CHECK]: counted from it the extension would be 2036-02-02 [US-PTE-PHASES].\n"):
            self.assertIn("M_GAP_ARITH", codes(t), t)


class TestNearMissesPass(unittest.TestCase):
    def test_each_date_with_its_id(self):
        self.assertEqual(codes("US 2041-03-07 [US-PTE-CAP-14Y] vs 2038-05-21 [US-NCE-5Y]; EU 2039-08-17 [EU-SPC-DURATION].\n"), [])

    def test_input_and_passage_ids(self):
        self.assertEqual(codes("Approval 2024-02-01 [input: us.approval_date]; window ends 2024-03-31 [US-PTE-DEADLINE-60D, VP-C-015].\n"), [])

    def test_table_with_rule_column(self):
        md = "| Period | End | Rule id |\n|---|---|---|\n| NCE | 2029-04-01 | US-NCE-5Y |\n"
        self.assertEqual(codes(md), [])

    def test_table_header_carries_id(self):
        md = "| Patent | 60-day window last day [US-PTE-DEADLINE-60D] |\n|---|---|\n| P1 | 2026-04-01 |\n"
        self.assertEqual(codes(md), [])

    def test_clock_with_id(self):
        self.assertEqual(codes("Whether D3's 45 days [US-PIV-30M-STAY] passed without action is a question for counsel.\n"), [])

    def test_whether_question_without_as_of(self):
        self.assertEqual(codes("Whether the 60-day period [US-PTE-DEADLINE-60D] has closed is a [GAP] (as_of_date not given).\n"), [])

    def test_ended_with_as_of(self):
        self.assertEqual(codes("The three-year period [US-NCI-3Y] has ended (as of 2027-01-10 [input: as_of_date]).\n", HDR_DATE), [])

    def test_gap_without_arithmetic(self):
        self.assertEqual(codes("pta_days is a [GAP]: no extended date is computed from it; it blocks the base expiry [C-R11].\n"), [])

    def test_register_json_and_pointer_allowed(self):
        self.assertEqual(codes("Machine-read twin: register.json [C-ENG6]. Pointer: CF-01.02.06.3.2:r1/out.md#register.\n"), [])

    def test_code_fence_skipped(self):
        self.assertEqual(codes("```\npython3 scripts/exclusivity_dates.py input.json\n```\n"), [])

    def test_good_example_passes(self):
        md = (HERE.parent / "examples" / "good-fictional-register.md").read_text()
        self.assertEqual(cm.check(md)["findings"], [])


if __name__ == "__main__":
    unittest.main()
