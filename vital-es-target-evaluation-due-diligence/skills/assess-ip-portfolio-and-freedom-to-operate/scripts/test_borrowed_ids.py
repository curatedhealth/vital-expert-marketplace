"""X2 (0.3.1): borrowed rules carry the owner's id (C-ENG8) in the markdown register checker. The clock phrasings of run v3
(results_v3 C.md: "after the 20-day period", "whether the 60-day windows closed", "whether D2's 45 days passed") are covered by
test_check_register_md.py (M_CLOCK_ID); this file covers counting conventions and deciders stated with no id. Near misses carry
an id, say the item is declined, or state no convention. All names and figures are fictional."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import borrowed_ids as bi  # noqa: E402
import check_register_md as cm  # noqa: E402

HDR = "Reviewer: UNSIGNED    Documents read as of: 2027-01-10 [input: as_of_date]\n\n"


def codes(md):
    return [f["code"] for f in cm.check(HDR + md)["findings"]]


class TestBorrowedRules(unittest.TestCase):
    MUST_FAIL = [
        "Months are days divided by 30.4375.",
        "Months are counted as calendar months; a day past month end moves to the last day.",
        "Ages are counted in whole days.",
        "Both counting readings of the window are shown.",
        "The BD head decides (governance).",
        "The decision is the investment lead's (governance).",
        "Which patents count is the IP reviewer's call.",
    ]
    NEAR_MISS = [
        "Months are days divided by 30.4375 [B-ENG4].",
        "Months are counted as calendar months [C-ENG1]; a day past month end moves to the last day [C-ENG1].",
        "Ages are counted in whole days [C-ENG1].",
        "The BD head decides [C-GOV2].",
        "The decision is the investment lead's [C-GOV2].",
        "Which patents count is the named IP reviewer's call [C-GOV2].",
        "Calendar months are not used by this register.",
        "The figure is for calendar year 2020.",
    ]

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("M_BORROWED_ID", codes(t + "\n"), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("M_BORROWED_ID", codes(t + "\n"), t)

    def test_table_row(self):
        md = "| Patent | Note |\n|---|---|\n| P1 | whole days are used |\n"
        self.assertIn("M_BORROWED_ID", codes(md))
        md = "| Patent | Note |\n|---|---|\n| P1 | whole days are used [C-ENG1] |\n"
        self.assertNotIn("M_BORROWED_ID", codes(md))

    def test_good_example_clean(self):
        ex = SKILL / "examples" / "good-fictional-register.md"
        self.assertTrue(ex.exists())
        self.assertNotIn("M_BORROWED_ID", [f["code"] for f in cm.check(ex.read_text())["findings"]])

    def test_message_names_the_rule(self):
        msgs = [f["message"] for f in cm.check(HDR + "The BD head decides.\n")["findings"] if f["code"] == "M_BORROWED_ID"]
        self.assertTrue(msgs and "C-ENG8" in msgs[0])


class TestRegistered(unittest.TestCase):
    def test_rule_in_skill_md(self):
        self.assertRegex((SKILL / "SKILL.md").read_text(), r"C-ENG8\b")

    def test_template_requires_the_id(self):
        self.assertIn("C-ENG8", (SKILL / "templates" / "quality-check.md").read_text())

    def test_coverage_row(self):
        self.assertIn("C-ENG8", (SKILL / "evals" / "known-answer" / "RULE_COVERAGE_v5.md").read_text())

    def test_grounding_row(self):
        self.assertIn("C-ENG8", (SKILL / "references" / "grounding-register.md").read_text())

    def test_shared_patterns_load(self):
        self.assertEqual(bi.OWN_ENG, "C-ENG8")


if __name__ == "__main__":
    unittest.main()
