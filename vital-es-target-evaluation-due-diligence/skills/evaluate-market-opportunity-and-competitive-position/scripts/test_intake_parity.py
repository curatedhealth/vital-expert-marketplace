#!/usr/bin/env python3
"""Intake parity for evaluate-market-opportunity-and-competitive-position (TE 0.3.1 X1; 11 November 2026).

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
ENGINES = ['market_check.py']

# (code, field, token that intake.md must carry in backticks, engine script)
REQUIRED_INTAKE = [
    ('E_DATE', 'reference_date', 'reference_date', 'market_check.py'),
    ('E_ASSET', 'asset.name', 'asset.name', 'market_check.py'),
    ('E_MARKET', 'markets[].market', 'markets[].market', 'market_check.py'),
    ('E_UNIT', 'markets[].population.unit', 'population.unit', 'market_check.py'),
    ('E_YEAR', 'markets[].population.year', 'population.year', 'market_check.py'),
    ('E_YEAR', 'markets[].shares[].year', 'shares[].year', 'market_check.py'),
    ('E_SHARE', 'markets[].shares[].kind', 'shares[].kind', 'market_check.py'),
    ('E_SHARE', 'markets[].shares[].fraction', 'shares[].fraction', 'market_check.py'),
    ('E_PIPELINE', 'pipeline[].source.ref', 'pipeline[].source.ref', 'market_check.py'),
    ('E_PIPELINE', 'pipeline[].source.date', 'pipeline[].source.date', 'market_check.py'),
    ('E_COMPARISON', 'differentiation[].comparison_type', 'differentiation[].comparison_type', 'market_check.py'),
    ('E_BASIS', 'differentiation[].basis[].kind', 'differentiation[].basis[].kind', 'market_check.py'),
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
