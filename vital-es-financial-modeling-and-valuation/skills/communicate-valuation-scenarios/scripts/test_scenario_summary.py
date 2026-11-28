import copy
import json
import unittest
from pathlib import Path

import scenario_summary as ss

GOOD = json.loads((Path(__file__).resolve().parent.parent / "evals" / "fixtures" / "good-summary-input.json").read_text())


class TestAssembly(unittest.TestCase):
    def test_assembles_range_change_decisions_and_questions_in_order(self):
        o = ss.run(GOOD)
        self.assertEqual((o["range"]["low"], o["range"]["high"]), (-21.9, 97.4))
        self.assertEqual(o["range"]["pointer"], "V2:range")
        self.assertEqual([t["driver"] for t in o["what_would_change_the_call"]["top_drivers"]], ["pos", "revenue", "cost"])
        self.assertEqual(o["what_would_change_the_call"]["switching_values"][1]["switching_scale"], 0.9109)
        self.assertEqual(len(o["decisions_needed"]), 2)
        self.assertEqual(o["status"], "UNSIGNED")
        self.assertIs(o["comparables_side_by_side"]["merged"], False)

    def test_human_only_list(self):
        o = ss.run(GOOD)
        self.assertEqual(o["adopted_valuation"], "HUMAN ONLY")
        self.assertIsNone(o["recommended_valuation"])
        self.assertIn("any fairness or solvency view", o["human_only"])

    def test_no_sensitivity_register_is_a_gap_not_an_invention(self):
        d = copy.deepcopy(GOOD)
        del d["sensitivity"]
        self.assertIn("cannot be shown", ss.run(d)["what_would_change_the_call"]["gap"])


class TestRefusals(unittest.TestCase):
    def line(self, t, p="V2:range"):
        d = copy.deepcopy(GOOD)
        d["lines"].append({"text": t, "pointer": p})
        return d

    def test_recommendation_language(self):
        for t in ("We recommend that the team bids.", "The bid should proceed.", "This is the preferred option.", "Go ahead with the deal."):
            with self.assertRaises(ss.InputError) as cm:
                ss.run(self.line(t))
            self.assertEqual(cm.exception.code, "E_RECOMMEND", t)

    def test_fairness_and_solvency_language(self):
        for t in ("The price is fair to shareholders.", "The target is undervalued.", "The buyer would be overpaying.", "A fairness opinion is attached.", "The company is solvent."):
            with self.assertRaises(ss.InputError) as cm:
                ss.run(self.line(t))
            self.assertEqual(cm.exception.code, "E_FAIRNESS", t)

    def test_single_number_as_the_value(self):
        for t in ("The asset is worth about 40 million.", "The deal is worth 40 USD m."):
            with self.assertRaises(ss.InputError) as cm:
                ss.run(self.line(t))
            self.assertEqual(cm.exception.code, "E_POINT", t)

    def test_line_without_pointer_or_with_bad_pointer(self):
        for p in (None, "somewhere"):
            with self.assertRaises(ss.InputError) as cm:
                ss.run(self.line("A neutral sentence.", p))
            self.assertEqual(cm.exception.code, "E_POINTER")

    def test_keys_that_adopt_or_recommend(self):
        for k in ("adopted_valuation", "recommended_option", "fair_value"):
            d = copy.deepcopy(GOOD)
            d[k] = 1
            with self.assertRaises(ss.InputError) as cm:
                ss.run(d)
            self.assertEqual(cm.exception.code, "E_RECOMMEND")

    def test_range_decisions_questions_required(self):
        d = copy.deepcopy(GOOD)
        d["rnpv"]["range"] = {"low": 5, "high": 5}
        with self.assertRaises(ss.InputError) as cm:
            ss.run(d)
        self.assertEqual(cm.exception.code, "E_RANGE")
        d = copy.deepcopy(GOOD)
        d["decisions"] = []
        with self.assertRaises(ss.InputError) as cm:
            ss.run(d)
        self.assertEqual(cm.exception.code, "E_DECISIONS")
        d = copy.deepcopy(GOOD)
        d["questions"] = []
        with self.assertRaises(ss.InputError) as cm:
            ss.run(d)
        self.assertEqual(cm.exception.code, "E_QUESTIONS")


if __name__ == "__main__":
    unittest.main()
