# Governance

## Human gates (present options, sources and consequences; name who decides; stop)
Each gate has a stable id. An output cites the id (for example [A-GOV2]), never this file's name, and states a deciding role only as written here.

| Id | Gate | What is presented | Deciding role |
|---|---|---|---|
| A-GOV1 | Sign-off of the register before skill B runs | the register, the screen, the gaps with options to close each | clinical development reviewer (named) |
| A-GOV2 | Whether the clinical evidence supports going ahead (clinical go/no-go) | the register; the skill shows clinical_go_no_go HUMAN ONLY and states no view | clinical development reviewer (named), with the BD head or investment lead for the deal |
| A-GOV3 | Whether a possible Hy's Law case is drug-induced | the hys_law_screen answers, laboratory listings and narratives | clinical development reviewer with a safety physician |
| A-GOV4 | Whether a data-integrity or conduct finding (FM-09) is a deal issue | the conduct records supplied and the gaps | clinical development reviewer with the quality (GCP) lead |
| A-GOV5 | Every failure mode marked "triggered" before it appears in a summary | the mode, the register row, the passage it rests on | clinical development reviewer |
| A-GOV6 | Any "high" risk-of-bias judgement that would change a deal term | the domain judgements with quoted basis | clinical development reviewer, with the BD or investment lead for the deal term |
| A-GOV7 | Release of the register outside the buyer team | the signed register | BD head or investment lead |
| A-GOV10 | Confirm or change every risk-of-bias judgement marked "agent draft" (A-R17) | the domain judgements with their quoted basis | clinical development reviewer (named) |

## Review and release (A-GOV1, A-GOV7)
A named clinical development reviewer signs the register (name and date on the register; UNSIGNED until then). Nothing from this skill goes to the seller, a regulator or an investor committee without a named human release by the BD head or investment lead.

## Flags
- [CHECK]: a rule or figure not traced to a registered verbatim passage from a dated primary document
- [GAP]: a fact missing; never filled
- PARTIAL / abstract-only: a source read only in part (status PARTIAL in the references); never used for a figure or a rule
- NOT_REGULATORY_RECORD: the row rests on company-controlled material only

## Conflicts of interest (A-GOV8)
If a cited analysis has industry-affiliated authors, or the trial sponsor is the seller, the row says so. Industry authorship is stated in the failure-mode and method rows where it applies. Authorship or funding not stated in the inputs is a GAP.

## Confidentiality (A-GOV9)
Data-room material stays inside the buyer's environment. Do not paste it into public tools. A non-disclosure agreement may bar use of some connectors on confidential names; check before any lookup.
