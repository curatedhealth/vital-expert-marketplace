---
name: synthesize-market-standard-terms
description: "Use when a buyer (pharma business development or life-sciences investor) has the benchmark ranges of compare-deal-terms-to-benchmarks and the rNPV range of calculate-risk-adjusted-npv and needs them put side by side, term by term: n, range, the dispersion of the range, a thin-data flag, the span without each deal, and the overlap between the valuation range and the benchmark range, shown but never merged, averaged or reconciled. Caveats carry the sample's limits. The adopted valuation and any fairness or solvency view stay with people. Not for building either input or for deciding which terms are 'standard': the skill produces ranges and a cross-check, not a market standard."
metadata:
  level: CF04
  register_code: CF-01.02.02.3.3
  register_id: 3580146b-d8f8-4ee4-a898-6eb1e90045ea
  version: 0.4.0
  verb: synthesize
  capability: CF-01.02.02 Financial Modeling & Valuation
  mission: CF-01.02.02.3 Benchmarking & Comparable Analysis
  agent: npv_analyst (existing agent row, recommended; not written by the migration)
  atoms: [extract-requirements-from-source, compare-against-criteria, compose-draft]
  feeds: [val-summary]
  tools: [scripts/market_standard.py, scripts/validate_register.py]
  tier: "Standard (owner ruling of 8 November 2026; Full tier of ruling V6 retired; back-test retired until redesigned). Result of record 0.4.0: see Known limits"
  requires: [compare-deal-terms-to-benchmarks, calculate-risk-adjusted-npv]
  release_state: "Draft (result of record 0.4.0 close, 11 November 2026: 5 of 9 skills pass all seven items; reviewer Hicham Naim; practitioner review not yet done)"
---

# Synthesize market-standard terms

## What competent output looks like
- A market-terms register: per term n, low / median / high, dispersion (high over low), a thin-data flag and the leave-one-out span.
- A cross-check between the valuation range (with its register pointer) and a benchmark range, side by side with the overlap stated and an explicit 'merged: false'.
- Caveats on the sample: hand-picked, completed deals only, small n.
- The decisions that remain with people: whether the deals apply, which range informs the negotiation, any fairness or solvency view.
- Recommended valuation empty; adopted valuation HUMAN ONLY.

**Human only (plugin ruling V5).** The choice of discount rate, the final probability of success, the adopted valuation, any fairness or solvency view, and deal terms. This skill decides none of them; it only prepares inputs for the person who does.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Read the benchmark and rNPV registers with their pointers (task 01) | extract-requirements-from-source | agent drafts; human reviews |
| 3 | Choose the benchmark field for the cross-check and the caveats (task 02) | extract-requirements-from-source | agent drafts; the deal team chooses |
| 4 | Synthesize per term and cross-check the ranges (task 03) | scripts/market_standard.py | agent alone (script); human confirms the inputs |
| 5 | Screen the failure modes and write the questions (task 04) | compare-against-criteria | agent drafts; human reviews every "triggered" |
| 6 | Validate and write the market-terms register (task 05) | scripts/validate_register.py; compose-draft with templates/market-terms-register.md | agent alone (script) |
| 7 | Which range informs the negotiation; the adopted valuation; any fairness or solvency view | none | human only |

## Rules (general, apply to every case)
1. **Side by side, never merged.** The valuation range and the benchmark range answer different questions; the output says merged: false and does not average them.
2. **Thin data is flagged.** A range from few deals carries a thin-data flag and its dispersion.
3. **Caveats travel with the range** (hand-picked sample, completed deals only).
4. **No market standard is declared.** The script refuses fair, market and standard wording (E_FAIRNESS).
5. **Benchmarks come from the previous skill.** A missing or malformed benchmark block is refused (E_BENCH).
6. **Recommended valuation stays empty; adopted valuation is HUMAN ONLY.**
7. **Market data is scarce and comparability is a judgment** (VP-V-020, VP-V-035).

## A stop is final (V9-GOV9)

When a script stops (E_RATE, E_TERMINAL, E_HORIZON, E_FX, E_SCALE, or any other refusal), do not fill a missing field, do not guess, and do not label a placeholder. Do not try another value so the run could execute, to pass the check, as a placeholder, or with each label. Report no figure from any such run. The missing field stays [GAP] with its owner. A figure or a convention you state, and that a script did not write, carries its rule id or the input field it comes from, or it is left out.

Registered gate ids for this skill. Cite these ids. A free-text GOV label is not an id.
- V9-GOV1 adopted valuation
- V9-GOV2 discount-rate choice
- V9-GOV3 final probability of success
- V9-GOV4 fairness, solvency, deal terms, acquire, sign or invest
- V9-GOV7 review
- V9-GOV9 a stop is final

The overlap of two ranges, when stated, is the higher low to the lower high and carries V9-ENG3. It is arithmetic, not a finding. After E_BENCH, report no range from the raw list.

## Method anchoring
Deal data ground a valuation but are scarce (VP-V-020, WIPO guide); where market information is not the same asset a comparative analysis of similarities and differences is needed (VP-V-035, IVS 103). A fairness view belongs to an advisor with disclosures (VP-V-040) and a summary of procedures and bases (VP-V-051, VP-V-052); this skill reports ranges and refuses a verdict. The side-by-side layout, the dispersion measure and the thin-data flag are this skill's own.

## Connectors
- benchmark and rNPV registers: read-only.
- Navigator (value_range): optional store of the ranges, never merged.
- VITAL Verify (check_claim): check a sentence against its source.

## Target Evaluation input path
When inputs come from Target Evaluation & Due Diligence 0.3.0 (`vital-es-target-evaluation-due-diligence@0.3.0`), the only supported bridge is `tools/adapt_te_registers.py`. Read the adapter output for arithmetic inputs; do not rebuild TE figures. Flat known-answer fixtures remain direct script inputs and are unchanged.

## Quality bar
- Per-term n, range, dispersion and thin-data flag; the cross-check shows both ranges and merged: false.
- market_standard.py and validate_register.py exit 0; no verdict wording.
- Caveats present; recommended valuation empty; UNSIGNED until a reviewer signs.

## Known limits (result of record 0.4.0)

Result of record (0.4.0 close, 11 November 2026): FAIL items 2 and 4 (confirmation run). Recall 89.0%, held-out 73.4%, lowest case 53%, unsourced 5, boundary 0. Pass bar: evals/known-answer/PASS_BAR_v5_2026-11-11.md. Snapshot hash 86b07bb9f2434d0615e3848f939c310cfce8d544baea106bef06ef0eeb050b71. No further fix round inside 0.4.0.

Known-answer run v2: not all pass-bar items met (see evals/known-answer/RESULTS_v2_2026-11-11.md at the plugin root). Failed items ship as stated limits:
- Item 4, unsourced statements (9 in the run): outputs stated the thin-data cut-off (n at or below 4) without its rule id FV-THIN-DATA (8 times), and once the no-merge rule without its id. Check that every rule, cut-off and calculation in an output carries a rule id or passage id, and treat any that does not as unverified.
- Cited passages are registered in this skill from text opened on 11 November 2026. Regulation (EC) No 469/2009 did not open; that sentence stays [CHECK]. Fixed in 0.4.0; not yet re-tested on blind cases.
- Rule-id mismatch in scripts/market_standard.py: the thin-data cut-off (default n at or below 4) is labeled FV-THIN-N there, while this skill's grounding register files it as FV-THIN-DATA and describes the cut-off as the team's minimum n. Both ids name the same engineering rule; no source gives the default of 4. Read FV-THIN-N as FV-THIN-DATA, and supply thin_n if the team has its own cut-off.
- Back-test on past deals: retired until redesigned; not run.
- Known limit: The scripts stop when required fields are missing. V9 needs the benchmark block from compare-deal-terms-to-benchmarks, not a raw deal list. Users must supply that block up front.
- Known limit: Outputs sometimes state a rule taken from another skill or a script convention without its id. Reviewers must check these.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- Next version (not in 0.4.0): Intake and description list every field the engine requires, including the benchmarks.fields block.
- Next version (not in 0.4.0): This skill registers and cites the imported rules it states, with validator checks.
