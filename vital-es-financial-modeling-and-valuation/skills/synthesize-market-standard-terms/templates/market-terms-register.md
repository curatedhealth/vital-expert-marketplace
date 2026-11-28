# Market-terms register: {asset} ({buyer_mode}, {unit}; reference date {date})

Reviewer: {name, date or UNSIGNED}    Adopted valuation: HUMAN ONLY (owner: {name})    Recommended valuation: none    Status: Draft
Basis: ranges with sensitivity; no single point; no fairness or solvency view; the discount-rate choice and the final probability of success are human decisions.

## Answer first
- Per-term ranges with n and thin-data flags; the valuation range and the benchmark range are shown side by side and not merged.
- Overlap {a} to {b} {unit}; this is arithmetic, not a finding.
- Which range informs the negotiation is a decision for people.

## Synthesis per term
| Term | n | Low | Median | High | High over low | Thin data |
|---|---|---|---|---|---|---|

## Cross-check
| Valuation range | Pointer | Benchmark range | Field | n | Overlap | Merged |
|---|---|---|---|---|---|---|

## Caveats
Sample limits.

## Decisions
Whether the deals apply; which range informs the negotiation; any fairness or solvency view.

## Failure-mode screen
| Id | State | Reason, register reference or gap |
|---|---|---|

## Open items
[CHECK]: ...  [GAP]: ...  Decisions needed (owner): ...  Next: ...

## Options, effort and risk
| Option | Effort | Risk | Rule id |
|---|---|---|---|
| Use the script output as the register body | the script run | a missing input stops the run and no value is returned | V-shared stop |
| If this skill has no other option, write none | none | none | V-shared stop |

## Ranking stability
If this skill ranks, say what single change would reorder the list and cite the rule id. If it does not rank, write: this skill does not rank.

## Decisions needed
| Decision | Who decides | Rule id |
|---|---|---|
| Adopted valuation | the person named in governance | V9-GOV1 |
| Discount-rate choice | the person named in governance | V9-GOV2 |
| Final probability of success | the person named in governance | V9-GOV3 |
| Fairness or solvency view, deal terms, acquire, sign, invest | the person named in governance | V9-GOV4 |

## Approaches
State market, income and cost. For each one that does not apply, say why. Show indications side by side. Do not reconcile them to one value.

## Rule ids
Every stated rule, threshold, convention, clock or owner in this register carries its id (V<n>-R, V<n>-ENG, V<n>-GOV, FV- or VP-). A statement that cannot carry an id is left out.
