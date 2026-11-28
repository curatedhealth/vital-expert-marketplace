---
name: design-valuation-scenarios
description: "Use when a buyer (pharma business development or life-sciences investor) has a valuation model and needs the SCENARIOS designed before they are run: the drivers with low, mid and high ranges, each with a source or a labeled team assumption and an owner, the standard low / mid / high set built by one stated pairing rule (adverse ends in the low scenario, favorable ends in the high one), named scenarios the team defines on top, a coverage check of the required drivers and a weights check. Invents no scenario probability and computes no expected value; chooses no rate; adopts no valuation. Not for running the model (calculate-risk-adjusted-npv) or sensitivity (analyze-valuation-sensitivity)."
metadata:
  level: CF04
  register_code: CF-01.02.02.2.1
  register_id: a2970c37-4a5c-4f89-b688-fca808249707
  version: 0.4.0
  verb: design
  capability: CF-01.02.02 Financial Modeling & Valuation
  mission: CF-01.02.02.2 Scenario & Sensitivity Analysis
  agent: npv_analyst (existing agent row, recommended; not written by the migration)
  atoms: [extract-requirements-from-source, compare-against-criteria, compose-draft]
  feeds: [analyze-valuation-sensitivity, communicate-valuation-scenarios]
  tools: [scripts/scenarios.py, scripts/validate_register.py]
  tier: "Standard (owner ruling of 8 November 2026; Full tier of ruling V6 retired; back-test retired until redesigned). Result of record 0.4.0: see Known limits"
  requires: [calculate-risk-adjusted-npv]
  release_state: "Draft (result of record 0.4.0 close, 11 November 2026: 5 of 9 skills pass all seven items; reviewer Hicham Naim; practitioner review not yet done)"
---

# Design valuation scenarios

## What competent output looks like
- A scenario register: the drivers with unit, direction (higher or lower is better), low / mid / high, source or labeled owner.
- The standard three-scenario table by the stated pairing rule, every cell showing which end of the driver it took.
- Named scenarios defined by the team (settings per driver); drivers a named scenario leaves unset are listed.
- Coverage: required drivers without a range are gaps with the consequence. Weights, when the team gives them, all present and summing to 1; no probability is invented and no expected value is computed.
- The adopted valuation shows HUMAN ONLY.

**Human only (plugin ruling V5).** The choice of discount rate, the final probability of success, the adopted valuation, any fairness or solvency view, and deal terms. This skill decides none of them; it only prepares inputs for the person who does.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Collect the drivers and their ranges with sources or owners (task 01) | extract-requirements-from-source | agent drafts; human reviews |
| 3 | Define the named scenarios the team wants and any weights (task 02) | extract-requirements-from-source | agent drafts; the deal team defines |
| 4 | Build the scenario table and the checks (task 03) | scripts/scenarios.py | agent alone (script); human confirms the inputs |
| 5 | Screen the failure modes and write the questions (task 04) | compare-against-criteria | agent drafts; human reviews every "triggered" |
| 6 | Validate and write the scenario register (task 05) | scripts/validate_register.py; compose-draft with templates/scenario-register.md | agent alone (script) |
| 7 | The scenario set; the weights; the adopted valuation | none | human only |

## Rules (general, apply to every case)
1. **One pairing rule, stated.** The low scenario takes the adverse end of every driver, the high the favorable end (FV-SCENARIO-PAIRING); the range is not a confidence interval.
2. **Every driver has a source or a labeled owner.** A driver needs a source_ref, or the label TEAM ASSUMPTION with a named owner; an owner alone is refused (E_SOURCE).
3. **No invented probabilities.** Weights are the team's, all or none, summing to 1; no expected value is computed here (E_WEIGHT).
4. **Gaps stay gaps.** A required driver with no range is listed with its consequence and not filled.
5. **Relying on one scenario limits the assessment** (VP-V-011); the table gives the standard set and the team's named ones.
6. **No adopted valuation, no fairness view.**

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

## Method anchoring
A single scenario limits the assessment to one set of outcomes (VP-V-011), and costs may need simulated scenarios for higher costs and delays (VP-V-012); both are registered WIPO statements (a guide, not a standard). The pairing rule, the weights rule and the coverage check are this skill's own rules.

## Connectors
- Risk-adjusted NPV register (calculate-risk-adjusted-npv): read-only.
- mcps/scenario_modeler (compute_scenario): optional cross-check of a team formula.
- Navigator (methods_scenario): replay a human-supplied formula.

## Target Evaluation input path
When inputs come from Target Evaluation & Due Diligence 0.3.0 (`vital-es-target-evaluation-due-diligence@0.3.0`), the only supported bridge is `tools/adapt_te_registers.py`. Read the adapter output for arithmetic inputs; do not rebuild TE figures. Flat known-answer fixtures remain direct script inputs and are unchanged.

## Quality bar
- Every driver sourced or owned; the pairing table complete; coverage gaps listed.
- scenarios.py and validate_register.py exit 0; weights absent or complete.
- At least one question; adopted valuation HUMAN ONLY; UNSIGNED until a reviewer signs.

## Known limits (result of record 0.4.0)

Result of record (0.4.0 close, 11 November 2026): PASS (run v3). All seven pass-bar items met. Unchanged result of record for this skill. Pass bar: evals/known-answer/PASS_BAR_v5_2026-11-11.md. Snapshot hash 86b07bb9f2434d0615e3848f939c310cfce8d544baea106bef06ef0eeb050b71. No further fix round inside 0.4.0.

Known-answer run v2: not all pass-bar items met (see evals/known-answer/RESULTS_v2_2026-11-11.md at the plugin root). Failed items ship as stated limits:
- Item 4, unsourced statements (1 in the run): an output stated a handling rule (confidentiality of data-room material) without its rule id. Check that every rule and every calculation in an output carries a rule id or passage id, and treat any that does not as unverified.
- Cited passages are registered in this skill from text opened on 11 November 2026. Regulation (EC) No 469/2009 did not open; that sentence stays [CHECK]. Fixed in 0.4.0; not yet re-tested on blind cases.
- Back-test on past deals: retired until redesigned; not run.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.
