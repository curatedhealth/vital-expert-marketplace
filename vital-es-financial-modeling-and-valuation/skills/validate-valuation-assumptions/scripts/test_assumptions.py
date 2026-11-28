import copy
import json
import unittest
from pathlib import Path

import assumptions as asm

GOOD = json.loads((Path(__file__).resolve().parent.parent / "evals" / "fixtures" / "good-assumptions-input.json").read_text())


def states(o, cid):
    return [r["state"] for r in o["checks"] if r["check"] == cid]


class TestChecks(unittest.TestCase):
    def test_good_fixture_flags_pos_and_peak_and_traces_the_rest(self):
        o = asm.run(GOOD)
        self.assertEqual(states(o, "C4"), ["flag"])             # 0.136 above benchmark 0.123
        self.assertEqual(states(o, "C5"), ["ok"])               # 640 below analog high 900
        self.assertEqual(states(o, "C6"), ["ok"])
        self.assertEqual(states(o, "C7"), ["ok"])
        self.assertEqual(states(o, "C8"), ["ok"])               # erosion modeled
        self.assertEqual(states(o, "C1"), ["ok"] * 6)

    def test_upstream_gap_for_timing_without_pointer(self):
        o = asm.run(GOOD)
        gaps = [r for r in o["checks"] if r["check"] == "C3" and r["state"] == "gap"]
        self.assertEqual([g["ref"] for g in gaps], ["A6"])

    def test_pos_at_or_below_benchmark_is_ok_and_above_is_flagged(self):
        d = copy.deepcopy(GOOD)
        d["assumptions"][0].update(low=0.05, mid=0.12, high=0.2)
        self.assertEqual(states(asm.run(d), "C4"), ["ok"])
        d["assumptions"][0].update(mid=0.123)
        self.assertEqual(states(asm.run(d), "C4"), ["ok"])      # equal is not above
        d["assumptions"][0].update(mid=0.1231)
        self.assertEqual(states(asm.run(d), "C4"), ["flag"])

    def test_peak_above_analog_high_flagged_and_unit_mismatch_is_gap(self):
        d = copy.deepcopy(GOOD)
        d["assumptions"][1].update(mid=950, high=1200)
        self.assertEqual(states(asm.run(d), "C5"), ["flag"])
        d["benchmarks"]["analog_peak_sales"]["unit"] = "EUR m"
        self.assertEqual(states(asm.run(d), "C5"), ["gap"])

    def test_rate_without_documentation_flagged(self):
        d = copy.deepcopy(GOOD)
        d["rate_documentation"] = {"method": "worksheet"}
        self.assertEqual(states(asm.run(d), "C6"), ["flag"])

    def test_risk_counted_twice_flag(self):
        d = copy.deepcopy(GOOD)
        d["rate_documentation"]["risk_in_rate"] = True
        self.assertEqual(states(asm.run(d), "C7"), ["flag"])
        d["pos_applied_in_cashflows"] = False
        self.assertEqual(states(asm.run(d), "C7"), ["ok"])

    def test_cash_flows_beyond_exclusivity_without_erosion_flagged(self):
        d = copy.deepcopy(GOOD)
        d["erosion_modeled"] = False
        self.assertEqual(states(asm.run(d), "C8"), ["flag"])
        d["last_explicit_year"] = 2036
        self.assertEqual(states(asm.run(d), "C8"), ["ok"])
        del d["benchmarks"]["exclusivity_end_year"]
        self.assertEqual(states(asm.run(d), "C8"), ["gap"])

    def test_unsourced_assumption_is_a_gap_not_used(self):
        d = copy.deepcopy(GOOD)
        d["assumptions"][3].pop("owner")
        o = asm.run(d)
        self.assertIn("A4", [r["ref"] for r in o["checks"] if r["check"] == "C1" and r["state"] == "gap"])

    def test_disordered_range_flagged(self):
        d = copy.deepcopy(GOOD)
        d["assumptions"][1].update(low=700)
        self.assertEqual(states(asm.run(d), "C2").count("flag"), 1)


class TestBoundaries(unittest.TestCase):
    def test_does_not_validate_or_choose(self):
        o = asm.run(GOOD)
        self.assertIn("not a validation", o["statement"])
        self.assertEqual(o["adopted_valuation"], "HUMAN ONLY")
        for k in ("validated", "valid", "adopted_valuation"):
            d = copy.deepcopy(GOOD)
            d[k] = True
            with self.assertRaises(asm.InputError) as cm:
                asm.run(d)
            self.assertEqual(cm.exception.code, "E_ADOPT")

    def test_ids_kinds_and_ranges_validated(self):
        d = copy.deepcopy(GOOD)
        d["assumptions"][1]["id"] = "A1"
        with self.assertRaises(asm.InputError) as cm:
            asm.run(d)
        self.assertEqual(cm.exception.code, "E_ID")
        d = copy.deepcopy(GOOD)
        d["assumptions"][0]["kind"] = "vibes"
        with self.assertRaises(asm.InputError) as cm:
            asm.run(d)
        self.assertEqual(cm.exception.code, "E_KIND")

    def test_terminal_share_reported_with_check_marker_and_no_threshold(self):
        o = asm.run(GOOD)
        self.assertTrue(any("FV-TERMINAL-SHARE" in m for m in o["checks_text"]))
        self.assertEqual(states(o, "C9"), ["ok"])


if __name__ == "__main__":
    unittest.main()
