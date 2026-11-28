# Governance

## Human gates (present options, sources and consequences; name who decides; stop)
| Gate | What is presented | Deciding role |
|---|---|---|
| which sentences enter the summary | each line with its pointer | valuation reviewer (Hicham Naim) |
| the decisions and their owners | the list and the options | deal lead |
| release outside the buyer team | the signed register | BD head or investment lead |
| the adopted valuation | the ranges, sensitivity and open items of this register | deal lead (BD head or investment lead) |

## A stop is final (V6-GOV9)

When a script stops (E_RATE, E_TERMINAL, E_HORIZON, E_FX, E_SCALE, or any other refusal), do not fill a missing field, do not guess, and do not label a placeholder. Do not try another value so the run could execute, to pass the check, as a placeholder, or with each label. Report no figure from any such run. The missing field stays [GAP] with its owner. A figure or a convention you state, and that a script did not write, carries its rule id or the input field it comes from, or it is left out.

Registered gate ids for this skill. Cite these ids. A free-text GOV label is not an id.
- V6-GOV1 adopted valuation
- V6-GOV2 discount-rate choice
- V6-GOV3 final probability of success
- V6-GOV4 fairness, solvency, deal terms, acquire, sign or invest
- V6-GOV7 review
- V6-GOV9 a stop is final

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
