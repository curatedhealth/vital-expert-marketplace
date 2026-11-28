# Failure modes: plan-launch-budget-and-capacity

| ID | Failure | Seen as | Guard | Status |
|---|---|---|---|---|
| FM-B1 | Budget without capacity | a funded step has no named people | capacity_plan.py lists [GAP]; the export is withheld | [CHECK] (design guard; no external source traced) |
| FM-B2 | Premature cut | funding drops at the first soft read | task 05 sets release rules before the read (VP-E-002) | [CHECK] (design guard; no external source traced) |
| FM-B3 | In-line brands starved or untouched | the source of funds is unstated | plan section "Funding by gate" names the source or [GAP] | [CHECK] (design guard; no external source traced) |
| FM-B4 | AI invents allocations | numbers appear with no named person | scripts refuse; intake forbids; BC-11 | [CHECK] (design guard; no external source traced) |
| FM-B5 | Borrowed split | 60/30/10 or LEX lead times used as values | intake forbids; marked example | [CHECK] (design guard; no external source traced) |
| FM-B6 | Tranche read as a release | a plan line is treated as approved | staged_funding.py refuses a table claiming a release | [CHECK] (design guard; no external source traced) |
| FM-B7 | Silent export | sequence check run with partial capacity | export written only when complete | [CHECK] (design guard; no external source traced) |
| FM-B8 | Scope creep into field force | a request sizes reps or territories | scripts and skill refuse; pointer to the function plugin | [CHECK] (design guard; no external source traced) |
