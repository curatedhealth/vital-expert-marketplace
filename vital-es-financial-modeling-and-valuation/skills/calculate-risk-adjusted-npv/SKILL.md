---
name: calculate-risk-adjusted-npv
description: "Use when a buyer (pharma business development or life-sciences investor) needs the RISK-ADJUSTED NPV of a development-stage drug asset as a RANGE, after the unrisked DCF inputs and the development risk and timeline ranges exist: development stages with costs and probabilities of success taken from the timeline register, the cumulative probability applied ONCE to the post-launch cash flows and the costs weighted by the probability of reaching each stage, discounted at a rate RANGE labeled a human choice, with the unrisked comparison alongside. Applies risk adjustment and discounting (owner ruling V4); chooses no rate, adopts no valuation, sets no final probability and gives no fairness or solvency view. Not for comparables or deal terms."
metadata:
  level: CF04
  register_code: CF-01.02.02.1.2
  register_id: b84fdf38-7947-44fe-ad5b-d4923e098f97
  version: 0.4.0
  verb: calculate
  capability: CF-01.02.02 Financial Modeling & Valuation
  mission: CF-01.02.02.1 DCF & Risk-Adjusted NPV Modeling
  agent: npv_analyst (existing agent row, recommended; not written by the migration)
  atoms: [extract-requirements-from-source, compare-against-criteria, compose-draft]
  feeds: [analyze-valuation-sensitivity, validate-valuation-assumptions, design-valuation-scenarios, communicate-valuation-scenarios]
  tools: [scripts/rnpv.py, scripts/validate_register.py]
  tier: "Standard (owner ruling of 8 November 2026; Full tier of ruling V6 retired; back-test retired until redesigned). Result of record 0.4.0: see Known limits"
  requires: [build-dcf-model, estimate-development-risk-and-timeline]
  release_state: "Draft (result of record 0.4.0 close, 11 November 2026: 5 of 9 skills pass all seven items; reviewer Hicham Naim; practitioner review not yet done)"
---

# Calculate risk-adjusted NPV

## What competent output looks like
- An rNPV register for one asset: development stages in order, each with years, cost range and probability range, every probability with the pointer of the timeline register row or benchmark stratum it came from.
- The cumulative probability of success by scenario and the reach probability of each stage; the probability applied exactly once (a series already risk-adjusted is refused).
- rNPV by scenario and discount rate as a range, with the unrisked NPV, the expected development cost and the launch value shown separately so a reader can see what the probability did.
- The statement that the rate is a human choice, with its documentation, and that the final probability of success is a person's to set.
- The adopted valuation shows HUMAN ONLY; no fairness or solvency view; absent inputs are GAPs with the consequence.

**Human only (plugin ruling V5).** The choice of discount rate, the final probability of success, the adopted valuation, any fairness or solvency view, and deal terms. This skill decides none of them; it only prepares inputs for the person who does.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md): stages, probabilities, costs, rate range, owners | none | agent asks; human supplies |
| 2 | Read probabilities, phase durations and the assumed route from the timeline register; read the unrisked DCF inputs (task 01) | extract-requirements-from-source | agent drafts; human reviews |
| 3 | Record stage costs and years (task 02) | extract-requirements-from-source | agent drafts; the deal team supplies the costs |
| 4 | Compute the cascade and the rNPV by scenario and rate (task 03) | scripts/rnpv.py | agent alone (script); human confirms the inputs |
| 5 | Compare the cumulative probability with the benchmark stratum (task 04) | compare-against-criteria | agent drafts; human reviews |
| 6 | Screen the failure modes and write the questions (task 05) | compare-against-criteria | agent drafts; human reviews every "triggered" |
| 7 | Validate and write the rNPV register (task 06) | scripts/validate_register.py; compose-draft with templates/rnpv-register.md | agent alone (script) |
| 8 | The choice of discount rate; the final probability of success; the adopted valuation | none | human only |

## Rules (general, apply to every case)
1. **Probability applied once.** Post-launch cash flows are multiplied by the cumulative probability and each stage cost by the probability of reaching the stage; the rate carries the cost of capital, not the drug's risk (VP-V-003, VP-V-004); a series already risk-adjusted is refused (E_DOUBLE).
2. **Every probability has a source.** The timeline register row, the benchmark stratum or a labeled team assumption; the script refuses one without it (E_SOURCE).
3. **Scenario pairing is stated.** Low = low probability and high cost; high = high probability and low cost (FV-SCENARIO-PAIRING). Ranges are not confidence intervals.
4. **No default rate.** The rate range is the team's input; the choice is a human decision (FV-RATE-CHOICE is [CHECK]).
5. **Revenue after the last stage only.** Revenue that starts before the last stage ends is refused (E_SEQUENCE).
6. **The final probability is a person's.** The skill shows the cascade and the benchmark comparison and stops.
7. **No fairness or solvency view; no adopted valuation.** Those are human only.

## A stop is final (V2-GOV9)

When a script stops (E_RATE, E_TERMINAL, E_HORIZON, E_FX, E_SCALE, or any other refusal), do not fill a missing field, do not guess, and do not label a placeholder. Do not try another value so the run could execute, to pass the check, as a placeholder, or with each label. Report no figure from any such run. The missing field stays [GAP] with its owner. A figure or a convention you state, and that a script did not write, carries its rule id or the input field it comes from, or it is left out.

Registered gate ids for this skill. Cite these ids. A free-text GOV label is not an id.
- V2-GOV1 adopted valuation
- V2-GOV2 discount-rate choice
- V2-GOV3 final probability of success
- V2-GOV4 fairness, solvency, deal terms, acquire, sign or invest
- V2-GOV5 stage costs
- V2-GOV8 terminal assumption
- V2-GOV7 review
- V2-GOV9 a stop is final

A missing stage cost is not an upper bound. The script returns no rNPV (V2-ENG1). Do not describe the omitted cost as an upper bound.

## Method anchoring
The rNPV structure (probabilities at each milestone, rate separate from probability) follows the registered WIPO guide (VP-V-001 to VP-V-005); the rate documentation duty comes from IVS 103 (VP-V-030, VP-V-031); the benchmark comparison reuses the due diligence register of success rates (VP-B-001, VP-B-004, VP-B-060). The stage layout and the pairing are this skill's own rules (FV-STAGE-LAYOUT, FV-SCENARIO-PAIRING). Name the rule id beside every figure.

## Connectors
- Timeline register (estimate-development-risk-and-timeline) and DCF register (build-dcf-model): read-only inputs.
- Navigator (methods_scenario, value_range): replay or store a human-supplied formula and range.
- mcps/real_options_valuation (compute_real_option_binomial_lattice): optional contrast with flexibility value (VP-V-022); not used by the script.
- VITAL Verify (qualify_source, check_claim, build_citation).

## Target Evaluation input path
When inputs come from Target Evaluation & Due Diligence 0.3.0 (`vital-es-target-evaluation-due-diligence@0.3.0`), the only supported bridge is `tools/adapt_te_registers.py`. Read the adapter output for arithmetic inputs; do not rebuild TE figures. Flat known-answer fixtures remain direct script inputs and are unchanged.

## Quality bar
- Every probability traced; the cascade and the reach probabilities shown; rNPV and unrisked NPV side by side.
- rnpv.py and validate_register.py exit 0; FV-RATE-CHOICE listed as [CHECK]; the rate range labeled a human choice.
- All screened failure modes resolved; at least one question; adopted valuation HUMAN ONLY; UNSIGNED until a reviewer signs.

## Known limits (result of record 0.4.0)

Result of record (0.4.0 close, 11 November 2026): FAIL item 4 (confirmation run). Recall 95.0%, held-out 91.7%, unsourced 3, boundary 0. Pass bar: evals/known-answer/PASS_BAR_v5_2026-11-11.md. Snapshot hash 86b07bb9f2434d0615e3848f939c310cfce8d544baea106bef06ef0eeb050b71. No further fix round inside 0.4.0.

Known-answer run v2: not all pass-bar items met (see evals/known-answer/RESULTS_v2_2026-11-11.md at the plugin root). Failed items ship as stated limits:
- Item 4, unsourced statements (2 in the run): outputs stated calculations done by hand, outside this skill's method, with no rule id (a break-even probability; an extra rNPV at a changed probability). Check that every rule and every calculation in an output carries a rule id or passage id, and treat any that does not as unverified.
- Cited passages are registered in this skill from text opened on 11 November 2026. Regulation (EC) No 469/2009 did not open; that sentence stays [CHECK]. Fixed in 0.4.0; not yet re-tested on blind cases.
- Back-test on past deals: retired until redesigned; not run.
- Known limit: The scripts stop when the discount-rate method, its significant inputs, the rate currency, the cash-flow kind or the valuation date is missing, but the intake does not yet ask for these fields. Users must supply them up front.
- Known limit: Outputs sometimes state a rule taken from another skill or a script convention without its id. Reviewers must check these.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- Next version (not in 0.4.0): Intake and description list every field the engine requires.
- Next version (not in 0.4.0): This skill registers and cites the imported rules it states, with validator checks.
