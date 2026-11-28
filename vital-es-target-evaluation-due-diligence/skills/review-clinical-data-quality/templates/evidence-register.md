# Clinical evidence register: {asset} ({buyer_mode}, {unit}, markets {markets} [A-R6])

Prepared by: {agent or person}    Reviewed by: {name, role, date or UNSIGNED}    Version: {n}    Release state: Draft
Clinical go/no-go: HUMAN ONLY [A-R10] (clinical development reviewer: {name})    Documents reviewed: {list with dates}    Status: Draft until signed
Structure: decision-ready order [A-ENG10]. Machine-read shape: the register schema [A-R21]. Reference or as-of date: {from the inputs, with locator, or GAP; never the run date} [A-ENG8].

How to write every line (rules in SKILL.md):
- Every rule, period, threshold, scope limit, convention, owner or number carries its id in brackets: a skill rule [A-Rn], an engineering rule [A-ENGn], a governance gate [A-GOVn], a passage [VP-A-...], an agent rule [AG-n] or an input locator (document, page). Cite the id, never a file name (not the governance, intake, method or grounding file). A statement that cannot carry an id is left out [A-R13]. The US and EU scope is cited as [A-R6].
- A passage id is cited only for what its text says [A-R13].
- A [CHECK] or GAP value never feeds another figure, date or label; write what it blocks [A-R14].
- No discount, uplift, multiplier, correction or sensitivity step unless the inputs or a registered passage give it; otherwise it is an open item [A-R15].
- No statement about a drug class, a regulator's habits or a market without a passage or an input; write it as a question for the reviewer instead. No evaluative or causal line ("puts X at risk", "weakens the case"): say what the gap blocks, with its id [A-R16].
- Two input dates compared: both dates with locators and the days between them; a date the inputs do not give is GAP [A-ENG8].
- Owners are named only as the governance gates state them, with the gate id [A-GOV1 to A-GOV10].
- Risk-of-bias judgements say who drafted them: "reviewer draft" or "agent draft" [A-R17].

## Answer first (three lines)
1. {most consequential gap and what it blocks (the field, label, flag or decision that cannot be completed), with ids} [A-R16]
2. {second}
3. {third}

## Register
One row per trial, all primary endpoints in that row; one row per distinct analysis (pooled, extension or later data cut, different population) [A-R12].

| Row | Trial / analysis | Design, phase, n, control | Primary endpoint(s) and result per endpoint | Estimand (four attributes; intercurrent events and strategies) [A-R19] | Risk of bias (RoB 2 per result or ROBINS-I; domains; overall; basis; reviewer draft or agent draft) [A-R5, A-R17] | Multiplicity controlled? [A-R7] Stopped early for benefit? [A-R8] | Replication (label; replication_ref row; basis) [A-R11] / single-arm rows: analysis plan before first patient? control sources named before the trial? effect isolated? [A-R4] | Safety signals (liver: Hy's Law questions) [A-R9] | Regulatory precedent US (endpoint type; surrogate table listed; table opened in this run?) / EU [A-R20] | Flags (script flags only, each with rule id) [A-R18] | Gaps (missing; why it matters) [A-R1] | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Flag basis (from the script's flag_basis; quote in full) [A-R18]
| Flag | Rows | Rule | Passage text in full (passage id) |
|---|---|---|---|

Fixed wording for the three flags with a source caution (copy whole, never shorten; all three E10 passages for the first):
- EXTERNAL_CONTROL_CAUTION [A-R4]: "Inability to control bias is the major and well-recognized limitation of externally controlled trials and is sufficient in many cases to make the design unsuitable." [VP-A-120] "A consequence of the recognized inability to control bias is that the potential persuasiveness of findings from externally controlled trials depends on obtaining much more extreme levels of statistical significance and much larger estimated differences between treatments than would be considered necessary in concurrently controlled trials." [VP-A-121] "The inability to control bias restricts use of the external control design to situations in which the effect of treatment is dramatic and the usual course of the disease highly predictable." [VP-A-122] No number is applied [A-R15].
- STOPPED_EARLY_FOR_BENEFIT [A-R8]: "Truncated RCTs were associated with greater effect sizes than RCTs not stopped early. This difference was independent of the presence of statistical stopping rules and was greatest in smaller studies." [VP-A-221] No correction is applied [A-R15].
- POTENTIAL_HYS_LAW_CASE [A-R9]: "Finding one Hy's Law case in the clinical trial database is worrisome; finding two is considered highly predictive that the drug has the potential to cause severe DILI when given to a larger population." [VP-A-213] Causality is the reviewer's judgement [A-GOV3].

## Review notes (observations that are not script flags; each with its input locator or rule id)
Conflict of interest: {sponsor is the seller / author affiliation, or GAP when not stated} [A-GOV8].

## Failure-mode screen (FM-01 to FM-09) [A-R2]
Every triggered mode is reviewed by the clinical development reviewer before any summary [A-GOV5].

| Mode | State | Register row (report_ref CF-01.02.06.1.2:<row id>) or written dismissal / what is missing | Passages for the market and route named [A-R23] |
|---|---|---|---|
| FM-01 [A-R22] | {state} | supplied figure {value, starting phase, document; reason quoted or "no reason given"} beside: LOA from Phase I 7.9% (2011–2020) [VP-A-072]; oncology 3.4% [VP-A-074]; phase-matched or "not phase-matched" (both starting phases named) [A-ENG9]; not adopted [A-R15]; probability routed to estimate-development-risk-and-timeline | VP-A-072, VP-A-074 |
| FM-04 | {state} | {route per market; confirmatory evidence in hand or not} | US accelerated approval VP-A-160 to VP-A-163; EU conditional marketing authorisation VP-A-062 (renewal VP-A-063) |

## Options to close each gap (effort, risk; options only, none recommended) [A-R21]
| Gap | Option | Effort | Risk |
|---|---|---|---|

## Decisions needed (owner)
| Decision | Deciding role |
|---|---|
| Whether the clinical evidence supports going ahead (clinical go/no-go) [A-R10, A-GOV2] | named clinical development reviewer, with the BD head or investment lead for the deal |
| Confirm or change every risk-of-bias judgement marked "agent draft" [A-R17, A-GOV10] | named clinical development reviewer |
| Sign the register [A-GOV1]; release outside the buyer team [A-GOV7] | named clinical development reviewer; BD head or investment lead |

## Open items
[CHECK] items: ...   [GAP] items, each with what it blocks [A-R14]: ...   Missing sensitivity or adjustment steps [A-R15]: ...   Questions for the reviewer [A-R16]: ...   Next skill: estimate-development-risk-and-timeline once signed
