import copy
import json
import unittest
from pathlib import Path

import comparables as cp

GOOD = json.loads((Path(__file__).resolve().parent.parent / "evals" / "fixtures" / "good-comparables-input.json").read_text())


def by(o):
    return {r["id"]: r for r in o["screen"]}


class TestScreen(unittest.TestCase):
    def test_inclusion_and_exclusion_reasons(self):
        o = cp.run(GOOD)
        r = by(o)
        self.assertEqual(o["included_ids"], ["D1", "D2", "D3", "D6"])      # D6 has one gap (modality), allowed by max_gaps 1
        self.assertEqual(r["D4"]["criteria"]["stage"], "mismatch")
        self.assertEqual(r["D5"]["criteria"]["window"], "mismatch")
        self.assertEqual(r["D7"]["criteria"]["therapeutic_area"], "mismatch")
        self.assertEqual(r["D8"]["criteria"]["modality"], "mismatch")
        self.assertEqual(r["D6"]["criteria"]["modality"], "gap")
        self.assertIn("stage: mismatch", r["D4"]["excluded_because"])

    def test_max_gaps_zero_excludes_the_gap_deal(self):
        d = copy.deepcopy(GOOD)
        d["criteria"]["max_gaps"] = 0
        o = cp.run(d)
        self.assertEqual(o["included_ids"], ["D1", "D2", "D3"])
        self.assertIsNone(o["gap"])

    def test_fewer_than_min_n_is_a_gap_with_consequence(self):
        d = copy.deepcopy(GOOD)
        d["criteria"]["max_gaps"] = 0
        d["criteria"]["min_n"] = 4
        o = cp.run(d)
        self.assertEqual(o["gap"]["field"], "included_deals")
        self.assertIn("no benchmark range", o["gap"]["consequence"])

    def test_flags_completed_only_and_exclusion_heavy_lists(self):
        o = cp.run(GOOD)                                   # every candidate is a completed deal
        self.assertTrue(any("completed deal" in f for f in o["flags"]))
        d = copy.deepcopy(GOOD)
        d["deals"][3]["completed"] = False                 # one terminated deal in the list
        self.assertFalse(any("completed deal" in f for f in cp.run(d)["flags"]))
        d2 = copy.deepcopy(GOOD)
        d2["criteria"]["therapeutic_area"] = "neurology"
        self.assertTrue(any("more than half" in f for f in cp.run(d2)["flags"]))


class TestBoundaries(unittest.TestCase):
    def test_no_criterion_no_screen(self):
        d = copy.deepcopy(GOOD)
        d["criteria"] = {"max_gaps": 1}
        with self.assertRaises(cp.InputError) as cm:
            cp.run(d)
        self.assertEqual(cm.exception.code, "E_CRITERIA")

    def test_undated_deal_is_dropped_and_the_rest_are_screened(self):
        d = copy.deepcopy(GOOD)
        del d["deals"][0]["source"]["date"]
        o = cp.run(d)
        self.assertEqual(o["dropped_ids"], ["D1"])
        self.assertNotIn("D1", o["included_ids"])
        self.assertGreater(o["n_included"], 0)
        self.assertTrue(any("V7-ENG4" in f for f in o["flags"]))
        d = copy.deepcopy(GOOD)
        d["deals"][0]["source"]["date"] = "2027-01-01"
        with self.assertRaises(cp.InputError) as cm:
            cp.run(d)
        self.assertEqual(cm.exception.code, "E_SOURCE_DATE")

    def test_ids_unique_and_window_ordered(self):
        d = copy.deepcopy(GOOD)
        d["deals"][1]["id"] = "D1"
        with self.assertRaises(cp.InputError):
            cp.run(d)
        d = copy.deepcopy(GOOD)
        d["criteria"]["window"] = {"from": "2026-01-01", "to": "2021-01-01"}
        with self.assertRaises(cp.InputError) as cm:
            cp.run(d)
        self.assertEqual(cm.exception.code, "E_WINDOW")

    def test_no_fairness_language_and_human_only(self):
        o = cp.run(GOOD)
        self.assertEqual(o["adopted_valuation"], "HUMAN ONLY")
        self.assertIn("fair", o["note"])         # the note says it says nothing on fairness
        self.assertNotIn("recommended", json.dumps(o).replace("recommends", ""))


if __name__ == "__main__":
    unittest.main()
