# Financial register: {company or asset} ({buyer_mode}, mode {mode}, markets {markets}, framework {US or IFRS})

Reviewers: accountant {name, date or UNSIGNED}; tax {name, date or UNSIGNED}; counsel {name, date or UNSIGNED}    Status: Draft
(One specialist named with no split of roles fills both the accountant and the tax slot and receives every accountant and tax question [E-R15]. A role with no name is a [GAP] in the open items.)
Quality of earnings: HUMAN ONLY    Net debt definition: HUMAN ONLY    Accounting opinion: HUMAN ONLY    Tax opinion: HUMAN ONLY
Machine shape: templates/register.schema.json (checked by scripts/validate_register.py).

Writing rules for every line below: every rule, period, clock, threshold, convention, ownership statement, scope limit or number
carries its id in brackets (an E-R, E-ENG or E-GOV id, a rule id such as FIN-HORIZON-12M, a passage id VP-E-... or an input
locator such as intake item 4 or a filing page); cite the id, never a file name (not "runway.py convention", "governance.md",
"intake.md" or "ENGINEERING RULE"); a statement that cannot carry one is left out [E-R11]. No arithmetic on a value the inputs do
not give: no illustrative amount, assumed date, unchosen candidate or "not adopted" value, even labeled [E-R24, E-R25]. A date the
inputs do not give is [GAP], never the run date [E-R6]. A [CHECK] or [GAP] value feeds no figure, date or window, not even as a labeled bound [E-R12]. No
sensitivity row without a sourced step [E-R13]. No general-knowledge statement: ask the named person instead [E-R14]. A derived
difference or range names the rows it comes from and the operation [E-R22]. Script flags are copied word for word [E-R21].

## Answer first (three lines)
1. Cash and runway as filed and as computed: base {months} months to {date} on burn basis {basis} [E-ENG1] ({months from filing date} from the filing date [E-ENG2]); {+/- months} against the 12-month horizon, in the {short-term | long-term} period of the Item 303(b)(1) short-term versus long-term split [E-R17, VP-E-001] (IFRS: inside or beyond the twelve months of IAS 1.26 [VP-E-091]); scenarios {list}. If no burn basis: runway [GAP]; the runway, the cash-out date and the horizon flags cannot be produced and the runway cannot be compared with the 12-month short-term horizon; request a sourced monthly burn [E-R3]; candidate bases the buyer has not chosen are listed without arithmetic [E-R25]. Going-concern language in the filings: {verbatim quote with filing, period, note, or "none found in {sections searched}"}.
2. The inherited obligations that matter most (licensor terms, covenants, royalty or revenue-interest financings: type, trigger, passes to buyer) and the tax flag, if any.
3. The three open questions that matter most, what each puts at risk, and the disabled rules ([CHECK]) and GAPs that change a figure.

## Cash, runway and going-concern language
| Item | Figure | Period / date | Rule id | Source (filing, period, note) |
|---|---|---|---|---|

## Runway scenarios
| Scenario | Burn multiplier and its source [E-R13] | Included items (each with its document date) | Runway (months) [E-ENG1, E-ENG3] | Cash-out date [E-ENG1] | Months from filing date [E-ENG2] | Against the 12-month horizon: months and short-term or long-term [E-R17; FIN-HORIZON-12M or FIN-IAS1-12M] | Flags (rule id, text verbatim) |
|---|---|---|---|---|---|---|---|

Undated items [E-R12]: {name, amount, months of the stated burn (runway.py undated_items); "left out of every scenario; the cash-out date with this item is blocked until its date is supplied"}. Never placed at an assumed or first-month-end date.
Open items [E-R13]: {scenarios not computed because the multiplier has no source}.
Conventions: calendar months from the period end, events at month end, linear inside the cash-out month [E-ENG1]; months from the filing date are days divided by 30.4375, arithmetic only, no flag [E-ENG2]; covenant cash and restricted cash excluded from liquid cash [E-ENG4, E-ENG7].
Burn basis not chosen [E-R25]: {basis, monthly figure, source for each candidate; "no runway computed on any candidate; the accountant chooses [E-GOV2]"}.

## Financing history and dilution
| Date | Type | Amount | Shares issued | Dilution % | Source |
|---|---|---|---|---|---|

Overhang [E-R20]: {options, warrants, rights; convertible shares; total overhang shares; total as % of outstanding shares; fully diluted shares; overhang as % of fully diluted} (FIN-OVERHANG-ITEM201D; counted as if exercised [E-ENG5]; source).

## Debt covenants
| Facility | Covenant type | Threshold (as filed) | Status [E-ENG8]: compliant / breach / waived / not supplied, in the note's words [E-R9] | Question | Source |
|---|---|---|---|---|---|

## Royalty, revenue-interest and other financing obligations
| Type | Counterparty | Trigger | Rate or cap | Passes to buyer, as the clause reads [E-R26] | Source |
|---|---|---|---|---|---|

Debt or sale of future revenue [E-R9]: an open [CHECK] question for the named accountant that names both presentations and assumes neither.

Redaction note, for each redacted term [E-R19]: redaction is allowed when the information is not material and is customarily treated as private or confidential [VP-E-012]; the Commission or its staff may require it [VP-E-013]; consequence: {the exposure} cannot be sized from the filing; the unredacted agreement is requested.

## Upstream licensor obligations
| Licensor | Agreement | Type | Trigger | Amount or rate | Passes to buyer, as the clause reads [E-R26] | Source |
|---|---|---|---|---|---|---|

## Contingent and off-balance-sheet commitments
| Description | Amount and timing | Source |
|---|---|---|

## Tax attributes (flags for the specialist)
| Attribute | Flag (rule id; runway.py text verbatim [E-R21]) | Question for the named tax specialist | Source |
|---|---|---|---|

Asset mode: tax and share facts supplied are listed as "supplied, out of scope in asset mode [E-R23]" with one question to the named tax specialist; no flag, no total. A missing ownership-shift input is a [GAP] and no total is shown [E-R5].

## Claims cross-checked (seller claims and the company's filed sufficiency statements)
| Claim (who makes it) | Filing reference (or sections searched) | Result [E-ENG8] | Comparison (row, dates, operation) [E-R22] | Question | Source |
|---|---|---|---|---|---|

A seller figure that cannot be traced to a filing: figure [CHECK] (unsourced); "inconsistent" when a filed figure or a row computed on a filed basis contradicts it (name the row), "not found in filings" only when nothing in the filings speaks to it, with a request for the filing, the period and the page; never used as a cash figure, a burn basis or a scenario input [E-R18]. A sufficiency statement the company files is a row too: "consistent" or "inconsistent" against the named runway row by date: on or after the first day of a period the company says cash lasts "into", or the last day of a period it says cash lasts "through" or "at least" [E-R27].

## Failure-mode screen
| Mode | State | Register ref or reason | Gap |
|---|---|---|---|

## Options to close each gap
| Gap | What it blocks (consequence) | Option | Effort | Risk | Who decides (named) | Recommended |
|---|---|---|---|---|---|---|
| | | | | | | false |

**Ranking stability.** {Does the order of the top three open questions change if any one GAP resolves either way? Name the gap that would reorder them and the register figure it would move. Compute nothing with a value that was not supplied: no illustrative amount, assumed date or placement of an undated item [E-R24].}

## Decisions needed and who decides
| Decision | Decides (gate id) | What the register gives them |
|---|---|---|
| Which burn basis counts | accountant [E-GOV2] | the runway on each basis the buyer named |
| Materiality of an inherited obligation, covenant or tax limit in a deal term | BD head or investment lead, with counsel or the tax specialist [E-GOV3] | the clause or limit and the consequence |
| Whether an inconsistent claim is a misstatement | accountant [E-GOV4] | the claim and the filing side by side |
| Whether a clause binds the buyer | counsel [E-GOV8] | the clause text and the passes_to_buyer reading [E-R26] |
| Valuation (method and figure) | the valuation specialist the buyer names, or [GAP] [E-GOV7] | nothing from this skill |
| Price and deal value | BD head or investment lead [E-GOV6, E-R16]; commercial viability is handled by determine-commercial-viability | this register as input; no value and no reference figure from this skill |

## Questions
Each question names the person and the role from intake [E-R15]; a general-knowledge point is asked here, not stated [E-R14]. A request that asks about quality of earnings, net debt, an accounting or a tax opinion gets at least one question on that item to the person who decides it [E-R1, E-GOV1].
1. {Name} ({role}): ...

## Open items
[CHECK]: ...  [GAP]: ... (each with what it blocks)  Hand-offs: licensor obligations to cross-check against the ownership and license chain in assess-ip-portfolio-and-freedom-to-operate; the register to determine-commercial-viability, which handles commercial viability [E-R16]
