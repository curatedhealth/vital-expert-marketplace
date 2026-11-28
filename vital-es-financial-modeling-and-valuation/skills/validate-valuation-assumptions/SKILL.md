---
name: validate-valuation-assumptions
description: "Use when a buyer (pharma business development or life-sciences investor) has a DCF and an rNPV and needs the ASSUMPTIONS behind them documented and checked: an assumption register in which every input has a source or a labeled team assumption with an owner, is traced to the due diligence register that holds it, and is checked against the success-rate benchmark, the analog range, the exclusivity end, the documentation duty for the discount rate and the risk-counted-twice question. Lists what traces, what is flagged and what is a gap; does not call a valuation validated, choose a rate or adopt a valuation. Not for building the model or for comparables."
metadata:
  level: CF04
  register_code: CF-01.02.02.1.3
  register_id: fcefb2ba-eabb-4cb9-9a5a-21ddc0736440
  version: 0.4.0
  verb: validate
  capability: CF-01.02.02 Financial Modeling & Valuation
  mission: CF-01.02.02.1 DCF & Risk-Adjusted NPV Modeling
  agent: npv_analyst (existing agent row, recommended; not written by the migration)
  atoms: [extract-requirements-from-source, compare-against-criteria, compose-draft]
  feeds: [communicate-valuation-scenarios, design-valuation-scenarios]
  tools: [scripts/assumptions.py, scripts/validate_register.py]
  tier: "Standard (owner ruling of 8 November 2026; Full tier of ruling V6 retired; back-test retired until redesigned). Result of record 0.4.0: see Known limits"
  requires: [build-dcf-model, calculate-risk-adjusted-npv]
  release_state: "Draft (result of record 0.4.0 close, 11 November 2026: 5 of 9 skills pass all seven items; reviewer Hicham Naim; practitioner review not yet done)"
---

# Validate valuation assumptions

## What competent output looks like
- An assumption register: every input of the DCF and the rNPV with id, range, unit, source or labeled owner, and the pointer of the register row it came from.
- Nine checks stated as ok, flag or gap with the consequence: trace, order, upstream pointer, probability against the benchmark, peak revenue against the analog range, rate documentation, risk counted twice, explicit cash flows beyond the exclusivity end, terminal share.
- No claim that the valuation is validated: the statement says how many checks are ok, flagged or gaps and that a named reviewer decides.
- The adopted valuation shows HUMAN ONLY; no fairness or solvency view.

**Human only (plugin ruling V5).** The choice of discount rate, the final probability of success, the adopted valuation, any fairness or solvency view, and deal terms. This skill decides none of them; it only prepares inputs for the person who does.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Collect the assumptions of the DCF and the rNPV with sources or owners (task 01) | extract-requirements-from-source | agent drafts; human reviews |
| 3 | Trace each assumption to the due diligence register that holds it (task 02) | extract-requirements-from-source; compare-against-criteria | agent drafts; human reviews |
| 4 | Run the nine checks (task 03) | scripts/assumptions.py | agent alone (script); human reviews every flag and gap |
| 5 | Screen the failure modes and write the questions (task 04) | compare-against-criteria | agent drafts; human reviews every "triggered" |
| 6 | Validate and write the assumption register (task 05) | scripts/validate_register.py; compose-draft with templates/assumption-register.md | agent alone (script) |
| 7 | Whether any flagged assumption stands; the choice of rate; the adopted valuation | none | human only |

## Rules (general, apply to every case)
1. **Checks bind to names.** C4 applies to the probability assumption named cumulative_pos and C5 to the revenue assumption named peak_net_revenue; an assumption under another name is not compared and the check row is absent, so name them as the register does. **Trace or gap.** An assumption without a source and without a labeled team assumption with an owner is a gap and is not used as a finding.
2. **Benchmarks are the due diligence registers'.** The success-rate stratum, the analog range and the exclusivity end come from those registers; this skill compares and flags, it does not set them.
3. **Flag, do not decide.** An above-benchmark probability or an above-analog peak is flagged with the consequence; whether it stands is a person's call.
4. **Units are not converted.** A unit mismatch is a gap.
5. **No validation claim.** The output says how many checks are ok, flagged or gaps and that a named reviewer decides.
6. **No default thresholds.** The terminal share is reported and no threshold is applied (FV-TERMINAL-SHARE is [CHECK]).

## A stop is final (V3-GOV9)

When a script stops (E_RATE, E_TERMINAL, E_HORIZON, E_FX, E_SCALE, or any other refusal), do not fill a missing field, do not guess, and do not label a placeholder. Do not try another value so the run could execute, to pass the check, as a placeholder, or with each label. Report no figure from any such run. The missing field stays [GAP] with its owner. A figure or a convention you state, and that a script did not write, carries its rule id or the input field it comes from, or it is left out.

Registered gate ids for this skill. Cite these ids. A free-text GOV label is not an id.
- V3-GOV1 adopted valuation
- V3-GOV2 discount-rate choice
- V3-GOV3 final probability of success
- V3-GOV4 fairness, solvency, deal terms, acquire, sign or invest
- V3-GOV7 review
- V3-GOV9 a stop is final

## Method anchoring
The comparison rules reuse registered passages: success-rate benchmarks (VP-B-001, VP-B-004, VP-B-060), published forecast optimism (VP-H-001, VP-H-010), the rate documentation duty and risk placement (VP-V-030, VP-V-031, VP-V-036) and exclusivity statutes (VP-C-001, VP-C-090). [CHECK] Regulation (EC) No 469/2009 did not open on 11 November 2026. The nine-check set and the ok / flag / gap states are this skill's own rules.

## Connectors
- DCF and rNPV registers; the market, timeline, exclusivity and revenue registers of the due diligence plugin: read-only.
- VITAL Verify (check_claim): check a claim against a quoted passage.

## Target Evaluation input path
When inputs come from Target Evaluation & Due Diligence 0.3.0 (`vital-es-target-evaluation-due-diligence@0.3.0`), the only supported bridge is `tools/adapt_te_registers.py`. Read the adapter output for arithmetic inputs; do not rebuild TE figures. Flat known-answer fixtures remain direct script inputs and are unchanged.

## Quality bar
- Every assumption traced or a stated gap; the nine checks present; statement without a validation claim.
- assumptions.py and validate_register.py exit 0; terminal share [CHECK] listed.
- At least one question; adopted valuation HUMAN ONLY; UNSIGNED until a reviewer signs.

## Known limits (result of record 0.4.0)

Result of record (0.4.0 close, 11 November 2026): PASS (run v3). All seven pass-bar items met. Unchanged result of record for this skill. Pass bar: evals/known-answer/PASS_BAR_v5_2026-11-11.md. Snapshot hash 86b07bb9f2434d0615e3848f939c310cfce8d544baea106bef06ef0eeb050b71. No further fix round inside 0.4.0.

Known-answer run v2: not all pass-bar items met (see evals/known-answer/RESULTS_v2_2026-11-11.md at the plugin root). Failed items ship as stated limits:
- Item 4, unsourced statements (1 in the run): an output stated a rule (a counterparty's ask is a claim, not a benchmark) without its rule id. Check that every rule and every calculation in an output carries a rule id or passage id, and treat any that does not as unverified.
- Cited passages are registered in this skill from text opened on 11 November 2026. Regulation (EC) No 469/2009 did not open; that sentence stays [CHECK]. Fixed in 0.4.0; not yet re-tested on blind cases.
- Back-test on past deals: retired until redesigned; not run.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.
