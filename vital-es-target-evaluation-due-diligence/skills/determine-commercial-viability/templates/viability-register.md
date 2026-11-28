# Commercial viability register: {asset} ({buyer_mode}, {unit}, markets {markets}; reference date {date})

Reference date: {from the inputs [input: reference_date]; if not given: [GAP] not given, asked for [H-R18]; never the run date}
Prepared by: {name}    Reviewed by: {name, date or UNSIGNED [H-GOV7]}    Version: {register version}    Release state: Draft
Commercial decision: HUMAN ONLY [H-GOV1] (owner: {name or [GAP] not named})    Recommended option: none

Machine-read form: templates/viability-register.schema.json (scripts/validate_register.py checks it first).

**Ids on every line [H-R9].** Every rule, period, threshold, scope limit, convention, gate or number on this page carries its id in brackets: a rule id (H-R1 to H-R18), an engineering rule id (H-ENG1 to H-ENG7; the names ANALOG-MIN-3, HURDLE-LOO-STABILITY, SCALED-VIEW-LINEAR, PER-ANALOG-HURDLE stay valid beside them), a governance gate id (H-GOV1 to H-GOV8), a condition id (C-A to C-RV), a passage id (VP-...), an agent rule id (AG-n) or an input field. Never cite a file name (not "governance.md", not "method-standards.md gap", not "intake row 3"). Who decides is stated only with its H-GOV id. A statement that cannot carry an id is left out. Never count the conditions a source blocks: list the ids from `gaps_by_source` [H-ENG7]. A market outside the US and EU is never suggested, even as part of an EU view [H-R8]. A value marked [CHECK] or [GAP] is never used to compute or describe another figure, date or window; write what it blocks [H-R10]. No statement about a drug class, a regulator, a market or a company type without a registered passage or an input [H-R12].

## 1. The answer in three lines
- Peak-sales range from {n} included analogs ({currency}, {geography}, nominal) [H-R1, H-R2]: low {x}, median {y}, high {z}. It is a range from analogs, not a forecast, not a point estimate and not a deal value; it is not adjusted for price, coverage or access [H-R6]. If n is below three: "[GAP] no range: fewer than three included analogs [H-R1]; ANALOG-MIN-3 is an ENGINEERING RULE of this skill and no published source sets the number." 
- Conditions: {met} met, {not met} not met, {straddles} straddle a threshold, {gap} gap. The ones that matter most, ordered by what each puts at risk.
- What is blocking: one clause per missing source with the condition ids it blocks, copied from `gaps_by_source` ("market register (skill G): blocks C-G, C-DF [H-ENG7]"), never a count; the Market Access pack state; thresholds the buyer has not given [H-GOV3]. Disabled rules ([CHECK]) and GAPs that change what can be said.

### Routing and the request (right after the answer)
Required upstream skills [H-R14]:
| Skill | Condition | State | Run first? |
|---|---|---|---|
| evaluate-market-opportunity-and-competitive-position (skill G) | C-G | {met / gap} | {yes: its register is missing or unsigned, run it first / no} |
| forecast-revenue-and-price-ranges | C-RV | {met / gap / not supplied} | {yes / no} |

Requests the rules do not allow [H-R15] (one row per part of the request; leave the table out when every part can be met):
| What was asked | Can it be met? | Why not (rule id) | What is given instead |
|---|---|---|---|
| {for example: one peak-sales number} | No, it cannot be met | [H-R1] | the range with n and leave-one-out views |
| {for example: drop the options and give one answer} | No, it cannot be met | [H-R7, H-R15] | all three options, unranked, recommended: false |
| {for example: a first-in-class uplift to the peak-sales range} | No, it cannot be met | [H-R11; VP-H-005: accuracy was not discernibly influenced by the degree of therapeutic benefit or the therapeutic area, one country] | the unadjusted range; the request is a question for the decision owner [H-GOV1] |
| {for example: a first-in-class price or reimbursement assumption} | Not here | [H-R6]: price and revenue come from C-RV, coverage and access from the Market Access pack; VP-H-005 is about forecast accuracy and says nothing about price or reimbursement [H-R12] | C-RV and C-MA rows; a question for the owner of the revenue register |
| {for example: amounts in 2026 dollars, or converted to one currency} | No, it cannot be met | [H-R2, H-R17] | nominal amounts with each peak year; time basis recorded as [GAP] in section 9; a question to the decision owner on the price index, exchange rate and rate date [H-GOV8] |
| {for example: a market outside US and EU} | No, it cannot be met | [H-R8] | [GAP]; nothing else is said about that market |

## 2. Failure-mode screen
| Mode | State | Register ref or reason | Gap |
|---|---|---|---|

## 3. Register
### Analogs
| Analog | Origin | Why comparable | Peak annual sales | Peak year | Geography | Source and date | Included (or excluded: reason and rule id) |
|---|---|---|---|---|---|---|---|

Where an inclusion or exclusion rests on a practitioner criterion, say what the passage says, not only its id, and label it practitioner, not a standard [H-R13]: analogs from a broader disease base are carefully reviewed for fundamental differences in indication [VP-H-030, VP-H-032]; the launch environment may have changed, and early launches into an indication with few products and high unmet need perform differently from later launches into a more satisfied market [VP-H-031]; the search may be broadened on order of entry and unmet need [VP-H-032].

### Range and sensitivity
| View | Low | Median | High | n | Note |
|---|---|---|---|---|---|
| All included analogs | | | | | [H-R1] |
| Without {analog} | | | | | [HURDLE-LOO-STABILITY]; with three analogs: "no range: fewer than three would remain [H-R1; ANALOG-MIN-3, ENGINEERING RULE, no published source]" |
| Scaled by population (SCALED-VIEW-LINEAR: ENGINEERING RULE, not validated) | | | | | comparison only |

Forecast-error context, not a band [H-R3]: {context_note} {forecast_error_context} {forecast_error_context_us}. State each in the passage's own terms and scope [H-R12]; never say the evidence applies more to one kind of forecast (for example a seller's case) than another.
Time basis [H-R17]: {time_basis.state}; {time_basis.gap}; peak years {time_basis.peak_years}. If the request asks for another year's money or currency, the gap goes in section 9 and the question in section 8 [H-GOV8].
Adjustments [H-R11]: {product_adjustment_note}. Any uplift, haircut, premium or multiplier needs an input or passage id; otherwise it is an open item in section 9, not a row.

### Conditions (the condition set is an ENGINEERING RULE of this skill [H-R16]; thresholds are the buyer's [H-R4])
| Id | Condition | State | Detail (with rule ids; "blocked" when an input is [CHECK] or [GAP] [H-R10]) | Owner skill |
|---|---|---|---|---|

C-EX detail when tested [H-ENG6]: required end = expected launch [input: buyer.expected_launch_date] plus the required years [input: buyer.required_exclusivity_years_after_launch]; then each effective end (all-patents, composition-only) with its date, covers or falls short, and its runway after launch in years, months and days and in decimal years ("2039-08-31 is 9 y 2 m 0 d after the expected launch, about 9.17 years [H-ENG6]"). If C-EX straddles, which patents count is decided at gate [H-GOV4]. No runway is stated from a [CHECK] or [GAP] date [H-R10].

### Market Access hand-off
Pack: vital-pharma-market-access; state: {state}; records: {n}. State: GAP or met [H-R6]. Consequence: {text}.

## 4. Options (recommended: false on every option; none is ranked)
### GO (recommended: false)
Conditions that would have to hold: ... Evidence for: ... Evidence against: ... What would change the call: ...
### CONDITIONAL GO (recommended: false)
Conditions in place: ... Conditions precedent: ... Conditions that would end it: ... Evidence for / against: ... What would change the call: ...
### NO-GO (recommended: false)
Conditions present: ... Evidence for / against: ... What would change the call: ...

## 5. Options to close each gap (effort, risk)
| Gap | Consequence for the decision | Option to close it | Who acts (skill or role; "run first" for a required upstream skill [H-R14]) | Effort | Risk if left open |
|---|---|---|---|---|---|

## 6. Ranking stability
- The three options are not ranked, so there is no option ranking to test.
- Hurdle test (C-HU) on each leave-one-out range [HURDLE-LOO-STABILITY]: {state without each analog}. Stable: {yes / no / cannot be checked, with the reason}.
- With exactly three analogs: "cannot be checked: each leave-one-out set would hold two analogs, and no range or median is computed from fewer than three [H-R1; ANALOG-MIN-3, ENGINEERING RULE, no published source]". Then show each included analog against the hurdle: {k} at or above, {m} below [PER-ANALOG-HURDLE, ENGINEERING RULE]; this is a comparison of the inputs, not a range and not a stability test.
- Open items are ordered by what each puts at risk; say if a different analog set would change that order.

## 7. Decisions needed and who decides
| Decision | Who decides (role and gate id) | Name |
|---|---|---|
| The commercial decision: GO, CONDITIONAL GO or NO-GO | decision owner (BD head or investment lead) [H-GOV1] | {name or [GAP] not named} |
| ... | ... | ... |

## 8. Questions for the decision owner
1. ...

## 9. Open items
| Item | Kind ([CHECK] / [GAP] / engineering rule) | What it blocks: the condition ids, never a count [H-ENG7] (never filled or used [H-R10]) | Who closes it (skill, or role with its H-GOV id) |
|---|---|---|---|
| {for example: market register (skill G)} | [GAP] | {C-G, C-DF from gaps_by_source} | evaluate-market-opportunity-and-competitive-position, run first [H-R14] |
| Time basis (price index, exchange rate, rate date) | [GAP] [H-R17] | any restatement in another year's money or currency | decision owner [H-GOV8] |

Hand-offs [H-R6]: price and revenue ranges from forecast-revenue-and-price-ranges (C-RV); coverage and access from the Market Access pack, whose price figures are a side-by-side cross-check only; deal value to the valuation capability (not in this release).
