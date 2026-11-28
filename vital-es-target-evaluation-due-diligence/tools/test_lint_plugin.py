#!/usr/bin/env python3
"""Tests for lint_plugin.py. Run: python3 tools/test_lint_plugin.py"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lint_plugin as L  # noqa: E402

ROOT = HERE.parent


class StatusVocabulary(unittest.TestCase):
    def test_allowed(self):
        for c in ["VERIFIED", "VERIFIED (re-opened)", "VERIFIED (re-opened; PRACTITIONER analog)", "CORRECTED",
                  "PARTIAL", "PARTIAL - summary only", "PARTIAL — dual-read pending", "UNVERIFIED", "[CHECK]",
                  "[CHECK] not re-opened", "[GAP] no source found", "**VERIFIED**", "VERIFIED, page 12"]:
            with self.subTest(c=c):
                self.assertTrue(L.status_ok(c))

    def test_rejected(self):
        for c in ["VERIFIED-REOPENED", "SUMMARY-ONLY", "current", "READ on the cited pages", "dual-read",
                  "VERIFIEDX", "ENGINEERING RULE", "", "Verified"]:
            with self.subTest(c=c):
                self.assertFalse(L.status_ok(c))

    def test_engineering_rule_only_in_grounding(self):
        self.assertTrue(L.status_ok("ENGINEERING RULE", L.GROUNDING_EXTRA))
        self.assertFalse(L.status_ok("ENGINEERING RULE"))

    def test_status_column_only(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "ms.md"
            p.write_text("| Id | Standard | Status |\n|---|---|---|\n| M1 | x | VERIFIED |\n| M2 | y | SUMMARY-ONLY |\n\n"
                         "| Id | Note |\n|---|---|\n| N1 | current |\n")
            out = L.status_column_findings(p, "ms")
            self.assertEqual(len(out), 1)
            self.assertIn("SUMMARY-ONLY", out[0])


class Readme(unittest.TestCase):
    GOOD = ("# Title\n\n## Status\nDraft.\n\n## Tier\nFull\n\n## Known-answer status\nx\n\n## Depends on\nx\n\n"
            "## Not covered\nx\n\n## [CHECK] means\nx\n")

    def test_good(self):
        self.assertEqual(L.readme_findings(self.GOOD), [])

    def test_words_in_prose_are_not_headings(self):
        prose = "Status: Draft. Tier Full. Depends on atoms. Not covered: x. [CHECK] means y. Back-test pending."
        self.assertEqual(len(L.readme_findings(prose)), 6)

    def test_back_test_or_known_answer(self):
        self.assertEqual(L.readme_findings(self.GOOD.replace("Known-answer status", "Back-test status")), [])
        self.assertTrue(L.readme_findings(self.GOOD.replace("## Known-answer status", "## Tests")))

    def test_release_state_of_readme(self):
        self.assertEqual(L.release_state_of_readme("## Status\n\nRelease state: Draft (version 0.2.0).\n"), "draft")
        self.assertEqual(L.release_state_of_readme("**Status:** Pilot. Back-test run 4 passed"), "pilot")
        self.assertIsNone(L.release_state_of_readme("nothing here"))

    def test_real_readme(self):
        readme = (ROOT / "README.md").read_text()
        self.assertEqual(L.readme_findings(readme), [])
        pj = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(L.release_state_of_readme(readme), pj["release_state"].lower())


class PluginJson(unittest.TestCase):
    BASE = {"name": "vital-es-x", "version": "0.2.0", "release_state": "Draft", "description": "d", "tier": "Full",
            "capability_code": "CF-01", "domain": "d", "depends_on": ["vital-core-atoms"], "generated_by": "g"}

    def test_good(self):
        self.assertEqual(L.plugin_json_findings(dict(self.BASE)), [])

    def test_missing_and_bad_values(self):
        pj = dict(self.BASE)
        del pj["generated_by"]
        pj.update(release_state="Done", tier="Gold", depends_on=[], version="0.1.2-on-dd-e2e", tier_proof_status="x")
        out = " ".join(L.plugin_json_findings(pj))
        for need in ("generated_by", "release_state 'Done'", "tier 'Gold'", "vital-core-atoms", "0.1.2-on-dd-e2e", "tier_proof_status"):
            self.assertIn(need, out)

    def test_folder_name(self):
        self.assertTrue(L.plugin_json_findings(dict(self.BASE), "vital-es-other"))
        self.assertEqual(L.plugin_json_findings(dict(self.BASE), "work"), [])

    def test_unknown_keys_are_notes(self):
        pj = dict(self.BASE, userConfig={}, oddkey=1)
        self.assertEqual(L.plugin_json_unknown_keys(pj), ["oddkey"])

    def test_real_plugin_json(self):
        pj = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(L.plugin_json_findings(pj), [])


def make(d, files):
    for rel, text in files.items():
        p = Path(d) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)


class Hygiene(unittest.TestCase):
    def test_flags(self):
        with tempfile.TemporaryDirectory() as d:
            make(d, {"a.md": "see diligence/HONEST_GAP_REGISTER.md", "b.md": "docs/due_diligence/BUILD_LOG.md",
                     "c.py": "p = '/Users/someone/repo'", "d.md": "evals/known-answer/runs/v9", "e.md": "GRADE_SHEET.md",
                     "f.md": "EXAMPLES_REAL_PRECEDENTS", "g.md": "diligence/smoke-archive/x"})
            (Path(d) / "scripts" / "__pycache__").mkdir(parents=True)
            (Path(d) / "scripts" / "__pycache__" / "m.cpython-313.pyc").write_bytes(b"x")
            out = " ".join(L.hygiene_findings(Path(d)))
            for need in ("a.md", "b.md", "c.py", "d.md", "e.md", "f.md", "g.md", "stray cache"):
                self.assertIn(need, out)

    def test_near_misses_pass(self):
        with tempfile.TemporaryDirectory() as d:
            make(d, {"a.md": "plugin_folder mcps/due_diligence/plugin/vital-es-target-evaluation-due-diligence/",
                     "b.md": "examples/due-diligence-handoff/ and vital-es-target-evaluation-due-diligence/skills",
                     "c.md": "kept outside the plugin by the publisher", "d.md": "/Userspace; /homepage; https://example.org/home/x",
                     "e.py": "re.search(r'legal\\s+opinion:\\s*(compliant)', t)", "f.md": "ratio 3:1; time 10:30; a:b"})
            self.assertEqual(L.hygiene_findings(Path(d)), [])

    def test_absolute_paths_all_roots(self):
        cases = {"h.md": "see /home/someone/w/brief.md", "r.md": "/root/.cache/x", "t.md": "written to /tmp/run1/out.json",
                 "u.md": "/Users/someone/repo", "w1.md": "C:\\Users\\someone\\repo", "w2.md": "D:\\work\\plugin\\x.md",
                 "w3.md": "E:/data/files/x.json"}
        for name, text in cases.items():
            with tempfile.TemporaryDirectory() as d:
                make(d, {name: text})
                out = " ".join(L.hygiene_findings(Path(d)))
                self.assertIn("absolute local path", out, name)
                self.assertIn(name, out)

    def test_absolute_path_in_frozen_record_is_still_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            make(d, {"k/rec.md": "- /home/someone/w/brief.md", "k/CHECKSUMS.freeze.sha256": "abc  ./rec.md\n"})
            self.assertIn("absolute local path", " ".join(L.hygiene_findings(Path(d))))

    def test_leakage(self):
        with tempfile.TemporaryDirectory() as d:
            make(d, {"a.md": "Fictional Aurora-X and SECRETCO"})
            self.assertTrue(L.hygiene_findings(Path(d), ["secretco"]))


class Commands(unittest.TestCase):
    def test_shape(self):
        with tempfile.TemporaryDirectory() as d:
            make(d, {"commands/dd-a.md": "---\ncommand: /dd-a\nargs: [x]\nintake: i\nmission: m\n---\nbody\n",
                     "commands/dd-b.md": "---\nname: dd-b\ndescription: x\n---\nbody\n",
                     "commands/dd-c.md": "no frontmatter\n",
                     "commands/dd-d.md": "---\ncommand: /dd-d\nargs: []\nintake: i\nmission: m\ntool: tools/missing.py\n---\n"})
            out = " ".join(L.command_findings(Path(d)))
            self.assertNotIn("dd-a.md", out)
            self.assertIn("dd-b.md: frontmatter lacks 'command'", out)
            self.assertIn("dd-c.md", out)
            self.assertIn("tools/missing.py", out)

    def test_real_commands(self):
        self.assertEqual(L.command_findings(ROOT), [])


class Hooks(unittest.TestCase):
    def test_python3_and_hook_flag(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "\"${CLAUDE_PLUGIN_ROOT}/scripts/preflight_refuse_scan.py\" --stdin-transcript"}]}]}}
            make(d, {"hooks/claude-code-hooks.json": json.dumps(cfg)})
            out = " ".join(L.hook_findings(Path(d)))
            self.assertIn("python3", out)
            self.assertIn("--hook", out)

    def test_real_hooks(self):
        self.assertEqual(L.hook_findings(ROOT), [])


class Agent(unittest.TestCase):
    def test_missing_skill_and_executors(self):
        owns = "\n".join(f"  - {s}" for s in L.FULL if s != "forecast-revenue-and-price-ranges")
        with tempfile.TemporaryDirectory() as d:
            make(d, {"agents/a.md": f"---\nname: a\nlevel: AL03\ncapability: c\nowns_competencies:\n{owns}\nhuman_gates: [x]\n---\n# System prompt\n"})
            out = " ".join(L.agent_findings(Path(d)))
            self.assertIn("forecast-revenue-and-price-ranges", out)
            self.assertIn("executors missing", out)

    def test_real_agent(self):
        self.assertEqual(L.agent_findings(ROOT), [])


class Stubs(unittest.TestCase):
    def test_markers(self):
        with tempfile.TemporaryDirectory() as d:
            make(d, {"a.json": '{"_factory_stub": true}', "b.md": "---\nx: 1\n---\n<!-- factory:stub -->\nDRAFT STUB", "c.py": "# factory:stub\n",
                     "d.md": "real content"})
            self.assertEqual(L.stub_files(Path(d)), ["a.json", "b.md", "c.py"])

    def test_backtest_label_stub(self):
        self.assertIn("evals/backtest/labels.frozen.json", L.stub_files(ROOT))


if __name__ == "__main__":
    unittest.main(verbosity=1)
