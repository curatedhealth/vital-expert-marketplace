# Governance

## Human gates (present options, sources and consequences; name who decides; stop)
| Gate | What is presented | Deciding role |
|---|---|---|
| the discount-rate range and the rate, if any, the team uses | the range, the method and evidence documented, the effect of each rate on the result | deal lead, with the valuation reviewer (Hicham Naim) |
| the cost structure per scenario | the lines, their sources or owners and the effect on the present value | finance lead (named) with the deal lead |
| the terminal assumption | the annual change, its source and the share of value it carries | deal lead, with the valuation reviewer |
| which scenarios enter the register | the revenue register's low, mid and high and any named scenario | deal lead |
| the adopted valuation | the ranges, sensitivity and open items of this register | deal lead (BD head or investment lead) |

## A stop is final (V1-GOV9)

When a script stops (E_RATE, E_TERMINAL, E_HORIZON, E_FX, E_SCALE, or any other refusal), do not fill a missing field, do not guess, and do not label a placeholder. Do not try another value so the run could execute, to pass the check, as a placeholder, or with each label. Report no figure from any such run. The missing field stays [GAP] with its owner. A figure or a convention you state, and that a script did not write, carries its rule id or the input field it comes from, or it is left out.

Registered gate ids for this skill. Cite these ids. A free-text GOV label is not an id.
- V1-GOV1 adopted valuation
- V1-GOV2 discount-rate choice
- V1-GOV3 final probability of success
- V1-GOV4 fairness, solvency, deal terms, acquire, sign or invest
- V1-GOV5 cost structure
- V1-GOV6 which scenarios enter
- V1-GOV8 terminal assumption
- V1-GOV7 review
- V1-GOV9 a stop is final

## Review
Named reviewer for this plugin: Hicham Naim. Practitioner review not yet done. A named reviewer with valuation or corporate-finance experience signs the register. It is UNSIGNED until a person with a name and a date signs it. Release state: Draft.

## Flags
- [CHECK]: a rule, default or threshold not traced to a dated primary text opened in the build
- [GAP]: a fact the inputs do not give
- UNSIGNED: no named reviewer
- ADOPTED VALUATION: HUMAN ONLY (shown on every register); no fairness or solvency view is ever produced

## Conflicts of interest
An advisor's fairness analysis is a regulated act with its own disclosures (FINRA Rule 5150, VP-V-040 to 043; Item 1015, VP-V-050 to 052); this skill does not stand in for it. A seller's or vendor's valuation is a claim, not a benchmark.

## Confidentiality
Data-room material, the discount-rate worksheet and the bid view stay inside the buyer's environment. Do not paste them into public tools.
