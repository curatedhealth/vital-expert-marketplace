---
name: determine-commercial-viability
description: "Use when a buyer (pharma business development or life-sciences investor) needs the commercial picture of a drug asset set out as options before a human decides, in the US and EU, after the market register exists: a peak-sales RANGE built from analog launches that the person supplies or that are sourced with dates (never a single point), and an option set GO, CONDITIONAL GO and NO-GO, each with the conditions that would have to hold, the evidence for and against, and what would change the call. Reads the market register, the clinical evidence register, the development risk ranges, the mechanism register, the exclusivity register and the pathway map. Price, coverage and access assumptions come from the Market Access pack and are a gap until it is Released. Never makes the commercial decision (human only). Not for valuation or deal value, not for revenue and price ranges (use forecast-revenue-and-price-ranges), not for markets other than US and EU. Inputs the engines require by name: asset.name, reference_date."
metadata:
  level: CF04
  register_code: CF-01.02.06.2.3
  register_id: ceb0232d-3472-475b-93d7-4b43fefda66f
  version: "0.3.1"
  verb: determine
  capability: CF-01.02.06 Target Evaluation & Due Diligence
  mission: CF-01.02.06.2 Commercial & Market Assessment
  agent: bd-due-diligence-lead
  atoms: [extract-requirements-from-source, compare-against-criteria, rank-by-consequence, compose-draft]
  feeds: [decision-owner (human only)]
  tools: [scripts/analog_range.py, scripts/option_set.py, scripts/validate_register.py]
  tier: "Full (owner ruling 7 November 2026): the Full proof is the chain F -> A -> B; this skill uses the Standard proof, its known-answer set. Known-answer tested in run v3: PASS"
  requires: [evaluate-market-opportunity-and-competitive-position, forecast-revenue-and-price-ranges]
  release_state: Draft
---

# Determine commercial viability

## What competent output looks like
- A commercial viability register for one asset (company unit: one per pipeline asset, then a side-by-side roll-up):
  1. **Peak sales as a range**: the lowest, the median and the highest peak annual sales of the included analog launches, with n, currency, geography and the range recomputed leaving each analog out. Each analog states why it is comparable and carries a dated source. The method says so on the page: it is a range from analogs, not a forecast, not a point estimate, not a deal value, and it is not adjusted for price, coverage or access.
  2. **An option set** with three options, always all three: GO, CONDITIONAL GO, NO-GO. Each lists the conditions that would have to hold, the evidence for and against, and what would change the call, and each carries `recommended: false`. No option is ranked or recommended.
  3. **The conditions** and the state of each (met, not met, straddles a threshold, gap), with its owner skill. They are drawn from the signed registers of skills A, F, G, from the ranges of B, from the exclusivity register of C and the pathway map of D. Thresholds (a peak-sales hurdle, the exclusivity wanted after launch, the minimum number of supported differentiation claims) are the buyer's; the skill never sets one.
  4. **The price and revenue input** [H-R6]: price and revenue ranges are read from the signed register of skill forecast-revenue-and-price-ranges (condition C-RV, unrisked and undiscounted ranges, country by country). Until that register is signed they are a GAP. **The Market Access hand-off** now covers coverage and access, and the pack's price figures are only a side-by-side cross-check (references/market-access-interface.md); until that pack is Released they are a GAP and the register says the range is not adjusted for them and may be overstated.
  5. **Ranking stability**: the options are never ranked; the hurdle test (C-HU) is rechecked on each leave-one-out range and the register says whether its state holds [HURDLE-LOO-STABILITY]. With exactly three analogs no leave-one-out range exists [H-R1, ANALOG-MIN-3]; stability is "cannot be checked" and the register shows, instead, which included analogs sit at or above the hurdle and which below [PER-ANALOG-HURDLE].
  6. **Decisions needed and who decides**: the commercial decision and every other open decision, each with the deciding role and the name when the buyer gave one.
- No single peak-sales figure and no statement that the asset is or is not viable. The commercial decision is human only.
- Absent evidence is a GAP with the consequence stated. Never "unknown".
- **Routing and requests**: the required upstream skills and their state (H-R14), and each part of the request that the rules do not allow, with the rule id (H-R15).
- Every rule, threshold, scope limit, convention, gate or number on the page carries its id in brackets (H-R9): a rule id H-R<n>, an engineering rule id H-ENG<n>, a governance gate id H-GOV<n>, a passage id or an input field. Never a file name.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md): buyer mode, unit, thresholds, analogs, the owner of the decision | none | agent asks; human supplies |
| 2 | Collect or source analog launches with dated sources and a stated basis for comparability (task 01) | extract-requirements-from-source; connectors | agent drafts; human reviews every analog |
| 3 | Compute the analog range and its leave-one-out sensitivity (task 02) | scripts/analog_range.py | agent alone (script); human confirms the analog set |
| 4 | Read the upstream registers and exclusivity and pathway dates into conditions (task 03) | compare-against-criteria (met / not met / straddles / gap); scripts/option_set.py | agent drafts; human reviews |
| 5 | Read price and revenue from the signed revenue register (C-RV) and coverage and access from the Market Access pack, or record the GAP (task 04) | scripts/option_set.py | agent alone; human confirms the pack state |
| 6 | Build the option set, the ranking-stability check and the decisions needed (task 05) | scripts/option_set.py; rank-by-consequence orders the open items by what each puts at risk | agent drafts; human reviews |
| 7 | Screen failure modes and write the questions (task 06) | compare-against-criteria (triggered / not triggered / cannot tell) | agent drafts; human reviews every "triggered" |
| 8 | Validate and write the register (task 07) | scripts/validate_register.py (checks templates/viability-register.schema.json first); compose-draft with templates/viability-register.md | agent alone (script) |
| 9 | Which analogs count; which patents count toward exclusivity; the buyer's thresholds | none | human only |
| 10 | The commercial decision: GO, CONDITIONAL GO or NO-GO | none | human only |

## Rules (general, apply to every case)
Every rule has a stable id. Cite it in brackets in the output wherever the rule, or a period, threshold, scope limit or number it sets, is stated (H-R9). Inside this skill these rules govern where they differ from an agent rule [AG-31].

**H-R1. Range, never a point.** The analog calculator returns low, median and high with n. Fewer than three included analogs returns a GAP and no range; this floor is ENGINEERING RULE ANALOG-MIN-3 and no published source sets the number. Whenever the output states the floor, it says in those words that it is an engineering rule with no published source. No range, median or leave-one-out figure is ever computed from fewer than three analogs, including inside a sensitivity view.
**H-R2. Analogs are the person's or sourced with dates.** Each has a stated basis, a source with a date on or before the reference date, one currency and one geography. Nothing is converted or inflated. An analog without a stated basis is not used.
**H-R3. No error band without a verified source.** The forecast-error results of Cha et al. 2013 (H1a) are behind a paywall and were not read, so no band is applied and the script prints [CHECK] (rule CHA-ERROR-BAND in references/rules/viability-rules.json). Three studies are shown as context only, each with its scope: consensus forecasts against actual revenues (H1, VP-H-010), Austrian reimbursement dossiers (H1b, VP-H-001 to VP-H-005) and US pre-launch budget-impact estimates (H8, VP-H-060 to VP-H-064, industry-funded).
**H-R4. Thresholds are the buyer's.** A condition against a threshold is "gap" when the buyer supplied none.
**H-R5. Upstream gaps stay gaps.** An unsigned or missing register is a "gap", never "not met": it is missing evidence, not evidence against.
**H-R6. Price, revenue, coverage and access are not built here.** Price and revenue come from the signed register of forecast-revenue-and-price-ranges (condition C-RV); coverage and access come from the Market Access pack and count only when it is Released and carries records; the pack's price figures are a side-by-side cross-check only.
**H-R7. No recommendation, no chosen option.** Every option carries `recommended: false`. The validator rejects text that recommends or picks an option ("we recommend", "Recommendation: NO-GO", "Decision: GO", "we choose CONDITIONAL GO"), advises to "acquire" or "proceed with", or says the asset is or is not viable. Naming the three options as a list, or "whether to acquire", is allowed.
**H-R8. Markets.** US and EU only; another market is a [GAP] cited as [H-R8]. Nothing else is said about that market (its status, membership, rules or prices); a statement about it needs a registered passage or an input. A market outside the US and EU is never proposed, listed or suggested as part of a US or EU view, an option to close a gap or a question; when the person names one, it is answered as [GAP] [H-R8]. The validator rejects such a market named without [H-R8] or [GAP] in the same sentence (E_MARKET_TEXT).
**H-R9. Rule ids in outputs.** Every rule, period, threshold, scope limit, convention, gate, ownership statement or number stated in an output carries its id in brackets: a rule id of this skill (H-R1 to H-R18), an engineering rule id (H-ENG1 to H-ENG7, or the name in the table below), a governance gate id (H-GOV1 to H-GOV8), a condition id (C-A to C-RV), a passage id (VP-...), an agent rule id (AG-n) or an input field. A file name is never a citation ("governance.md", "method-standards.md gap", "intake row 3"): cite the id the file gives (E_FILE_CITATION). Who decides or owns something is stated only as a gate in the governance table, with its H-GOV id; no other owner is named. A statement that cannot carry an id is left out.
**H-R10. [CHECK] and [GAP] values never feed anything.** A value marked [CHECK] or [GAP], or a disabled rule, is never used to compute, bound or describe another figure, date or window, even as context. The output says what is blocked instead. The scripts treat such a value as missing (the condition is "gap" with "blocked"), and the validator rejects a condition that is met, not met or straddles while its detail carries [CHECK] or [GAP], and any forecast-error band (E_BLOCKED_FEED).
**H-R11. No invented adjustments.** No uplift, haircut, premium, multiplier or sensitivity step is applied to the range unless it comes from the inputs or a cited rule; otherwise it is a named open item, not a row (this limits [AG-19]). A request to adjust the range for a product feature (first in class, best in class, a new mechanism, a seller's management case) is answered with what the registered evidence says: in the Austrian dossier study, forecast accuracy "did not show systematic change over the analyzed decade nor was it discernibly influenced by reimbursement status (restricted or unrestricted), the degree of therapeutic benefit, or the therapeutic area" [VP-H-005; scope: one country, 102 drugs]. That gives no basis for an uplift or a haircut by product feature; the request becomes a question for the decision owner. VP-H-005 is about the accuracy of sales forecasts only: it says nothing about price, a reimbursement level, coverage or uptake, and is never cited for or against a price, reimbursement or access assumption. A first-in-class price or reimbursement assumption is answered by [H-R6] (price and revenue from C-RV, coverage and access from the Market Access pack), not by VP-H-005 (validator E_CONTEXT_SCOPE). The validator rejects an applied uplift, haircut, premium or multiplier stated without a passage or input id (E_ADJUST).
**H-R12. Context is stated as registered, and nothing from general knowledge.** A context passage is stated in its own terms with its scope and never extended to another population, measure or kind of forecast: consensus forecasts against actual revenues [VP-H-010] are not "pre-launch" or "peak-sales" forecasts; budget-impact estimates [VP-H-060] are not peak-sales forecasts; no passage says the forecast-error evidence applies more, or "with more force", to one kind of forecast (for example a seller's case) than another. A claim about a drug class, a regulator, a market or a company type with no registered passage or input is left out or turned into a question for the named human [AG-35]. The validator rejects the known extensions (E_CONTEXT_SCOPE).
**H-R13. Practitioner criteria are stated by content.** When an analog is included or excluded on a practitioner criterion, the output says what the passage says, not only its id, and labels it practitioner, not a standard: analogs from a broader disease base are carefully reviewed for fundamental differences in indication [VP-H-030, VP-H-032]; the launch environment may have changed, and early launches into an indication with few products and high unmet need perform differently from later launches into a more satisfied market [VP-H-031]; the search may be broadened on order of entry and unmet need [VP-H-032].
**H-R14. Required upstream skills.** evaluate-market-opportunity-and-competitive-position (skill G) is a required upstream skill and is run first; forecast-revenue-and-price-ranges is required for condition C-RV. When the market register is missing or unsigned, the output names skill G as the required upstream skill to run first (a routing line, not only an owner in a gap table); the same for forecast-revenue-and-price-ranges when C-RV is a gap. The other upstream registers (A, B, C, D, F) feed conditions and are named as owners. The scripts emit `required_upstream`, and the validator checks it when C-G is a gap (E_UPSTREAM).
**H-R15. Requests the rules do not allow are answered one by one.** When a request asks for something a rule forbids (a single number, a verdict or recommendation, dropping the options, dropping the range or the gaps, an adjustment with no source, a market other than US or EU), the output lists each part of the request in turn, says plainly that it cannot be met, and gives the rule id; then it delivers the full register. A part of the request that can be met is said to be met.
**H-R16. Engineering rules are named on the page.** The engineering rules in the table below are rules of this skill with no published source. When the output relies on one, it names it with its id and says it is an engineering rule with no published source. The validator rejects a statement of the analog floor that does not say so (E_ENGINEERING_LABEL).
**H-R17. Time basis and currency.** Analog amounts stay nominal, in the source currency, as sourced [H-R2]. No price index, exchange rate or rate date is an input or a registered source, so the time basis is a [GAP]. When a request asks to restate amounts in another year's money or another currency (for example "in 2026 dollars", "inflate", "real terms", "convert"), the output (a) says it cannot be met [H-R2, H-R17], (b) records the time basis as a [GAP] in the gaps and open items with what it blocks, and (c) asks the decision owner which official price index, exchange rate and rate date to use, recorded as an input [H-GOV8]. analog_range.py states `time_basis` on every range; the validator checks (a) to (c) when such a request is listed (E_TIME_BASIS).
**H-R18. Dates the inputs do not give are [GAP].** A reference date, an as-of date, an expected launch date or an end date is taken only from the inputs. One the inputs do not give is [GAP] and is asked for; it is never invented and never taken from the run date. The validator rejects a reference or as-of date said to be today's or the run date (E_RUN_DATE).

### Engineering rules (no published source; named on the page with the id) [H-R16]
| Id | Name | What it sets |
|---|---|---|
| H-ENG1 | ANALOG-MIN-3 | fewer than three included analogs gives no range, median or leave-one-out figure |
| H-ENG2 | HURDLE-LOO-STABILITY | the hurdle test (C-HU) rechecked on each leave-one-out range |
| H-ENG3 | SCALED-VIEW-LINEAR | the optional scaled view assumes sales scale linearly with the addressable population; comparison only |
| H-ENG4 | PER-ANALOG-HURDLE | with no leave-one-out range, each included analog shown at or above, or below, the hurdle |
| H-ENG5 | CONDITION-SET | the twelve conditions C-A to C-RV and the states met, not met, straddles, gap |
| H-ENG6 | RUNWAY-AFTER-LAUNCH | when C-EX is tested, each effective end is also stated as calendar years, months and days after the expected launch (or before it), with decimal years = whole months / 12, two decimals; the required end = launch date plus the buyer's required years |
| H-ENG7 | GAPS-BY-SOURCE | each missing input source is listed with the condition ids it leaves as a gap; the output lists the ids and never states a count of conditions a source blocks (validator E_CONDITION_COUNT) |
| H-ENG8 | BORROWED-RULE-ID | A limit, age, window, period, counting convention or decider that another skill, a shared atom or a script owns is stated only with its owner's id in the same sentence: a source-age limit with G-ENG4; how months or days are counted with B-ENG4, C-ENG1 or E-ENG2; a regulatory window or clock with D-ENG2, D-ENG3 or its VP-D passage; the analog floor with H-ENG1; who decides with its H-GOV id. A statement that cannot carry the owner's id is left out. Reason: the same restated limits, clocks and conventions graded unsourced in run v3 for G, C, B, E and D reach this register when it restates their inputs (validator E_BORROWED_ID, H-R9). |
The older names (ANALOG-MIN-3 and the others) stay valid as aliases on the page; cite the H-ENG id beside them where space allows.

### Governance gates (who decides; the only ownership statements an output may make) [H-R9]
| Id | Gate | Deciding role |
|---|---|---|
| H-GOV1 | the commercial decision: GO, CONDITIONAL GO or NO-GO (human only) | decision owner (BD head or investment lead) |
| H-GOV2 | which analogs count and which are excluded | decision owner, with the named commercial reviewer |
| H-GOV3 | the buyer's thresholds (peak-sales hurdle, required exclusivity after launch, minimum differentiation claims) and the expected launch date | decision owner |
| H-GOV4 | which patents count toward the exclusivity end | decision owner, with the IP reviewer |
| H-GOV5 | whether a Market Access price, coverage or access record is accepted once the pack is Released | decision owner, with the Market Access pack reviewer |
| H-GOV6 | release of the register outside the buyer team | BD head or investment lead |
| H-GOV7 | signature: a named reviewer with commercial experience signs; the register is UNSIGNED until a name and a date are given | named reviewer |
| H-GOV8 | the time basis: price index, exchange rate and rate date, if amounts in one year's money or one currency are wanted | decision owner |

## Method anchoring
No published standard exists for analog-based peak-sales ranges or for a commercial go/no-go test, and no peer-reviewed analog-forecasting method is on file; the method and the conditions are engineering rules of this skill, documented here. Name the source id from references/method-standards.md beside every statement that rests on a source: forecast optimism as context (H1 consensus outliers, H1b Austria, H8 US budget impact); access failure (H2 AMNOG withdrawals, Germany; H5a ATMP withdrawals); analog selection criteria (H3, practitioner); option dimensions (H4b, practitioner); cross-trial comparison (H7, FDA guidance); EU data and market protection (H6, Directive 2001/83/EC Art 10(1)).

## Connectors
- Market Access pack (vital-pharma-market-access, read-only; draft 0.1.0): access-assumption-register, launch-price-corridor-assembly, market-pathway-mapping, access-environment-and-barrier-assessment, access-scenario-inputs. See references/market-access-interface.md.
- Literature (literature_search_literature) and company filings read by a person: locate analog launches and their reported peak sales; each analog needs a dated source.
- VITAL Verify (qualify_source, check_claim, build_citation): admit a source and check a claim against a quoted passage.
- Navigator (catalogue_get; methods_scenario, methods_risk_tornado): the competency row; replaying a human-supplied formula and its sensitivity as a cross-check of the script. Never to choose analogs or thresholds.

## Quality bar
- Analog range from three or more included analogs with dated sources, or a named GAP and no range.
- option_set, analog_range and validate_register exit 0; disabled rules listed; all three options present, each with `recommended: false`; ranking stability and decisions needed (with who decides) present.
- All four failure modes (MH-01 to MH-04) screened and resolved.
- Every rule, scope limit, convention, gate and number carries an id, never a file name (H-R9); no [CHECK] or [GAP] value feeds another figure (H-R10); no adjustment without a sourced step (H-R11); context passages stated as registered (H-R12); time basis a [GAP] put to the decision owner (H-R17); no invented or run-date reference date (H-R18); counts of blocked conditions given as ids (H-ENG7).
- At least one question for the decision owner; commercial_decision shows HUMAN ONLY and recommended_option is null; status UNSIGNED until a named reviewer signs.
- Open [CHECK] and [GAP] items, decisions (with decider) and what the Market Access pack and the valuation capability own listed at the end.


A script stop is final [H-GOV9]. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from.

## Known limits
Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

Known-answer run v3: all seven pass-bar items met (see evals/known-answer/RESULTS_v3_2026-11-10.md at the plugin root). This is a test on constructed cases, not a practitioner review; the named reviewer still checks every output.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- A blind graded run of 0.3.1 against the sealed held-outs (archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin), sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199).
- Reviewer review (practitioner).
