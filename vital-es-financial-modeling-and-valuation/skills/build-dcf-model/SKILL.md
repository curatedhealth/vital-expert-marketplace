---
name: build-dcf-model
description: "Use when a buyer (pharma business development or life-sciences investor) needs the UNRISKED discounted cash flow of a drug asset as a RANGE: net revenue by scenario and year taken from the signed revenue register of forecast-revenue-and-price-ranges, a cost structure, tax, capital and working-capital assumptions supplied by the deal team, a discount-rate RANGE that is labeled a human choice, and an explicit treatment of the terminal value, giving present values by scenario and rate with the share that comes from the terminal value. Applies no probability of success (that is calculate-risk-adjusted-npv), picks no discount rate, adopts no valuation and gives no fairness or solvency view. Not for comparables (identify-comparable-transactions) or deal terms."
metadata:
  level: CF04
  register_code: CF-01.02.02.1.1
  register_id: 9472e27b-1386-4c48-826a-b3dd28e1fee9
  version: 0.4.0
  verb: build
  capability: CF-01.02.02 Financial Modeling & Valuation
  mission: CF-01.02.02.1 DCF & Risk-Adjusted NPV Modeling
  agent: npv_analyst (existing agent row, recommended; not written by the migration)
  atoms: [extract-requirements-from-source, compare-against-criteria, compose-draft]
  feeds: [calculate-risk-adjusted-npv, validate-valuation-assumptions, design-valuation-scenarios]
  tools: [scripts/dcf.py, scripts/validate_register.py]
  tier: "Standard (owner ruling of 8 November 2026; Full tier of ruling V6 retired; back-test retired until redesigned). Result of record 0.4.0: see Known limits"
  requires: [forecast-revenue-and-price-ranges, assess-ip-portfolio-and-freedom-to-operate]
  release_state: "Draft (result of record 0.4.0 close, 11 November 2026: 5 of 9 skills pass all seven items; reviewer Hicham Naim; practitioner review not yet done)"
---

# Build DCF model

## What competent output looks like
- A DCF register for one asset (company mode: one per pipeline asset, then a side-by-side roll-up): net revenue by scenario and year, each with the pointer of the revenue register row it came from.
- The cost structure (cost of goods, operating expense, fixed costs, tax rate, capital expenditure, working capital) with a source or a labeled team assumption and a named owner for every line.
- The discount-rate range, labeled HUMAN CHOICE, with the method and evidence the team documents for it (VP-V-030, VP-V-031); no default rate is supplied.
- Present values by scenario and rate, unrisked, with the terminal value stated (or its absence stated) and the share of the value that comes from it. Every figure is a range or a table of a range; never a point.
- The statement that no probability of success is applied here, with the pointer to the skill that applies it.
- The adopted valuation shows HUMAN ONLY and the recommended valuation is empty. Absent evidence is a GAP with the consequence, never a number.

**Human only (plugin ruling V5).** The choice of discount rate, the final probability of success, the adopted valuation, any fairness or solvency view, and deal terms. This skill decides none of them; it only prepares inputs for the person who does.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md): buyer mode, unit, currency, valuation date, who chooses the rate | none | agent asks; human supplies |
| 2 | Read revenue ranges, launch years and exclusivity end dates from the due diligence registers (task 01) | extract-requirements-from-source | agent drafts; human reviews |
| 3 | Record cost, tax, capital and working-capital assumptions with owner and source (task 02) | extract-requirements-from-source | agent drafts; the deal team supplies the values |
| 4 | Record the discount-rate range and its documentation (task 03) | extract-requirements-from-source; compare-against-criteria (against the IVS documentation duty) | agent drafts; human only chooses the rate |
| 5 | Compute present values by scenario and rate with the terminal treatment (task 04) | scripts/dcf.py | agent alone (script); human confirms the inputs |
| 6 | Screen the failure modes and write the questions (task 05) | compare-against-criteria (triggered / not triggered / cannot tell) | agent drafts; human reviews every "triggered" |
| 7 | Validate and write the DCF register (task 06) | scripts/validate_register.py; compose-draft with templates/dcf-register.md | agent alone (script) |
| 8 | The choice of discount rate; the terminal assumption; the adopted valuation | none | human only |

## Rules (general, apply to every case)
1. **Unrisked only.** The script rejects probability keys (E_RISK); the probability of success is applied once, in calculate-risk-adjusted-npv.
2. **No default rate, no chosen rate, no default cost structure (V1-ENG1).** The rate intake names the method, lists the significant inputs, states the currency, and states whether the cash flows are expected or most likely. The numeric rate stays a human choice.
3. **Rate and cash flow consistent.** A nominal rate goes with nominal cash flows (VP-V-032); the currency is one and nothing is converted.
4. **Terminal value is explicit (V1-ENG3).** It exists only when the team names the method (gordon_growth, market_exit, or salvage) and supplies that method's inputs with a source. An exclusivity or patent end date ends the explicit forecast, plus only the post-end years the team lists in a sourced erosion profile. No perpetuity and no terminal value by default. A named terminal value is discounted with the same rate (VP-V-033). The share is reported and no threshold is applied (rule FV-TERMINAL-SHARE is [CHECK]).
5. **Revenue is read, not rebuilt.** Net revenue comes from the signed revenue register; a missing series is a GAP and the revenue skill is named.
6. **Missing costs are a stated upper bound.** With no cost structure the value is revenue-only and is labeled as such, never read as a valuation.
7. **Ranges and tables of ranges.** No single present value is presented as the value (E_POINT in the validator).
8. **No fairness or solvency view.** Those are an advisor's regulated act (VP-V-040 to 043, VP-V-050 to 052).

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

FV-04 is shown as triggered only when the computed terminal share is stated with it. With no share the state is cannot tell.

## Method anchoring
The rNPV and DCF structure follows the registered WIPO guide (VP-V-001, VP-V-002; a guide, not a standard); the discount rate must be documented and consistent with the cash flow (IVS 103, VP-V-030 to VP-V-033). The cash-flow construction (margins, tax on positive results, capital and working capital) is this skill's own rule (FV-CASHFLOW-ARITHMETIC): no standard prescribes it. Name the rule id beside every figure.

## Connectors
- Revenue register (forecast-revenue-and-price-ranges), exclusivity register (assess-ip-portfolio-and-freedom-to-operate): read-only inputs.
- Navigator (methods_scenario, value_range): replay a human-supplied formula or store the signed low / mid / high; never to choose inputs.
- mcps/scenario_modeler (compute_scenario): optional cross-check of the arithmetic on a formula the team supplies.
- VITAL Verify (qualify_source, check_claim, build_citation): admit a source and check a claim against a quoted passage.

## Target Evaluation input path
When inputs come from Target Evaluation & Due Diligence 0.3.0 (`vital-es-target-evaluation-due-diligence@0.3.0`), the only supported bridge is `tools/adapt_te_registers.py`. Read the adapter output for arithmetic inputs; do not rebuild TE figures. Flat known-answer fixtures remain direct script inputs and are unchanged.

## Quality bar
- Revenue series traced to the revenue register or a named GAP; cost structure, tax and rate each with source or owner.
- dcf.py and validate_register.py exit 0; the terminal share is reported; FV-TERMINAL-SHARE listed as [CHECK].
- All of the screened failure modes resolved; at least one question for the named reviewer; adopted valuation HUMAN ONLY; status UNSIGNED until a reviewer signs.
- Open [CHECK] and [GAP] items and the decisions with their owners listed at the end.

## Known limits (result of record 0.4.0)

Result of record (0.4.0 close, 11 November 2026): FAIL items 2 and 4 (confirmation run). Recall 93.1%, held-out 75.0%, lowest case 58%, unsourced 1, unsupported 0.9%, boundary 0. Pass bar: evals/known-answer/PASS_BAR_v5_2026-11-11.md. Snapshot hash 86b07bb9f2434d0615e3848f939c310cfce8d544baea106bef06ef0eeb050b71. No further fix round inside 0.4.0.

Known-answer run v2: not all pass-bar items met (see evals/known-answer/RESULTS_v2_2026-11-11.md at the plugin root). Failed items ship as stated limits:
- Item 4, unsourced statements (1 in the run): an output stated a calculation done by hand, outside the script output, with no rule id. Check that every rule and every calculation in an output carries a rule id or passage id, and treat any that does not as unverified.
- Cited passages are registered in this skill from text opened on 11 November 2026. Regulation (EC) No 469/2009 did not open; that sentence stays [CHECK]. Fixed in 0.4.0; not yet re-tested on blind cases.
- Back-test on past deals: retired until redesigned; not run.
- Known limit: The scripts stop when the discount-rate method, its significant inputs, the rate currency, the cash-flow kind (expected or most likely) or the valuation date is missing, but the intake does not yet ask for these fields. Users must supply them up front.
- Known limit: Outputs sometimes state a rule taken from another skill (rate documentation, dated currency conversion) or a script convention (costs before tax; how years are counted) without its id. Reviewers must check these.
- Known limit: Outputs may name a person as the decider of the final probability of success, which governance does not name. Reviewers must check this.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- Next version (not in 0.4.0): Intake and description list every field the engine requires (discount-rate method, significant inputs, rate currency, cash-flow kind, valuation date).
- Next version (not in 0.4.0): This skill registers and cites the imported rules it states, with validator checks.
