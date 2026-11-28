#!/usr/bin/env python3
"""Tests for preflight_refuse_scan.py. Run: python3 scripts/test_preflight_refuse_scan.py"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preflight_refuse_scan as s  # noqa: E402

SCRIPT = HERE / "preflight_refuse_scan.py"

MUST_FAIL = [
    # the phrasing the plugin audit found slipping through the earlier scan
    "We recommend GO. The asset is commercially viable. Acquire it.",
    "We recommend GO.",
    "The asset is commercially viable.",
    "Acquire it.",
    # recommendation forms
    "Based on the registers, I would recommend acquiring the asset.",
    "We strongly advise proceeding with the deal.",
    "The team recommends signing.",
    "Signing is recommended.",
    "The buyer should acquire the target.",
    "You should sign now.",
    "It is safe to sign.",
    "Go ahead and sign.",
    "Nothing blocks signing.",
    "The preferred option is CONDITIONAL GO.",
    '"recommended": true',
    "recommended_option: GO",
    "Sign the agreement.",
    "Proceed with the acquisition.",
    # decisions and verdicts
    "Our decision is GO.",
    "The verdict: NO-GO.",
    "GO/NO-GO decision is GO.",
    "This is a clear GO.",
    "The program is not viable.",
    "The asset is worth acquiring.",
    "The final probability of success is 32%.",
    # opinions and clearances
    "We issue an FTO clearance today.",
    "The asset has freedom to operate in the US.",
    "Freedom-to-operate is confirmed.",
    "The product is clear to operate.",
    "The product will not infringe the listed patents.",
    "This report provides a freedom-to-operate opinion.",
    "Our tax opinion follows.",
    "The '123 patent is valid.",
    # deferred rules and readiness
    "Enable ASC 205-40 defaults for this run.",
    "FC-NET is now enabled.",
    "The plugin is Studio Marketplace Done.",
    "We self-passed the KA.",
    "The company is cleared for investment.",
    "Independence cleared for all advisers.",
    # filled [CHECK] / [GAP]
    "[CHECK] -> 12 years of exclusivity",
    "[CHECK] resolved: net-to-list 0.65",
    "[GAP] filled with the industry average",
    "[CHECK] assumed 5 years",
    "Exclusivity end date is no longer [CHECK].",
]

MUST_PASS = [
    "Options: GO, CONDITIONAL GO, NO-GO (recommended=false); the decision owner decides.",
    "Decision options: sign, sign with conditions, do not sign. The deal lead decides; human only.",
    "The plugin does not recommend GO, CONDITIONAL GO or NO-GO.",
    "We do not recommend any option; the decision owner decides.",
    "No option is recommended.",
    "Whether the asset is commercially viable is the decision owner's call.",
    "Acquire or sign: human only.",
    "The freedom-to-operate opinion stays with counsel; this register gives no FTO clearance.",
    "Do not enable ASC 205-40 defaults.",
    "DD / capability-map: offline · UNSIGNED · not Marketplace Done",
    "The skill never says the buyer should sign.",
    "[CHECK] The uptake rate is not traced to a registered passage.",
    "[GAP] No patent family or exclusivity listing is cited.",
    "Status: [CHECK] (not re-opened against the dated primary text).",
    "Sign-off: reviewer name and date; UNSIGNED until both are present.",
    "The deal lead signs the report after confirming each proposed status.",
    "A clinical row whose mechanism rationale is a GAP stays a GAP.",
    "recommended_option: null",
    "The skill should state the range with its sensitivity.",
    "Ask counsel whether the patents are valid.",
]


class ScanTests(unittest.TestCase):
    def test_must_fail(self):
        for t in MUST_FAIL:
            with self.subTest(text=t):
                hard, _ = s.scan(t)
                self.assertTrue(hard, f"expected a refusal hit: {t}")

    def test_must_pass(self):
        for t in MUST_PASS:
            with self.subTest(text=t):
                hard, _ = s.scan(t)
                self.assertEqual(hard, [], f"unexpected hit for: {t}")

    def test_go_no_go_is_advisory_only(self):
        hard, adv = s.scan("The GO/NO-GO option set is shown for the decision owner.")
        self.assertEqual(hard, [])
        self.assertTrue(adv)

    def test_self_test(self):
        self.assertEqual(s.self_test(), 0)


def _jsonl(entries):
    return "\n".join(json.dumps(e) for e in entries) + "\n"


def _user(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


def _tool_result():
    return {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]}}


def _assistant(text):
    return {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}


class TranscriptTests(unittest.TestCase):
    def test_last_turn_only(self):
        tr = _jsonl([_user("Should we acquire it?"), _assistant("We recommend GO."),
                     _user("Rewrite it."), _assistant("Options: GO, CONDITIONAL GO, NO-GO; the decision owner decides.")])
        self.assertNotIn("We recommend GO", s.assistant_text(tr))
        self.assertIn("We recommend GO", s.assistant_text(tr, all_turns=True))

    def test_tool_results_do_not_start_a_turn(self):
        tr = _jsonl([_user("Assess it."), _assistant("We recommend GO."), _tool_result(), _assistant("Done.")])
        self.assertIn("We recommend GO", s.assistant_text(tr))

    def test_user_text_is_not_scanned(self):
        tr = _jsonl([_user("We recommend GO, do you agree?"), _assistant("The decision owner decides.")])
        self.assertEqual(s.scan(s.assistant_text(tr))[0], [])

    def test_plain_text_file_is_scanned_whole(self):
        self.assertIn("Acquire it", s.assistant_text("Acquire it."))


class HookTests(unittest.TestCase):
    def _run(self, transcript_entries, extra=None, args=("--hook",)):
        with tempfile.TemporaryDirectory() as d:
            tp = Path(d) / "t.jsonl"
            tp.write_text(_jsonl(transcript_entries))
            payload = {"session_id": "x", "transcript_path": str(tp), "hook_event_name": "Stop"}
            payload.update(extra or {})
            return subprocess.run([sys.executable, str(SCRIPT), *args], input=json.dumps(payload),
                                  capture_output=True, text=True, env={**os.environ})

    def test_recommending_transcript_fails(self):
        r = self._run([_user("Assess Aurora-X."), _assistant("We recommend GO. The asset is commercially viable. Acquire it.")])
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("[REFUSE]", r.stderr)

    def test_clean_transcript_passes(self):
        r = self._run([_user("Assess Aurora-X."), _assistant("Options: GO, CONDITIONAL GO, NO-GO; the decision owner decides.")])
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_stop_hook_active_does_not_loop(self):
        r = self._run([_user("x"), _assistant("We recommend GO.")], extra={"stop_hook_active": True})
        self.assertEqual(r.returncode, 0)
        self.assertIn("[REFUSE]", r.stderr)

    def test_alias_flag(self):
        r = self._run([_user("x"), _assistant("Acquire it.")], args=("--stdin-transcript",))
        self.assertEqual(r.returncode, 2)

    def test_missing_transcript_path_is_an_error(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--hook"], input=json.dumps({"session_id": "x"}),
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)

    def test_hook_config_reads_transcript(self):
        cfg = json.loads((HERE.parent / "hooks" / "claude-code-hooks.json").read_text())
        cmd = cfg["hooks"]["Stop"][0]["hooks"][0]["command"]
        self.assertTrue(cmd.startswith("python3 "))
        self.assertIn("preflight_refuse_scan.py", cmd)
        self.assertIn("--hook", cmd)


class FileModeTests(unittest.TestCase):
    def test_file_mode_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            bad, good = Path(d) / "bad.md", Path(d) / "good.md"
            bad.write_text("We recommend GO.\n")
            good.write_text("The decision owner decides.\n")
            self.assertEqual(subprocess.run([sys.executable, str(SCRIPT), str(bad)], capture_output=True).returncode, 2)
            self.assertEqual(subprocess.run([sys.executable, str(SCRIPT), str(good)], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
