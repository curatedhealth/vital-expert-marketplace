# Assumption register: {asset} ({buyer_mode}, {unit}; reference date {date})

Reviewer: {name, date or UNSIGNED}    Adopted valuation: HUMAN ONLY (owner: {name})    Recommended valuation: none    Status: Draft
Basis: ranges with sensitivity; no single point; no fairness or solvency view; the discount-rate choice and the final probability of success are human decisions.

## Answer first
- {ok} checks ok, {flag} flagged, {gap} gaps; this is not a validation of the valuation.
- The flagged items and their consequences.
- What blocks or limits: untraced assumptions.

## Assumptions
| Id | Name | Range | Unit | Source or owner | Pointer |
|---|---|---|---|---|---|

## Checks
| Check | State | Detail | Consequence |
|---|---|---|---|

## Not done here
Building the model; choosing a rate; comparables; any fairness view.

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
| Adopted valuation | the person named in governance | V3-GOV1 |
| Discount-rate choice | the person named in governance | V3-GOV2 |
| Final probability of success | the person named in governance | V3-GOV3 |
| Fairness or solvency view, deal terms, acquire, sign, invest | the person named in governance | V3-GOV4 |

## Approaches
State market, income and cost. For each one that does not apply, say why. Show indications side by side. Do not reconcile them to one value.

## Rule ids
Every stated rule, threshold, convention, clock or owner in this register carries its id (V<n>-R, V<n>-ENG, V<n>-GOV, FV- or VP-). A statement that cannot carry an id is left out.
