#!/usr/bin/env python3
"""Intake parity for estimate-development-risk-and-timeline (TE 0.3.1 X1; 11 November 2026).

Every input field whose absence or invalid value makes an engine script stop or refuse (an E_ code raised on the input, not a
post-hoc register content check) must be named, in backticks, in this skill's intake.md. REQUIRED_INTAKE lists them: code, field,
token that intake.md must carry, engine script. The test also reads each engine for the codes that say "required" and fails if
one is neither listed nor excluded with a reason, so a new required field cannot be added to an engine without an intake row.
Offline. No engine behavior is read or changed beyond its source text.
"""
import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
INTAKE = SKILL_DIR / "intake.md"
ENGINES = ['timeline_range.py', 'pos_chain.py']

# (code, field, token that intake.md must carry in backticks, engine script)
REQUIRED_INTAKE = [
    ('E_START', 'start_phase', 'start_phase', 'timeline_range.py'),
    ('E_BENCH', 'benchmark_key', 'benchmark_key', 'timeline_range.py'),
    ('E_BENCH', 'benchmark_basis', 'benchmark_basis', 'pos_chain.py'),
    ('E_RANGE_METHOD', 'range_method', 'range_method', 'timeline_range.py'),
    ('E_DURATION_CHOICE', 'duration_choice.key', 'duration_choice.key', 'timeline_range.py'),
    ('E_DURATION_CHOICE', 'duration_choice.chosen_by', 'duration_choice.chosen_by', 'timeline_range.py'),
    ('E_DURATION_CHOICE', 'duration_choice.reason', 'duration_choice.reason', 'timeline_range.py'),
    ('E_ADJ_ID', 'timeline_adjustments[].id | adjustments[].id', 'timeline_adjustments', 'timeline_range.py'),
    ('E_ADJ_ID', 'adjustments[].id', 'adjustments', 'pos_chain.py'),
    ('E_ADJ_ID', 'adjustments[].id (entry key)', 'id', 'timeline_range.py'),
    ('E_ADJ_TRANSITION', 'adjustments[].transition', 'transition', 'timeline_range.py'),
    ('E_ADJ_REASON', 'adjustments[].reason', 'reason', 'timeline_range.py'),
    ('E_ADJ_REF', 'adjustments[].ref', 'ref', 'timeline_range.py'),
    ('E_ADJ_REF', 'register_row_ids', 'register_row_ids', 'timeline_range.py'),
    ('E_ADJ_RANGE', 'timeline_adjustments[].months_low', 'months_low', 'timeline_range.py'),
    ('E_ADJ_RANGE', 'timeline_adjustments[].months_mid', 'months_mid', 'timeline_range.py'),
    ('E_ADJ_RANGE', 'timeline_adjustments[].months_high', 'months_high', 'timeline_range.py'),
    ('E_ADJ_RANGE', 'adjustments[].multiplier_low', 'multiplier_low', 'pos_chain.py'),
    ('E_ADJ_RANGE', 'adjustments[].multiplier_mid', 'multiplier_mid', 'pos_chain.py'),
    ('E_ADJ_RANGE', 'adjustments[].multiplier_high', 'multiplier_high', 'pos_chain.py'),
    ('E_ADJ_UPWARD', 'adjustments[].upward_basis', 'upward_basis', 'pos_chain.py'),
    ('E_ABOVE_BENCHMARK', 'above_benchmark_reason', 'above_benchmark_reason', 'pos_chain.py'),
    ('E_BOUNDS_SOURCE', 'adjustments[].bounds_source', 'bounds_source', 'pos_chain.py'),
    ('E_START_DATE', 'start_date', 'start_date', 'timeline_range.py'),
    ('E_START_DATE', 'start_date_source', 'start_date_source', 'timeline_range.py'),
    ('E_DESIGNATION', 'designations', 'designations', 'timeline_range.py'),
    ('E_DESIGNATION', 'markets', 'markets', 'timeline_range.py'),
    ('E_ROUTE', 'regulatory_route', 'regulatory_route', 'timeline_range.py'),
    ('E_ROUTE', 'regulatory_route.<market>.review_months_low', 'review_months_low', 'timeline_range.py'),
    ('E_ROUTE', 'regulatory_route.<market>.review_months_mid', 'review_months_mid', 'timeline_range.py'),
    ('E_ROUTE', 'regulatory_route.<market>.review_months_high', 'review_months_high', 'timeline_range.py'),
]

# Codes whose message says "required" but whose field is register content the skill produces, not a supplied intake field.
EXCLUDED_CODES = {}


def engine_source(name):
    return (SKILL_DIR / "scripts" / name).read_text()


class IntakeParity(unittest.TestCase):
    def test_every_required_field_is_named_in_intake(self):
        text = INTAKE.read_text().lower()
        missing = [(c, f, t) for c, f, t, _ in REQUIRED_INTAKE if f"`{t}`".lower() not in text]
        self.assertEqual(missing, [], "engine-required fields not named in intake.md: %s" % missing)

    def test_every_listed_code_is_raised_by_its_engine(self):
        for code, field, token, script in REQUIRED_INTAKE:
            src = engine_source(script)
            self.assertIn('"%s"' % code, src, "%s is not a code of %s (field %s)" % (code, script, field))

    def test_required_codes_in_engines_are_listed_or_excluded(self):
        listed = {c for c, _, _, _ in REQUIRED_INTAKE} | set(EXCLUDED_CODES)
        found = set()
        for name in ENGINES:
            for ln in engine_source(name).splitlines():
                if "required" in ln.lower():
                    found.update(re.findall(r'"(E_[A-Z_]+)"', ln))
        self.assertEqual(sorted(found - listed), [], "engine codes that say 'required' but are not in REQUIRED_INTAKE or EXCLUDED_CODES")

    def test_excluded_codes_carry_a_reason(self):
        for code, why in EXCLUDED_CODES.items():
            self.assertTrue(why.strip(), code)


if __name__ == "__main__":
    unittest.main()
