# Governance

## Human gates (present options, sources and consequences; name who decides; stop)
| Gate | What is presented | Deciding role |
|---|---|---|
| the scenario set and the named scenarios | the table, the pairing rule and what each named scenario assumes | deal lead |
| the weights, if any | the weights and their sum | deal lead, with the valuation reviewer |
| a driver that has no range | the gap and who could supply it | deal lead |
| the adopted valuation | the ranges, sensitivity and open items of this register | deal lead (BD head or investment lead) |

## A stop is final (V4-GOV9)

When a script stops (E_RATE, E_TERMINAL, E_HORIZON, E_FX, E_SCALE, or any other refusal), do not fill a missing field, do not guess, and do not label a placeholder. Do not try another value so the run could execute, to pass the check, as a placeholder, or with each label. Report no figure from any such run. The missing field stays [GAP] with its owner. A figure or a convention you state, and that a script did not write, carries its rule id or the input field it comes from, or it is left out.

Registered gate ids for this skill. Cite these ids. A free-text GOV label is not an id.
- V4-GOV1 adopted valuation
- V4-GOV2 discount-rate choice
- V4-GOV3 final probability of success
- V4-GOV4 fairness, solvency, deal terms, acquire, sign or invest
- V4-GOV6 which scenarios enter
- V4-GOV7 review
- V4-GOV9 a stop is final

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
