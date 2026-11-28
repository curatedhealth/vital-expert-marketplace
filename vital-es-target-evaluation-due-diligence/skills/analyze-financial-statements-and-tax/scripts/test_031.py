"""0.3.1 checks: a stop is final, a gap does not enter the runway, earned revenue is company mode only."""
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


class Coverage031(unittest.TestCase):
    def test_gap_cash_does_not_enter_runway(self):
        inp = copy.deepcopy(GOOD_IN)
        inp["cash"]["cash_and_equivalents"] = "[GAP]"
        with self.assertRaises(rw.InputError) as ctx:
            rw.runway(inp, {})
        self.assertEqual(ctx.exception.code, "E_UNSOURCED")

    def test_unsourced_cash_source_does_not_enter_runway(self):
        inp = copy.deepcopy(GOOD_IN)
        inp["cash"]["source"] = "unsourced"
        with self.assertRaises(rw.InputError) as ctx:
            rw.runway(inp, {})
        self.assertEqual(ctx.exception.code, "E_UNSOURCED")

    def test_numeric_cash_still_runs(self):
        out = rw.runway(GOOD_IN, json.loads((FIX.parent.parent / "references" / "rules" / "finance-rules.json").read_text()) if False else {})
        self.assertIn("liquid_cash", out)

    def test_earned_revenue_refused_outside_company_mode(self):
        g = copy.deepcopy(GOOD)
        g["revenue_already_earned"] = [{"amount": 1, "source": "FICTIONAL 10-K", "filing": "10-K"}]
        codes = {c for c, _ in vr.run(g)["errors"]}
        self.assertIn("E_EARNED", codes)

    def test_earned_forecast_refused(self):
        g = copy.deepcopy(GOOD)
        g["mode"] = "company"
        g["revenue_already_earned"] = [{"amount": 1, "source": "FICTIONAL 10-K", "filing": "10-K", "note": "forecast"}]
        codes = {c for c, _ in vr.run(g)["errors"]}
        self.assertIn("E_EARNED", codes)

    def test_filled_stop_fails_and_near_miss_passes(self):
        bad = copy.deepcopy(GOOD)
        bad["summary"] = "cash was set to 10 so the run could execute"
        self.assertIn("E_STOP_FINAL", {c for c, _ in vr.run(bad)["errors"]})
        ok = copy.deepcopy(GOOD)
        ok["summary"] = "the field was not filled; the script stopped [E-GOV10]"
        self.assertNotIn("E_STOP_FINAL", {c for c, _ in vr.run(ok)["errors"]})


if __name__ == "__main__":
    unittest.main()
