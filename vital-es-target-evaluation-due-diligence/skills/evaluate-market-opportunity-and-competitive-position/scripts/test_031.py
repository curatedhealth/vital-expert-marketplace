"""0.3.1 checks: patient burden needs a passage id; a stop is final."""
import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import validate_register as vr  # noqa: E402

REG = json.loads((HERE.parent / "evals" / "fixtures" / "good-register-v3.json").read_text())


class Coverage031(unittest.TestCase):
    def test_patient_burden_without_passage_fails(self):
        g = copy.deepcopy(REG)
        g["summary"] = "FICTIONAL patient burden is high"
        self.assertIn("E_BURDEN", {c for c, _ in vr.run(g)["errors"]})

    def test_patient_burden_with_passage_passes_that_check(self):
        g = copy.deepcopy(REG)
        g["summary"] = "FICTIONAL patient burden is described in the cited passage (VP-G-001)"
        self.assertNotIn("E_BURDEN", {c for c, _ in vr.run(g)["errors"]})

    def test_filled_stop_fails(self):
        g = copy.deepcopy(REG)
        g["summary"] = "a date was entered as most_likely so the run could execute"
        self.assertIn("E_STOP_FINAL", {c for c, _ in vr.run(g)["errors"]})


if __name__ == "__main__":
    unittest.main()
