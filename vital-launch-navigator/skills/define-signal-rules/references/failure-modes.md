# Failure modes: define-signal-rules

| ID | Failure | Seen as | Guard | Source | Status |
|---|---|---|---|---|---|
| FM-R1 | Reacting to single-week noise | one point triggers an escalation | the team picks windows and detectors; back-test counts false alarms | [CHECK] | [CHECK] (design guard; no external source traced) |
| FM-R2 | Too many rules | rules without a named response owner | each added rule raises false alarms | VP-E-005, VP-E-006 | [CHECK] (design guard; no external source traced) |
| FM-R3 | Safety treated as a commercial KPI | a safety feed with a severity | script flags route; pv rows carry no severity | VP-E-012 | [CHECK] (design guard; no external source traced) |
| FM-R4 | Root-cause misattribution | a cause named before the full sequence is read | task 04 labels every hypothesis by evidence class | VP-E-013, VP-E-014 | [CHECK] (design guard; no external source traced) |
| FM-R5 | Limits copied from LEX tables | "15% below trajectory" appears as an input | script refuses without a limit and a setter | VP-L-001 | [CHECK] (design guard; no external source traced) |
| FM-R6 | Limits changed after the fact | limits move after an alarm | limits are frozen; a stated reason is needed | VP-E-008 | [CHECK] (design guard; no external source traced) |
| FM-R7 | Baseline too small | limits from few points | team states baseline size; flag in the back-test | VP-E-009 | [CHECK] (design guard; no external source traced) |
