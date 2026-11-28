#!/usr/bin/env python3
"""Intake parity for forecast-revenue-and-price-ranges (TE 0.3.1 X1; 11 November 2026).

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
ENGINES = ['forecast_range.py']

# (code, field, token that intake.md must carry in backticks, engine script)
REQUIRED_INTAKE = [
    ('E_ASSET', 'asset.name', 'asset.name', 'forecast_range.py'),
    ('E_DATE', 'reference_date', 'reference_date', 'forecast_range.py'),
    ('E_DATE', 'run_date', 'run_date', 'forecast_range.py'),
    ('E_RANGE', 'horizon_years', 'horizon_years', 'forecast_range.py'),
    ('E_MARKET', 'countries', 'countries', 'forecast_range.py'),
    ('E_MARKET', 'countries[].country', 'countries[].country', 'forecast_range.py'),
    ('E_CURRENCY', 'countries[].currency', 'countries[].currency', 'forecast_range.py'),
    ('E_CURRENCY', 'report_currency', 'report_currency', 'forecast_range.py'),
    ('E_CURRENCY', 'fx (date, source, rates)', 'fx', 'forecast_range.py'),
    ('E_RANGE', 'countries[].launch_year', 'launch_year', 'forecast_range.py'),
    ('E_RANGE', 'countries[].patients', 'patients', 'forecast_range.py'),
    ('E_RANGE', 'countries[].adherence', 'adherence', 'forecast_range.py'),
    ('E_GROWTH', 'countries[].patient_growth', 'patient_growth', 'forecast_range.py'),
    ('E_GROWTH', 'countries[].patient_growth_pct', 'patient_growth_pct', 'forecast_range.py'),
    ('E_UPTAKE', 'countries[].uptake (basis, path)', 'uptake', 'forecast_range.py'),
    ('E_UPTAKE', 'countries[].uptake.hold_after_last_year', 'hold_after_last_year', 'forecast_range.py'),
    ('E_ENTRY', 'countries[].competitor_entries', 'competitor_entries', 'forecast_range.py'),
    ('E_ENTRY', 'countries[].competitor_entries_none_reason', 'competitor_entries_none_reason', 'forecast_range.py'),
    ('E_ENTRY', 'competitor_entries[].pipeline_ref', 'pipeline_ref', 'forecast_range.py'),
    ('E_ENTRY', 'competitor_entries[].source_ref', 'source_ref', 'forecast_range.py'),
    ('E_RANGE', 'competitor_entries[].entry_year', 'entry_year', 'forecast_range.py'),
    ('E_RANGE', 'competitor_entries[].share_loss', 'share_loss', 'forecast_range.py'),
    ('E_PRICE_SOURCE', 'countries[].list_price (source.ref, source.date)', 'list_price', 'forecast_range.py'),
    ('E_RANGE', 'list_price.per_patient_year', 'per_patient_year', 'forecast_range.py'),
    ('E_PRICE_EVENT', 'countries[].price_events (source_ref, set_by)', 'price_events', 'forecast_range.py'),
    ('E_RANGE', 'price_events[].from_year', 'from_year', 'forecast_range.py'),
    ('E_RANGE', 'price_events[].price_change', 'price_change', 'forecast_range.py'),
    ('E_PRICE_EVENT', 'countries[].de_negotiated_amount', 'de_negotiated_amount', 'forecast_range.py'),
    ('E_PRICE_EVENT', 'countries[].us_ira (modality, approval_date)', 'us_ira', 'forecast_range.py'),
    ('E_NET', 'countries[].net_price.set_by', 'net_price', 'forecast_range.py'),
    ('E_NET', 'net_price.ratio', 'ratio', 'forecast_range.py'),
    ('E_LOE', 'countries[].loe (source_ref, years_to_floor)', 'loe', 'forecast_range.py'),
    ('E_LOE', 'loe.years_to_floor', 'years_to_floor', 'forecast_range.py'),
    ('E_RANGE', 'loe.price_decline', 'price_decline', 'forecast_range.py'),
    ('E_RANGE', 'loe.volume_decline', 'volume_decline', 'forecast_range.py'),
    ('E_DATE', 'countries[].exclusivity_end', 'exclusivity_end', 'forecast_range.py'),
    ('E_COMPARISON', 'comparison_cases[] (label, source_ref, date, metric)', 'comparison_cases', 'forecast_range.py'),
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
