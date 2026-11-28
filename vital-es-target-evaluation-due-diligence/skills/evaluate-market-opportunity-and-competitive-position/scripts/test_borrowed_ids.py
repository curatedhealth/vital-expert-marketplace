"""X2 (0.3.1): borrowed rules carry the owner's id (G-ENG11). Phrasings marked "run" are the forms found in the run v3 grade
sheet for this skill (results_v3 G.md); near misses carry an id, say the item is declined, or state no limit, clock or convention.
All names and figures are fictional."""
import copy
import json
import re
import unittest
from pathlib import Path

import borrowed_ids as bi
import validate_register as vr

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
REG3 = json.loads((SKILL / "evals" / "fixtures" / "good-register-v3.json").read_text())


def codes(text, key="questions"):
    g = copy.deepcopy(REG3)
    g[key].append(text)
    return {c for c, _ in vr.run(g)["errors"]}


class TestSourceAgeLimit(unittest.TestCase):
    MUST_FAIL = [  # run
        "The population figure is 3 years old, within the 5-year limit.",
        "Dated within the buyer's 365-day limit.",
        "K3 is 671 days over the 365-day limit.",
        "DE row: 2023 (3 years old; limit 6).",
        "The figure is 14 years old against a 6-year limit.",
        "Pipeline source ages (118 days; within 365).",
    ]
    NEAR_MISS = [
        "The population figure is 3 years old, within the 5-year limit [G-ENG4; input field max_figure_age_years].",
        "Dated within the buyer's 365-day limit [G-ENG4; input field pipeline_max_age_days].",
        "The figure is 14 years old against the limit in max_figure_age_years [G-ENG4].",
        "No age limit is supplied, so none is applied [G-ENG4].",
        "The pipeline source is dated 2026-08-04.",
    ]

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_LIMIT_ID", codes(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_LIMIT_ID", codes(t), t)


class TestBorrowedClockAndConvention(unittest.TestCase):
    MUST_FAIL = [
        "The 60-day windows have not closed.",
        "Both counting readings of the 60-day window are shown.",
        "Months are days divided by 30.4375.",
        "Ages are counted in calendar months.",
        "After the 20-day period no notice is shown.",
        "Whole days are used for every age.",
    ]
    NEAR_MISS = [
        "The 60-day windows have not closed [US-PTE-60D-WINDOW].",
        "Months are days divided by 30.4375 [G-ENG11; owner: B-ENG4].",
        "Ages are counted in calendar months [G-ENG11; input field reference_date].",
        "After the 20-day period no notice is shown (VP-C-015).",
        "The 60-day window is not used by this skill.",
        "The figure is for calendar year 2020.",
        "The pipeline source is 95 days old.",
        "A 60-day sprint was not part of the request.",
    ]

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            self.assertIn("E_BORROWED_ID", codes(t), t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            self.assertNotIn("E_BORROWED_ID", codes(t), t)

    def test_requester_words_are_exempt(self):
        g = copy.deepcopy(REG3)
        for row in g.get("requests_not_met") or []:
            row["quoted_request"] = "Use the 60-day windows and calendar months."
        self.assertNotIn("E_BORROWED_ID", {c for c, _ in vr.run(g)["errors"]})


class TestBorrowedOwner(unittest.TestCase):
    MUST_FAIL = [  # run
        "The BD head decides (governance).",
        "The decision is the investment lead's (governance).",
        "A human gate for the reviewer (governance.md).",
    ]
    NEAR_MISS = [
        "The BD head decides [G-GOV3].",
        "A human gate for the reviewer [G-GOV1].",
    ]

    def test_must_fail(self):
        for t in self.MUST_FAIL:
            c = codes(t)
            self.assertTrue({"E_OWNER", "E_FILE_CITE"} & c, t)

    def test_near_miss(self):
        for t in self.NEAR_MISS:
            c = codes(t)
            self.assertNotIn("E_OWNER", c, t)
            self.assertNotIn("E_FILE_CITE", c, t)


class TestRegistered(unittest.TestCase):
    def test_fixture_clean(self):
        self.assertEqual(vr.run(REG3)["errors"], [])

    def test_eng_ids_registered_in_skill(self):
        skill = (SKILL / "SKILL.md").read_text()
        for rid in ("G-ENG10", "G-ENG11"):
            self.assertIn(rid, vr.ENG_IDS)
            self.assertRegex(skill, r"\*\*\[" + rid + r"\]")

    def test_template_requires_the_id(self):
        qc = (SKILL / "templates" / "quality-check.md").read_text()
        self.assertIn("G-ENG11", qc)

    def test_shared_patterns_load(self):
        self.assertTrue(bi.check("The 60-day window.", ("clock",)))
        self.assertFalse(bi.check("The 60-day window [G-ENG11].", ("clock",)))


if __name__ == "__main__":
    unittest.main()
