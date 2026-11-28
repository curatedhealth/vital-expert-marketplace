"""X2 (0.3.1): borrowed rules carry the owner's id (R-ENG13). Phrasings marked "run" are forms found in the run v3 grade sheets
(G, C, B, E, D sheets); near misses carry an id, say the item is declined, or state no limit, clock or convention.
All names and figures are fictional."""
import copy
import json
import re
import unittest
from pathlib import Path

import borrowed_ids as bi
import validate_register as vr

SKILL = Path(__file__).resolve().parent.parent
BASE = json.loads((SKILL / "evals" / "fixtures" / "good-register-v4.json").read_text())


def codes(text):
    g = copy.deepcopy(BASE)
    g["questions"] = list(g.get("questions") or []) + [text]
    return {c for c, _ in vr.run(g)["errors"]}


class TestBorrowedRules(unittest.TestCase):
    MUST_FAIL = [
        "Months are days divided by 30.4375.",
        "Months from the filing date are days divided by 30.4375, with no flag.",
        "Ages are counted in calendar months.",
        "Whole days are used for every age.",
        "The 60-day windows have not closed.",
        "After the 20-day period no notice is shown.",
        "The 60-day filing date is receipt plus 60 calendar days.",
        "The figure is 3 years old, within the 5-year limit.",
        "Sources dated within the buyer's 365-day limit.",
        "The figure is 14 years old against a 6-year limit.",
        "The BD head decides (governance).",
        "The decision is the investment lead's (governance)."
    ]
    NEAR_MISS = [
        "Months are days divided by 30.4375 [B-ENG4].",
        "Months from the filing date are days divided by 30.4375 [E-ENG2].",
        "Ages are counted in calendar months [C-ENG1].",
        "The figure is for calendar year 2020.",
        "The method is described in full.",
        "The 60-day windows have not closed [D-ENG2].",
        "After the 20-day period no notice is shown (VP-D-140).",
        "The 60-day window is not used by this skill.",
        "The figure is 3 years old, within the 5-year limit [G-ENG4; input field max_figure_age_years].",
        "No age limit is supplied, so none is applied [G-ENG4].",
        "The source is dated 2026-08-04.",
        "The BD head decides [R-GOV1].",
        "The decision is the investment lead's [R-GOV1]."
    ]

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_BORROWED_ID", codes(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_BORROWED_ID", codes(t), t)

    def test_good_fixture_clean(self):
        g = copy.deepcopy(BASE)
        self.assertNotIn("E_BORROWED_ID", {c for c, _ in vr.run(g)["errors"]})

    def test_message_names_the_rule(self):
        g = copy.deepcopy(BASE)
        g["questions"] = list(g.get("questions") or []) + [self.MUST_FAIL[0]]
        msgs = [m for c, m in vr.run(g)["errors"] if c == "E_BORROWED_ID"]
        self.assertTrue(msgs and "R-ENG13" in msgs[0])


class TestRegistered(unittest.TestCase):
    def test_rule_in_skill_md(self):
        self.assertRegex((SKILL / "SKILL.md").read_text(), r"R-ENG13\b")

    def test_template_requires_the_id(self):
        self.assertIn("R-ENG13", (SKILL / "templates" / "quality-check.md").read_text())

    def test_coverage_row(self):
        self.assertIn("R-ENG13", (SKILL / "evals" / "known-answer" / "RULE_COVERAGE_v5.md").read_text())

    def test_grounding_row(self):
        self.assertIn("R-ENG13", (SKILL / "references" / "grounding-register.md").read_text())

    def test_shared_patterns_load(self):
        self.assertTrue(bi.check("The 60-day window.", ("clock",)))
        self.assertFalse(bi.check("The 60-day window [R-ENG13].", ("clock",)))
        self.assertEqual(bi.OWN_ENG, "R-ENG13")


if __name__ == "__main__":
    unittest.main()
