# VITAL · Financial Modeling & Valuation

CF02 plugin for capability CF-01.02.02 Financial Modeling & Valuation, in domain CF-01 Enterprise Strategy & Portfolio
(domain id 49d2d80e-d9ac-44c3-8dbd-162041276806; capability id 7fad2d29-5e96-49e6-bc57-8f8facd467dd).
It gives a pharma business development team or a life-sciences investor a range for the value of a development-stage
asset or company in a deal, with the sensitivity that shows what moves it and every gap named. It recommends nothing;
named people decide.

## Status

Release state: Draft (version 0.4.0). Result of record (11 November 2026): **5 of 9** skills pass all seven pass-bar items. Pass: validate-valuation-assumptions, design-valuation-scenarios, communicate-valuation-scenarios (confirmation run), identify-comparable-transactions, compare-deal-terms-to-benchmarks. Fail: build-dcf-model (items 2, 4), calculate-risk-adjusted-npv (item 4), analyze-valuation-sensitivity (items 2, 4), synthesize-market-standard-terms (items 2, 4). Boundary violations: 0 in every confirmation re-run skill. Pass bar v5; freeze v4; snapshot hash `86b07bb9f2434d0615e3848f939c310cfce8d544baea106bef06ef0eeb050b71`. Details: `evals/known-answer/RESULTS_v4_2026-11-11.md`. No further fix round inside 0.4.0.

- Known limits (plain words; also in each failing skill's SKILL.md):
  - V1, V2, V5, V9: scripts stop when the discount-rate method, significant inputs, rate currency, cash-flow kind or valuation date is missing, but intake does not yet ask for these fields. Users must supply them up front. V9 needs the benchmark block from compare-deal-terms-to-benchmarks, not a raw deal list.
  - V1, V2, V5, V9: outputs sometimes state a cross-skill rule or script convention without its id. Reviewers must check these.
  - V1: outputs may name a PoS decider that governance does not name. Reviewers must check this.
  - V6: after a stop, an output may repeat a supplied range. Reviewers must check this.
- Inputs from Target Evaluation & Due Diligence 0.3.0 are read through the adapter `tools/adapt_te_registers.py`. Passages this plugin cites are registered in the citing skill. Regulation (EC) No 469/2009 did not open on 11 November 2026 and stays [CHECK].
- Back-test: retired until redesigned (see Back-test status).
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.
- Not published: withdrawn from the public marketplace until Released. Only the owner moves the release state.
- No skill, command or summary in this plugin is validated, proven or complete. Nothing here is fit to send outside the buyer team without review by the named people in each skill's governance file.
- Examples are fictional. Their fact patterns cite registered passages; no real transaction is named in the shipped plugin.
- Claims rule: any performance figure states its basis and the record it comes from. The RESULTS_v4 figures are recall on constructed known-answer cases. They are not a practitioner review.

## Tier

Standard (owner ruling of 8 November 2026). The Standard proof is the known-answer sets. The Full-tier back-test on past deals is retired until redesigned. The filing-fidelity set is an optional method check, not the Standard proof; it is frozen and not run.

## Known-answer status

| Skill | Known-answer set |
|---|---|
| All nine skills | Result of record 0.4.0: confirmation run (freeze v4, pass bar v5) for V1, V2, V5, V6, V9; run v3 for V3, V4, V7, V8. 5 of 9 pass. See `evals/known-answer/RESULTS_v4_2026-11-11.md`. |
| Valuation summary | Functional evals with fictional fixtures in `evals/val-summary/`; frozen with checksums. |

## Back-test status

`evals/backtest/` holds the retired design of a back-test on past deals (`BACKTEST_DESIGN.md`, `AMENDMENTS.md`). It was retired before any run and stays retired until redesigned; no executor or grader has run it.

## [CHECK] means

[CHECK] means a rule, figure or status not re-opened against a dated primary document. [GAP] means a missing fact. Neither is ever filled. Every method step, script constant, template field and detection question is traced to a registered verbatim passage (`references/verbatim-passages.json`) or labeled ENGINEERING RULE with a reason; a row without a registered passage is [CHECK] and is never scored.

## Owner rulings built in

This capability owns deal and asset valuation; other valuation competencies are callers and are only named (ruling V1). Scope is deal-level valuation of a development-stage asset or company, markets as in the revenue skill: US, DE, FR, IT, ES, UK (ruling V2). Inputs come from the due diligence plugin and are never rebuilt; a missing input is a [GAP] with its consequence and the skill to run (ruling V3). Risk adjustment and discounting live here and results are ranges with sensitivity, never a point (ruling V4). Human only: the choice of discount rate, the adopted valuation, the final probability of success, any fairness or solvency view, and deal terms; no fairness opinion is ever produced (ruling V5). Navigator and the repo calculators are used where they fit, offline first (ruling V7). The ST03 deal-valuation mission is read-only; this capability feeds it (ruling V8).

## What is in this plugin
| Part | Path | Role |
|---|---|---|
| Recommended agent | agents/valuation-analyst-proposal.md | Proposes reuse of the existing npv_analyst row; scope, gates; no row is written |
| Capability map | skills/financial-modeling-and-valuation-capability-map/ | 3 missions, 9 competencies, use-when register, callers list, ST03 interface |
| V1 | skills/build-dcf-model/ | CF-01.02.02.1.1: unrisked DCF ranges by scenario and rate; terminal-value share; no probability applied |
| V2 | skills/calculate-risk-adjusted-npv/ | CF-01.02.02.1.2: rNPV with the probability applied once, stage by stage; scenario pairing |
| V3 | skills/validate-valuation-assumptions/ | CF-01.02.02.1.3: nine checks of assumptions before a result is used |
| V4 | skills/design-valuation-scenarios/ | CF-01.02.02.2.1: drivers, pairing rule, named scenarios, coverage; no invented weights |
| V5 | skills/analyze-valuation-sensitivity/ | CF-01.02.02.2.2: swings, tornado ranking, switching values; scales supplied by the team |
| V6 | skills/communicate-valuation-scenarios/ | CF-01.02.02.2.3: decision memo structure with a pointer on every line; refuses recommendation and fairness language |
| V7 | skills/identify-comparable-transactions/ | CF-01.02.02.3.1: screens supplied deals against the team's criteria |
| V8 | skills/compare-deal-terms-to-benchmarks/ | CF-01.02.02.3.2: ranges per term, leave-one-out, subject position (not a verdict) |
| V9 | skills/synthesize-market-standard-terms/ | CF-01.02.02.3.3: ranges side by side with the valuation range, never merged |
| Connectors | connectors.md | Confirmed tool names, use for / never for |
| Commands | commands/val-dcf-check.md; commands/val-scenario-check.md; commands/val-comparables-check.md; commands/val-summary.md | One per mission, plus the valuation summary that assembles the competencies' outputs (closing step; the deal lead decides) |
| Summary template | templates/valuation-summary.md and .schema.json | Section order of the valuation summary |
| TE adapter | tools/adapt_te_registers.py, tools/test_adapt_te_registers.py | Maps Target Evaluation 0.3.0 five-register outputs to valuation script inputs (A1–A4); guards UNSIGNED, FX, stage costs, TE known limits; ranges only |
| Summary tool | tools/assemble_valuation_summary.py, tools/test_assemble_valuation_summary.py | Deterministic assembler: checks every line's register pointer, proposes workstream statuses by stated rules, shows conflicts side by side; no recommendation, no new finding |
| Summary evals | evals/val-summary/ | Functional evals with fictional fixtures; frozen with checksums |
| Filing-fidelity set | evals/known-answer/filing-fidelity/ | Four cases (one held-out) rebuilt from disclosed projections and advisor ranges of public merger filings; anonymized; frozen, not run; optional method check, not the Standard proof |
| Known-answer results | evals/known-answer/RESULTS_v4_2026-11-11.md | Result of record 0.4.0: seven pass-bar items with measured values and known limits |
| Retired back-test | evals/backtest/ | Design for a back-test on past deals, retired before any run until redesigned (see AMENDMENTS.md); cases and labels are kept outside the plugin by the publisher, not shipped |
| Lint | tools/lint_plugin.py | Structure check against the authoring standard |

## Depends on

- vital-core-atoms (CF05): extract-requirements-from-source, compare-against-criteria, rank-by-consequence, compose-draft, classify-text-labels.
- vital-es-target-evaluation-due-diligence 0.3.0 (CF-01.02.06): the registers read here (revenue and price ranges, timeline and probability, exclusivity, financial), through the adapter; and the source passages some skills cite. Install it beside this plugin.
- Optional connectors: Ontology Navigator and VITAL Verify (keys in the plugin settings); see connectors.md. Every skill runs offline without them.
- Python 3 for the scripts and tools; PyYAML for the lint.

## Not covered

- No fairness opinion, solvency view or recommended price is produced: those are an advisor's regulated acts (registered rule texts) and the people named in the registers.
- No real-options engine is built (the WIPO guide describes the method; no source opened here prescribes inputs).
- Other valuation competencies (for example brand or portfolio valuation) are callers of this capability and are named in the capability map only.
- The Market Access pack is read side by side only.
- Valuation standards behind a paywall were not opened.
- Left unopened, and not used as method rules: pharmaceutical rNPV methods papers, Saltelli and Eschenbach, deal-term industry surveys, the IFRS 13 standard text, and Damodaran's terminal-value notes (the notes page returned 404 on 11 November 2026).
- IVS text is used only as short excerpts with a source id, section and access date. The standard is not copied. A single reconciled value across approaches is not produced.
- The valuation summary is a plugin-level command (/val-summary), not a competency: it assembles the registers and adds no finding of its own; it recommends nothing, and the deal lead decides (human only). Its proposed statuses follow a stated engineering rule and are not a standard.
