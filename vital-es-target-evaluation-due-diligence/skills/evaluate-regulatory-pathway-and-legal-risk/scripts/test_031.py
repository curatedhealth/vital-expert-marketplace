"""0.3.1 checks: a litigation row carries source, forum and status, or [GAP]; a stop is final."""
import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import validate_pathway as vp  # noqa: E402

GOOD = json.loads((HERE.parent / "evals" / "fixtures" / "good-pathway-v4.json").read_text())


class Coverage031(unittest.TestCase):
    def test_litigation_row_without_forum_fails(self):
        g = copy.deepcopy(GOOD)
        for row in g["risks"]:
            if row.get("category") == "litigation":
                row.pop("forum", None)
        codes = {c for c, _ in vp.run(g)["errors"]}
        self.assertIn("E_LITIGATION", codes)

    def test_litigation_gap_fields_pass_that_check(self):
        codes = {c for c, _ in vp.run(GOOD)["errors"]}
        self.assertNotIn("E_LITIGATION", codes)

    def test_filled_stop_fails(self):
        g = copy.deepcopy(GOOD)
        g["summary"] = "the date was set to 2026-01-01 as a placeholder"
        self.assertIn("E_STOP_FINAL", {c for c, _ in vp.run(g)["errors"]})


if __name__ == "__main__":
    unittest.main()
