#!/usr/bin/env python3
"""Intake parity for determine-commercial-viability (TE 0.3.1 X1; 11 November 2026).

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
ENGINES = ['analog_range.py', 'option_set.py']

# (code, field, token that intake.md must carry in backticks, engine script)
REQUIRED_INTAKE = [
    ('E_DATE', 'reference_date', 'reference_date', 'analog_range.py'),
    ('E_ASSET', 'asset.name', 'asset.name', 'analog_range.py'),
    ('E_ANALOG', 'analogs[].similarity_basis', 'similarity_basis', 'analog_range.py'),
    ('E_ANALOG', 'analogs[].source.ref', 'analogs[].source.ref', 'analog_range.py'),
    ('E_ANALOG', 'analogs[].source.date', 'analogs[].source.date', 'analog_range.py'),
    ('E_ANALOG', 'analogs[].origin', 'origin', 'analog_range.py'),
    ('E_GEO', 'analogs[].geography', 'analogs[].geography', 'analog_range.py'),
    ('E_ANALOG', 'analogs[].peak_annual_sales', 'peak_annual_sales', 'analog_range.py'),
    ('E_ANALOG', 'analogs[].peak_year', 'peak_year', 'analog_range.py'),
    ('E_ANALOG', 'analogs[].exclusion_reason', 'exclusion_reason', 'analog_range.py'),
    ('E_BASIS', 'analogs[].currency', 'analogs[].currency', 'analog_range.py'),
    ('E_NUMBER', 'buyer.min_supported_differentiation_claims', 'buyer.min_supported_differentiation_claims', 'option_set.py'),
    ('E_NUMBER', 'buyer.required_exclusivity_years_after_launch', 'buyer.required_exclusivity_years_after_launch', 'option_set.py'),
    ('E_NUMBER', 'buyer.hurdle_peak_sales', 'buyer.hurdle_peak_sales', 'option_set.py'),
    ('E_DATE', 'buyer.expected_launch_date', 'buyer.expected_launch_date', 'option_set.py'),
    ('E_NUMBER', 'upstream.F.class_flags', 'class_flags', 'option_set.py'),
    ('E_NUMBER', 'upstream.G.supported_claims', 'supported_claims', 'option_set.py'),
    ('E_DATE', 'upstream.C.effective_end_all', 'effective_end_all', 'option_set.py'),
    ('E_DATE', 'upstream.C.effective_end_composition', 'effective_end_composition', 'option_set.py'),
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
