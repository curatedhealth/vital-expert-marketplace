# Method: analyze-financial-statements-and-tax

Authoritative method table: [`method-standards.md`](method-standards.md).
Grounding: [`grounding-register.md`](grounding-register.md).
Verbatim passages: [`verbatim-passages.json`](verbatim-passages.json).

## How to apply
1. Every figure, date, status or rule in a register needs a source entry, a stated skill rule id, or `[CHECK]` / `[GAP]`.
2. Do not cite a source that is not registered. If a primary text was not opened, keep ENGINEERING RULE or `[CHECK]`.
3. Superseded text stays labeled (the contractual obligations table was removed by Release 33-10890).
4. US (SEC) and IFRS reporters use different going-concern horizons; set `reporting_framework` in the runway input.
5. Human-only acts for this skill: see `governance.md` and the SKILL.md steps table.

## Hard stops (skill)
- No accounting, tax, quality-of-earnings or net-debt opinion
- Going-concern language quoted verbatim from the filing, never paraphrased
- No deal value and no recommended option (every option has recommended false)
- Rule ids in outputs, never file names [E-R11]; [CHECK] and [GAP] feed nothing [E-R12]; no invented sensitivities [E-R13]; no general-knowledge statements [E-R14]; no arithmetic on values not supplied [E-R24]; unchosen burn candidates feed nothing [E-R25]
- Conventions and gates are cited by id: E-ENG1 to E-ENG8, E-GOV1 to E-GOV9 (SKILL.md)
