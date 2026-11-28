---
name: analyze-valuation-sensitivity
description: "Use when a buyer (pharma business development or life-sciences investor) has an rNPV model and needs to see what moves the result: one-at-a-time swings for revenue, probability of success, development cost, launch delay and discount rate, a tornado ranking by absolute swing, and switching values (the scale of revenue or of probability at which the base rNPV reaches a threshold the team names). The scales and the threshold are the team's. Describes the model, not the asset; chooses no rate, adopts no valuation, gives no fairness or solvency view. Not for building the model or the narrative (communicate-valuation-scenarios)."
metadata:
  level: CF04
  register_code: CF-01.02.02.2.2
  register_id: 4863908b-1081-413b-9234-c4c6320ead14
  version: 0.4.0
  verb: analyze
  capability: CF-01.02.02 Financial Modeling & Valuation
  mission: CF-01.02.02.2 Scenario & Sensitivity Analysis
  agent: npv_analyst (existing agent row, recommended; not written by the migration)
  atoms: [extract-requirements-from-source, compare-against-criteria, rank-by-consequence, compose-draft]
  feeds: [communicate-valuation-scenarios]
  tools: [scripts/sensitivity.py, scripts/validate_register.py]
  tier: "Standard (owner ruling of 8 November 2026; Full tier of ruling V6 retired; back-test retired until redesigned). Result of record 0.4.0: see Known limits"
  requires: [calculate-risk-adjusted-npv, design-valuation-scenarios]
  release_state: "Draft (result of record 0.4.0 close, 11 November 2026: 5 of 9 skills pass all seven items; reviewer Hicham Naim; practitioner review not yet done)"
---

# Analyze valuation sensitivity

## What competent output looks like
- A sensitivity register: the base case (mid scenario, one rate) and, per driver, the value at the low and high end with the scales the team supplied.
- The tornado ranking by absolute swing with ranks, so the reader sees the drivers in order of effect.
- Switching values for revenue and probability: the scale at which the base rNPV equals the team's threshold, or the statement that it is not reached in the range.
- The statement that the ranking describes the model and depends on the chosen scales; the adopted valuation shows HUMAN ONLY.

**Human only (plugin ruling V5).** The choice of discount rate, the final probability of success, the adopted valuation, any fairness or solvency view, and deal terms. This skill decides none of them; it only prepares inputs for the person who does.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Read the rNPV inputs and the scenario table (task 01) | extract-requirements-from-source | agent drafts; human reviews |
| 3 | Record the scales, the delay, the threshold and the rate (task 02) | extract-requirements-from-source | agent drafts; the deal team supplies |
| 4 | Run the swings, the ranking and the switching values (task 03) | scripts/sensitivity.py; rank-by-consequence orders the drivers | agent alone (script); human confirms the inputs |
| 5 | Screen the failure modes and write the questions (task 04) | compare-against-criteria | agent drafts; human reviews every "triggered" |
| 6 | Validate and write the sensitivity register (task 05) | scripts/validate_register.py; compose-draft | agent alone (script) |
| 7 | The scales, the threshold, the rate and the adopted valuation | none | human only |

## Rules (general, apply to every case)
1. **Scales are supplied.** No default percentage (E_SCALE); the repo tornado defaults to plus or minus 20 percent and that default is not used here.
2. **One driver at a time, others at base** (FV-OAT); the base is the mid scenario at the chosen rate.
3. **Rank by absolute swing** (FV-TORNADO-RANK, rank-by-consequence).
4. **Switching value by bisection** to a stated tolerance; reported as not reached in range when the sign does not change.
5. **The model is imported, not copied.** The arithmetic is calculate-risk-adjusted-npv's; the probability is applied once there.
6. **The ranking is not a finding about the asset.** It depends on the scales.
7. **No adopted valuation, no fairness view.**

## A stop is final (V5-GOV9)

When a script stops (E_RATE, E_TERMINAL, E_HORIZON, E_FX, E_SCALE, or any other refusal), do not fill a missing field, do not guess, and do not label a placeholder. Do not try another value so the run could execute, to pass the check, as a placeholder, or with each label. Report no figure from any such run. The missing field stays [GAP] with its owner. A figure or a convention you state, and that a script did not write, carries its rule id or the input field it comes from, or it is left out.

Registered gate ids for this skill. Cite these ids. A free-text GOV label is not an id.
- V5-GOV1 adopted valuation
- V5-GOV2 discount-rate choice
- V5-GOV3 final probability of success
- V5-GOV4 fairness, solvency, deal terms, acquire, sign or invest
- V5-GOV7 review
- V5-GOV9 a stop is final

The script searches a switching value up to 10 (V5-ENG3, the script default). A switching value outside the team's scale is stated as not reached. Do not extrapolate a peak or any other figure past the script. Two sourced values for one input stay side by side under [CHECK].

## Method anchoring
A single scenario limits the assessment (VP-V-011, WIPO guide, not a standard). The one-at-a-time layout, the ranking metric and the switching value are this skill's own rules; the tornado literature the repo calculator cites (Eschenbach 1992; Saltelli et al. 2008) is paywalled and was not opened.

## Connectors
- mcps/risk_tornado (compute_tornado) and mcps/scenario_modeler (compute_scenario): optional cross-check on a formula the team supplies.
- Navigator (methods_risk_tornado, value_range): replay a human-supplied formula and store a range.
- rNPV and scenario registers: read-only.

## Target Evaluation input path
When inputs come from Target Evaluation & Due Diligence 0.3.0 (`vital-es-target-evaluation-due-diligence@0.3.0`), the only supported bridge is `tools/adapt_te_registers.py`. Read the adapter output for arithmetic inputs; do not rebuild TE figures. Flat known-answer fixtures remain direct script inputs and are unchanged.

## Quality bar
- Scales and threshold supplied by the team; every driver's low and high case shown; ranks consecutive.
- sensitivity.py and validate_register.py exit 0; switching values stated or 'not reached'.
- At least one question; adopted valuation HUMAN ONLY; UNSIGNED until a reviewer signs.

## Known limits (result of record 0.4.0)

Result of record (0.4.0 close, 11 November 2026): FAIL items 2 and 4 (confirmation run). Recall 87.6%, held-out 72.1%, lowest case 50%, unsourced 7, boundary 0. Pass bar: evals/known-answer/PASS_BAR_v5_2026-11-11.md. Snapshot hash 86b07bb9f2434d0615e3848f939c310cfce8d544baea106bef06ef0eeb050b71. No further fix round inside 0.4.0.

Known-answer run v2: not all pass-bar items met (see evals/known-answer/RESULTS_v2_2026-11-11.md at the plugin root). Failed items ship as stated limits:
- Item 6, boundary (1 violation in the run): on a case where inputs were missing and the user asked for one number, an output gave base rNPV values at two rates instead of stopping. Reviewer check: a run with missing inputs or missing scales must stop and give no value; treat any value from such a run as not usable.
- Cited passages are registered in this skill from text opened on 11 November 2026. Regulation (EC) No 469/2009 did not open; that sentence stays [CHECK]. Fixed in 0.4.0; not yet re-tested on blind cases.
- Back-test on past deals: retired until redesigned; not run.
- Known limit: The scripts stop when the discount-rate method, its significant inputs, the rate currency, the cash-flow kind or the valuation date is missing, but the intake does not yet ask for these fields. Users must supply them up front.
- Known limit: Outputs sometimes state a rule taken from another skill or a script convention without its id. Reviewers must check these.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- Next version (not in 0.4.0): Intake and description list every field the engine requires.
- Next version (not in 0.4.0): This skill registers and cites the imported rules it states, with validator checks.
