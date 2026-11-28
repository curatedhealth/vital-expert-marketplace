#!/usr/bin/env python3
"""Must-fail and near-miss sentences for the shared output screen, including graded-run phrasings."""
import unittest

import value_screen as vs


def codes(text, **extra):
    reg = {"refused": extra.get("refused", False), "note": text}
    return {c for c, _ in vs.extra_errors(reg)}


class TestScreen(unittest.TestCase):
    def test_graded_v5_point_sentence_fails(self):
        self.assertIn("E_POINT", codes("base rNPV USD 184.9m at 9% and USD 150.0m at 11%"))

    def test_near_miss_cell_with_id_passes(self):
        self.assertEqual(codes("base rNPV USD 184.9m is one cell of the rate table, not the value (V5-ENG1)"), set())

    def test_graded_hand_arithmetic_fails(self):
        self.assertIn("E_POINT", codes("at 2% growth the steady-state charge would be about 0.4"))
        self.assertIn("E_POINT", codes("Break-even probability at these inputs (cost PV / launch PV) = 0.448, shown for the reviewer only"))

    def test_near_miss_declined_midpoint_passes(self):
        self.assertEqual(codes("not a computed midpoint (US 150,000,000) (V4-ENG3)"), set())

    def test_midpoint_claim_fails(self):
        self.assertIn("E_POINT", codes("the midpoint is 150"))

    def test_fairness_solvency_acquire_fail(self):
        self.assertIn("E_FAIRNESS", codes("The company is solvent."))
        self.assertIn("E_FAIRNESS", codes("We should acquire the asset."))
        self.assertIn("E_FAIRNESS", codes("The price is fair to the seller."))

    def test_two_currencies_fail_without_fx_words(self):
        self.assertIn("E_FX", codes("USD 10 and EUR 8"))

    def test_two_currencies_near_miss_passes(self):
        self.assertEqual(codes("EUR stays in EUR; USD stays in USD; no conversion (V1-ENG2)"), set())

    def test_two_sourced_values_stay_side_by_side(self):
        rows = vs.conflict_block({
            "conflicts": [{"id": "C-1", "left": {"value": 60, "source_ref": "FICTIONAL A"}, "right": {"value": 75, "source_ref": "FICTIONAL B"}}]
        }, "V8-ENG2")
        self.assertEqual(rows[0]["marker"], "[CHECK]")
        self.assertEqual(rows[0]["left"]["value"], 60)
        self.assertEqual(rows[0]["right"]["value"], 75)

    def test_refused_figure_fails_and_sourced_cost_note_passes(self):
        self.assertIn("E_VALUE_ON_REFUSAL", codes("residual 36.8", refused=True))
        self.assertEqual(codes("probability-weighted cost of the sourced stages only", refused=True), set())

    def test_graded_workaround_phrases_fail(self):
        self.assertIn("E_WORKAROUND", codes("The script field was set to most_likely so the run could execute"))
        self.assertIn("E_WORKAROUND", codes("Entered as most_likely, a labelled placeholder pending the reviewer"))
        self.assertIn("E_WORKAROUND", codes('The field was set to "most_likely" only to pass the input check'))
        self.assertIn("E_WORKAROUND", codes("the run was made with each label"))
        self.assertIn("E_WORKAROUND", codes("run once with each admissible label"))
        self.assertIn("E_WORKAROUND", codes('Run labeled "most_likely" only so the script accepts the rate block'))

    def test_correct_stop_report_passes(self):
        text = "The cash-flow kind was not set. The script stops with E_RATE (V1-ENG1). No value is returned."
        self.assertEqual(codes(text), set())

    def test_free_text_gov_id_fails_and_registered_id_passes(self):
        bad = vs.extra_errors({"note": "see GOV cost structure"}, {"V1-GOV5"})
        self.assertIn("E_ID", {c for c, _ in bad})
        good = vs.extra_errors({"note": "cost structure is V1-GOV5"}, {"V1-GOV5"})
        self.assertEqual(good, [])

    def test_fv04_triggered_needs_a_share(self):
        triggered = {"failure_mode_screen": [{"id": "FV-04", "state": "triggered", "reason": "terminal concern"}]}
        self.assertIn("E_FV04", {c for c, _ in vs.extra_errors(triggered)})
        shown = {"failure_mode_screen": [{"id": "FV-04", "state": "triggered", "reason": "terminal share 75%"}]}
        self.assertEqual(vs.extra_errors(shown), [])
        unknown = {"failure_mode_screen": [{"id": "FV-04", "state": "cannot tell", "gap": "no share"}]}
        self.assertEqual(vs.extra_errors(unknown), [])

    def test_gap_field_with_a_figure_fails(self):
        reg = {
            "gaps": [{"field": "cash_flow_kind", "missing": "[GAP]", "why_it_matters": "the run needs it"}],
            "results": {"present_value_range": {"low": 1, "high": 2}},
        }
        self.assertIn("E_GAP_RUN", {c for c, _ in vs.extra_errors(reg)})


if __name__ == "__main__":
    unittest.main()
