#!/usr/bin/env python3
"""Intake parity for assess-ip-portfolio-and-freedom-to-operate (TE 0.3.1 X1; 11 November 2026).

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
ENGINES = ['exclusivity_dates.py']

# (code, field, token that intake.md must carry in backticks, engine script)
REQUIRED_INTAKE = [
    ('E_MARKET', 'markets', 'markets', 'exclusivity_dates.py'),
    ('E_DATE', 'as_of_date', 'as_of_date', 'exclusivity_dates.py'),
    ('E_UNKNOWN', '<any date field> (value unknown)', 'unknown', 'exclusivity_dates.py'),
    ('E_PATENT_ID', 'patents[].id', 'patents[].id', 'exclusivity_dates.py'),
    ('E_JURISDICTION', 'patents[].jurisdiction', 'jurisdiction', 'exclusivity_dates.py'),
    ('E_TERM_START', 'patents[].earliest_referenced_filing_date', 'earliest_referenced_filing_date', 'exclusivity_dates.py'),
    ('E_PTA', 'patents[].pta_days', 'pta_days', 'exclusivity_dates.py'),
    ('E_PTE_ONE', 'us.pte', 'us.pte', 'exclusivity_dates.py'),
    ('E_PTE_ORDER', 'us.approval_date', 'approval_date', 'exclusivity_dates.py'),
    ('E_PTE_ORDER', 'us.ind_effective_date', 'ind_effective_date', 'exclusivity_dates.py'),
    ('E_PTE_ORDER', 'us.application_submitted_date', 'application_submitted_date', 'exclusivity_dates.py'),
    ('E_DATE', 'filing_date', 'filing_date', 'exclusivity_dates.py'),
    ('E_DATE', 'issue_date', 'issue_date', 'exclusivity_dates.py'),
    ('E_DATE', 'expiry', 'expiry', 'exclusivity_dates.py'),
    ('E_DATE', 'terminal_disclaimer_date', 'terminal_disclaimer_date', 'exclusivity_dates.py'),
    ('E_DATE', 'pte_application_date', 'pte_application_date', 'exclusivity_dates.py'),
    ('E_DATE', 'first_licensure_date', 'first_licensure_date', 'exclusivity_dates.py'),
    ('E_DATE', 'application_date', 'application_date', 'exclusivity_dates.py'),
    ('E_DATE', 'notice_received_date', 'notice_received_date', 'exclusivity_dates.py'),
    ('E_DATE', 'suit_filed_date', 'suit_filed_date', 'exclusivity_dates.py'),
    ('E_DATE', 'acceptance_notice_date', 'acceptance_notice_date', 'exclusivity_dates.py'),
    ('E_DATE', 'application_provided_date', 'application_provided_date', 'exclusivity_dates.py'),
    ('E_DATE', 'sponsor_list_date', 'sponsor_list_date', 'exclusivity_dates.py'),
    ('E_DATE', 'biosimilar_application_submitted_date', 'biosimilar_application_submitted_date', 'exclusivity_dates.py'),
    ('E_DATE', 'notice_of_commercial_marketing_date', 'notice_of_commercial_marketing_date', 'exclusivity_dates.py'),
    ('E_DATE', 'ma_date', 'ma_date', 'exclusivity_dates.py'),
    ('E_DATE', 'new_indication_date', 'new_indication_date', 'exclusivity_dates.py'),
    ('E_DATE', 'spc_first_authorisation_date', 'spc_first_authorisation_date', 'exclusivity_dates.py'),
    ('E_DATE', 'grant_mention_date', 'grant_mention_date', 'exclusivity_dates.py'),
    ('E_DATE', 'opposition_filed_date', 'opposition_filed_date', 'exclusivity_dates.py'),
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
