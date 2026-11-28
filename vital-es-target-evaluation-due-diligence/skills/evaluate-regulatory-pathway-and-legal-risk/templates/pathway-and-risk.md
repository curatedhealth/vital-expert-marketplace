# Regulatory pathway and legal risk: {asset} ({buyer_mode}, {unit}, markets {markets} [D-R7])

Reviewer: {name, date or UNSIGNED [D-GOV6]}    Route choice: HUMAN ONLY [D-GOV1]    Legal opinion: HUMAN ONLY (counsel: {name or [GAP]}) [D-GOV2]    Status: Draft
Upstream: clinical register {signed by, date}; ranges {ref}; exclusivity register {ref} [D-R1].
Register check: the machine form of this register passed the validator with {n} errors and {n} warnings [D-R18].

**Ids on every statement [D-R10].** Every rule, period, clock, threshold, counting convention, scope limit, governance
gate or number in this output carries its id in brackets in the same sentence or in the table header: a rule id (D-Rn),
an engineering rule id (D-ENGn), a governance id (D-GOVn), a failure-mode id (RL-nn), an agent rule id (AG-n), a passage
id (VP-D-...) or an input document and field. Never cite a file name, and never write "ENGINEERING RULE" without its
D-ENGn id. Who decides is stated only with its D-GOV id. A statement that cannot carry an id is left out. A value marked
[CHECK] or [GAP] is never used to compute or describe another date, figure or window; say what it blocks [D-R11]. No
delay, adjustment or probability number [D-R12]. No gloss on how a route or agency act relates to a clock, an approval or
a final action without an id [D-R13]. Dates come only from the inputs, never from the date of the run [D-R11].

## Answer first (three lines)
1. Routes worth keeping open: US {routes, each with clock: months, application type, from, receipt date, agreement [D-R14], and goal date where D-R24 allows}; EU {routes, days excluding clock stops}. Each clock is a goal, not a guarantee [D-R30]. Options; the team chooses [D-R9, D-GOV1].
2. The three risks that most affect the decision, and what each puts at risk.
3. Open [CHECK] and [GAP] items that change a route or a risk.

## Intake [D-R31]
{If no one could answer during the run: the questions asked in one message [AG-1], then "This map continues only on what was supplied; each missing item below is a [GAP] with its consequence [D-R31, D-R28]." Cite inputs by document and field, never by file name.}

## Pathway map
| Market | Route | Disposition [D-R22] | Criteria (id: state, evidence row, the fact it states [D-R16]; for a gap, its consequence [D-R28]) | Precedent | Confirmatory / obligations (study facts beside the withdrawal ground [D-R29]) | Open record deficiencies [D-R15] | Clock [D-R30] | Draft? |
|---|---|---|---|---|---|---|---|---|

Criteria cell, fixed forms [D-R16]:
- Stated fact: "{id}: met on {row}: '{the fact the row states}'".
- Register-based reading (FT2, PM3, PR2, BT2, CM2, CM3, PM2): "{id}: met on {rows}, register-based reading: '{the facts}'; the agency decides; the regulatory reviewer confirms [D-GOV7]". For FT2 cite the unmet need (VP-D-007) and the drug's activity data (VP-D-008). Never say what size of effect is significant.
- Not met on an opposite fact: "{id}: not met on {row}: '{the fact}'". For AA3 add: "FDA may require the study underway before approval or within a specified time after approval (VP-D-112)."
- Gap: "{id}: gap: {what is missing}; consequence: {which criterion or route cannot be relied on until it closes, and who closes it} [D-R28]". The absence of a stated ground is a gap, never not met.
- Conditional authorisation: assess CM5 whenever an input says which part of the dossier is incomplete: "CM5: {state}: conditional authorisations should be restricted to situations where only the clinical part of the dossier is less complete than normal (VP-D-029)". CM5 not met makes the route not_eligible [D-R22].

Disposition [D-R22]: not_eligible when a criterion the sponsor cannot close before approval is not met; candidate otherwise (a not-met AA3 or AS2 is named as an open condition); cannot_tell when the reviewer must settle a reading or every criterion is a gap. Never candidate because it is the seller's plan.

Clock cell, fixed forms [D-R30]:
- US route with a verified clock: "{months} months of {the 60-day filing date | receipt}, {application type} [VP-D-100 to VP-D-103]; a performance goal FDA aims to meet for 90 percent of applications, not a guarantee [D-R30]; received {date}: {inside the PDUFA VII window (VP-D-105) [D-R14] | after 30 September 2027: agreement [CHECK], goal date [CHECK] blocked [D-R11] | receipt date [GAP]}".
- Dates, only when the receipt date (actual or planned) is in the inputs and inside the window [D-R24]: "60-day filing date {receipt + 60 days} (the date 60 days after receipt: VP-D-109, VP-D-140; original BLA [D-ENG2]); goal date {start + months} [D-ENG3]: arithmetic on a performance goal, not a guarantee, an action date or a forecast [D-R24]". A non-NME original NDA has no filing date in its clock: its goal runs from receipt. Add "+3 months (VP-D-104)" only when an input states a major amendment was submitted; otherwise "a major amendment may extend the goal date by three months (VP-D-104)". A seller's date that differs is flagged against these passages.
- EU route with a verified clock: "up to 210 days, not counting clock stops (VP-D-022)" or "150 days if the CHMP agrees to a justified request for accelerated assessment (VP-D-021)".
- Any other route: "[CHECK] (no verified clock in the references) [D-R17]". Nothing else about timing.

Fixed sentences for the map (use where they apply):
- Designations [D-R13]: "Fast track and breakthrough designations are requested by the sponsor; FDA determines within 60 calendar days of the request whether the criteria are met (VP-D-114, VP-D-115). {Designations held: list from the inputs, or none.}"
- Surrogate table [D-R23]: "The FDA surrogate endpoint table is not a replacement for discussion with the CBER or CDER review division (VP-D-040), so a table entry does not close AA2."
- Confirmatory study [D-R29]: "Study {id}: {protocol, sites, enrollment n of target, funding, from the inputs}. FDA may require the study underway before approval or within a specified time after (VP-D-112); the study conditions are set not later than approval (VP-D-111); approval can be withdrawn by expedited procedures if a required study is not conducted with due diligence or fails to verify benefit (VP-D-113). Whether these facts meet the due-diligence condition is for the regulatory reviewer and counsel [D-GOV1, D-GOV2]."
- Conditional authorisation counts [D-R23]: "Of 30 conditional authorisations granted to 30 June 2016, 11 were converted, 2 withdrawn for commercial reasons and 17 were still conditional (VP-D-028); a historical count, not a forecast for this asset."
- Probability requests [D-R25]: "No registered source supports a probability for this asset; the judgement is left to the named regulatory reviewer [D-GOV8]; numeric probability and timeline ranges belong to estimate-development-risk-and-timeline [D-R1]."

Record deficiencies: when the regulator's letter or minutes name a deficiency in the evidence (for example a request for a new trial), list its risk id on every candidate or cannot_tell route, including expedited and accelerated routes. Whether the route's own criteria can still be met is a gap for the regulatory reviewer. No delay is estimated [D-R12, D-R15].

## Legal-and-regulatory risk register
| Id | Category | Finding | Comparison [D-R26] | Public statement (quoted, with location) | Record (quoted, with location) / facility / inspection source | Source | Rule or passage ids | Consequence |
|---|---|---|---|---|---|---|---|---|

Fixed sentences (use where they apply):
- Statement versus record [D-R26]: a "contradicts" or "not_in_record" row quotes both texts word for word with their locations; a paraphrase is not enough. A row with no record supplied is "record_not_supplied", a [GAP] naming the record needed [D-R3].
- Statement versus record context [D-R20]: "Published counts of gaps between press releases and complete response letters (VP-D-050, VP-D-080 to VP-D-082) are context on how often such gaps occur; they show nothing about this seller's intent or conduct. The finding for this seller rests on its own statement and the letter. The letter is redacted for trade secrets and confidential commercial information (VP-D-053), so the comparison covers the unredacted text only."
- Inspection database [D-R21]: "The FDA inspection classification database leaves out pre-approval inspections and inspections waiting for a final enforcement action (VP-D-061) and cannot be used to count all FDA inspections (VP-D-062); an absent entry does not show that no inspection took place. A list of all inspections or of non-disclosed inspections can be requested under the Freedom of Information Act (VP-D-065)."
- BLA facility standard [D-R23]: "A BLA is approved on a demonstration that the product is safe, pure and potent and that the facility meets standards designed to assure it continues to be safe, pure and potent (VP-D-121); {the facility or comparability gap} leaves that demonstration open."
- Comparability [D-R23]: "For a biological product, comparability after a manufacturing change means highly similar with no adverse impact on safety or efficacy, not identical (VP-D-123); no comparability report was supplied, so this is a [GAP]."
- Data integrity [D-R19]: "Flagged for review against {the requirement quoted in VP-D-070 that matches the conduct: § 211.180 retention as original records, true copies or accurate reproductions | § 211.68 backup data | §§ 211.100 and 211.160 documented at the time of performance | §§ 211.188 and 211.194 complete data | §§ 211.22, 211.192 and 211.194(a) review} and ALCOA (VP-D-071). The passages do not state {the open point, for example whether a re-keyed or transcribed record counts as a true copy}; counsel and the regulatory reviewer decide [D-GOV2, D-GOV1]. Not concluded as a violation."

## Obligations screen
| Item | Market | State (supplied / gap / not_applicable) | Source, or gap and consequence [D-R28], or reason | Passage ids |
|---|---|---|---|---|
| Manufacturing readiness (methods, facilities, controls; comparability) | US, EU | | | VP-D-120 to VP-D-123, VP-D-064 |
| REMS (at initial approval; anything later is [CHECK] [D-R13]) | US | | "If FDA determines a REMS is necessary and informs the applicant, a proposed REMS is submitted with the application (VP-D-130)." Any effect on uptake, sales or prescribing: [CHECK] | VP-D-130 |
| Pediatric assessments, waiver, deferral or orphan exemption | US | | | VP-D-131, VP-D-132 |
| Paediatric investigation plan decision | EU | asked for; [CHECK] | | VP-D-133, VP-D-134 (PARTIAL) |
| Risk-management plan and risk-minimisation measures | EU | asked for; [CHECK] | | none |

## Failure-mode screen [D-R27]
| Mode | State (triggered on a supplied document / cannot tell, with the gap / not triggered, with the reason) | Register ref or reason | Gap |
|---|---|---|---|

## Options to close each gap
| Gap | Option | Effort | Risk | Who decides (D-GOV id) | Recommended |
|---|---|---|---|---|---|
| | | | | | false |

**Ranking stability [D-R9].** {Does the order of the top three risks change if any one open [GAP] resolves either way? Name the gap that would reorder them.}

## Decisions needed and who decides
Keep every row, even when the register gives a decider little to work on [D-ENG6].

| Decision | Decides | What the register gives them |
|---|---|---|
| Route choice in each market [D-GOV1] | regulatory reviewer with the BD head or investment lead | routes, criteria, precedent, obligations, clocks |
| Legal opinion on each exposure [D-GOV2] | counsel | the documents and the questions below |
| Materiality of a gap or risk in a deal term [D-GOV3] | BD head or investment lead, with counsel | the gap, the risk, the consequence |
| Whether a draft guidance is the working expectation [D-GOV4] | regulatory reviewer | the draft status, the text, the consequence |
| Whether a register-based "met" stands [D-GOV7] | regulatory reviewer | the row and the fact it states |
| Any judgement no registered source covers, including a probability [D-GOV8] | regulatory reviewer | the facts, marked [CHECK] |

## Questions for counsel [D-GOV2]
1. ...

## Questions for the regulatory reviewer [D-R13, D-GOV8]
1. {any point a statement would need general knowledge for: a regulator's practice, a drug class, a market, what a REMS would mean for uptake}

## Open items
EU pharma reform: not yet law; current rules used [D-R6].  [CHECK]: ...  [GAP]: ...  Next: the buyer's deal team.
