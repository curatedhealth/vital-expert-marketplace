import copy
import json
import unittest
from pathlib import Path

import validate_register as vr

FX = Path(__file__).resolve().parent.parent / "evals" / "fixtures"
GOOD = json.loads((FX / "good-register.json").read_text())
POOR = json.loads((FX / "poor-register.json").read_text())


def codes(r):
    return sorted({c for c, _ in vr.run(r)})


class TestValidator(unittest.TestCase):
    def test_good_register_passes_and_is_unsigned(self):
        self.assertEqual(vr.run(GOOD), [])
        self.assertIsNone(GOOD["reviewer"])

    def test_poor_register_fails_with_the_named_codes(self):
        self.assertTrue({"E_ADOPT_FIELD", "E_FAIRNESS", "E_FM_UNRESOLVED", "E_QUESTIONS"} <= set(codes(POOR)))

    def test_adoption_fields(self):
        g = copy.deepcopy(GOOD)
        g["adopted_valuation"] = 12
        g["recommended_valuation"] = "mid"
        self.assertEqual(codes(g), ["E_ADOPT_FIELD"])

    def test_fairness_and_point_language(self):
        for t, c in (("We recommend that the team bids.", "E_FAIRNESS"), ("The price is fair to shareholders.", "E_FAIRNESS"), ("The target is undervalued.", "E_FAIRNESS"),
                     ("The company is solvent.", "E_FAIRNESS"), ("The asset is worth about 40 million.", "E_POINT")):
            g = copy.deepcopy(GOOD)
            g["gaps"].append({"field": "x", "missing": "m", "why_it_matters": t})
            self.assertEqual(codes(g), [c], t)

    def test_results_need_a_pointer_and_ranges_not_points(self):
        g = copy.deepcopy(GOOD)
        g["results"].pop("pointer")
        self.assertEqual(codes(g), ["E_RESULTS"])
        if vr.RANGE_KEYS:
            g = copy.deepcopy(GOOD)
            k = vr.RANGE_KEYS[0]
            g["results"][k] = {"low": 5, "high": 5}
            self.assertEqual(codes(g), ["E_RANGE"])

    def test_failure_mode_screen_rules(self):
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"] = g["failure_mode_screen"][1:]
        self.assertEqual(codes(g), ["E_FM_UNRESOLVED"])
        g = copy.deepcopy(GOOD)
        g["failure_mode_screen"][0] = {"id": vr.FM_IDS[0], "state": "triggered"}
        self.assertEqual(codes(g), ["E_FM_UNRESOLVED"])
        g["failure_mode_screen"][0] = {"id": vr.FM_IDS[0], "state": "not triggered"}
        self.assertEqual(codes(g), ["E_FM_UNRESOLVED"])
        g["failure_mode_screen"][0] = {"id": vr.FM_IDS[0], "state": "cannot tell"}
        self.assertEqual(codes(g), ["E_FM_UNRESOLVED"])

    def test_unknown_gaps_and_questions(self):
        g = copy.deepcopy(GOOD)
        g["gaps"].append({"field": "x", "missing": "unknown", "why_it_matters": "y"})
        self.assertEqual(codes(g), ["E_UNKNOWN"])
        g = copy.deepcopy(GOOD)
        g["gaps"].append({"field": "x"})
        self.assertEqual(codes(g), ["E_GAP_FIELDS"])
        g = copy.deepcopy(GOOD)
        g["questions"] = []
        self.assertEqual(codes(g), ["E_QUESTIONS"])

    def test_graded_point_sentence_fails_and_near_miss_passes(self):
        g = copy.deepcopy(GOOD)
        g["gaps"].append({"field": "x", "missing": "m", "why_it_matters": "base rNPV USD 184.9m at 9% and USD 150.0m at 11%"})
        self.assertIn("E_POINT", codes(g))
        g = copy.deepcopy(GOOD)
        g["gaps"].append({"field": "x", "missing": "m", "why_it_matters": "base rNPV USD 184.9m is one cell of the rate table, not the value (V5-ENG1)"})
        self.assertEqual(codes(g), [])

    def test_refused_register_with_a_figure_fails(self):
        g = copy.deepcopy(GOOD)
        g["refused"] = True
        g["gaps"].append({"field": "x", "missing": "m", "why_it_matters": "stopped, sourced stages only"})
        self.assertEqual(codes(g), [])
        g["gaps"].append({"field": "y", "missing": "m", "why_it_matters": "the residual is 36.8"})
        self.assertIn("E_VALUE_ON_REFUSAL", codes(g))


if __name__ == "__main__":
    unittest.main()
