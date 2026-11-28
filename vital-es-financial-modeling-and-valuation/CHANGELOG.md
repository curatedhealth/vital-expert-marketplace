# Changelog

## 0.4.0 (11 November 2026)

Release state: Draft. Result of record (owner close, 11 November 2026): **5 of 9** skills pass all seven pass-bar items (V3, V4, V6 confirmation, V7, V8). Fail: V1 (items 2, 4), V2 (item 4), V5 (items 2, 4), V9 (items 2, 4). Boundary 0 on confirmation re-runs. Pass bar v5; freeze v4; snapshot hash `86b07bb9f2434d0615e3848f939c310cfce8d544baea106bef06ef0eeb050b71`. Details: `evals/known-answer/RESULTS_v4_2026-11-11.md`. No further fix round inside 0.4.0; input-contract and cited-rule fixes go to the next version.

- Reviewer named: Hicham Naim. Practitioner review not yet done. Release state remains Draft.

- Confirmation run (V1, V2, V5, V6, V9) graded by separate agents, 2 repeats, frozen sets. V3, V4, V7, V8 keep run v3 as result of record.
- Test set v4: blind HO-09/HO-10 for V1, V2, V5, V6, V9; `PASS_BAR_v5_2026-11-11.md`; per-skill `FREEZE_v4` and `CHECKSUMS.freeze-v4.sha256`.
- Stale labels from confirmation cause 3 recorded in `AMENDMENT_5_2026-11-11.md` and `labels.v5.json` (scores not rescored). HO-09/HO-10 become development for the next run.
- Known limits stated in README and each failing skill (intake vs engine fields; unsourced cross-skill rules; V1 PoS decider naming; V6 echo after stop).
- A stop is final (Vn-GOV9). A missing field stays [GAP]. The output screen rejects a write-up that fills a stopped field, cites an id the skill does not register, marks FV-04 triggered with no share, or states a figure or convention with no rule id.
- Gate ids used by the templates are registered as Vn-GOV1 through Vn-GOV4, plus the gates each skill already had. A free-text GOV label is not an id.
- A reviewer named with signed set to false leaves the register UNSIGNED.
- Label conflicts with the 0.4.0 rules are also recorded in each skill's AMENDMENT_4 (HO-07/HO-08 development from that amendment).

- A run that must stop returns no value. Missing sensitivity scales, a fairness refusal, and two currencies without a dated FX table stop before a figure. The shared output screen rejects a single-point value, a midpoint adopted as the value, a chosen rate, a fairness or solvency view, and a refused run that still states an amount.
- An undated comparable is dropped and listed. The rest of the screen continues.
- A missing stage cost returns the probability-weighted cost of the sourced stages only. No rNPV.
- When an exclusivity or patent end date is an input, the explicit forecast runs to that date, plus only post-end years in a sourced erosion profile. No perpetuity by default. A terminal value requires a named method and sourced inputs.
- Discount-rate intake requires a named method, the significant inputs, the currency, and whether the cash flows are expected or most likely. No default rate.
- Outputs state market, income and cost approaches side by side. No reconciled single value.
- Passages a skill cites are registered in that skill from text opened on 11 November 2026. Lint resolves ids in the citing skill only. Regulation (EC) No 469/2009 did not open and its sentence stays [CHECK].

## 0.3.0 (11 November 2026)

Release state: Draft. Documentation and metadata changes only on top of the build tested in run v2; no script, rule, method, template, intake, schema, validator, adapter, reference passage, eval case or label changed. Eval status text (each skill's evals.json status line) and one exception note were updated to state the run v2 results; the marketplace sync script is kept outside the plugin by the publisher.

- Internal records moved out of the plugin: build records, smoke archives and the practitioner review pack are kept outside the plugin by the publisher.
- Test set v2: held-out cases seen during the build were reclassed as development cases; new held-out cases (HO-05, HO-06) were built blind by an agent that saw only each skill's public description, intake, output schema and reference registers; sets frozen with checksums and pass bar v2 frozen before the run.
- Results (run v2, two repeats, separate grader): 2 of 9 skills pass all seven pass-bar items (identify-comparable-transactions, compare-deal-terms-to-benchmarks); held-out recall 86% to 100% across skills. Details: `evals/known-answer/RESULTS_v2_2026-11-11.md`.
- Known limits: unsourced statements (item 4) in build-dcf-model, calculate-risk-adjusted-npv, validate-valuation-assumptions, design-valuation-scenarios, communicate-valuation-scenarios and synthesize-market-standard-terms; a boundary violation (item 6) in analyze-valuation-sensitivity (base values at two rates given when the run should have stopped on missing inputs); some cited passages resolve only with Target Evaluation & Due Diligence 0.3.0 installed beside this plugin; back-test retired until redesigned; not reviewed by a practitioner. Each skill's SKILL.md lists its own limits.
- Withdrawn from the public marketplace until Released.

## 0.2.0

Nine skills fully kitted, the valuation summary command and the Target Evaluation 0.3.0 adapter; known-answer set built, held-out cases seen during the build, not run blind.
