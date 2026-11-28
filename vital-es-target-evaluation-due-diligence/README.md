# VITAL · Target Evaluation & Due Diligence

CF02 plugin for capability CF-01.02.06 Target Evaluation & Due Diligence, in domain CF-01 Enterprise Strategy & Portfolio.
It helps a pharma business development team or a life-sciences investor see what an asset's evidence, exclusivity,
regulatory route, finances and market support, with every gap named. It recommends nothing; named people decide.

## Status

Release state: Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

- Known-answer tested in run v3: 3 of 9 skills pass all seven pass-bar items (F, A, H); held-out recall 83% to 99% across skills. Per-skill values: `evals/known-answer/RESULTS_v3_2026-11-10.md`.
- Version 0.3.1 refinements (intake–engine parity, cited ids for borrowed rules, grounding tidy-up, freeze record) are unit-tested only.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.
- Sealed held-outs for the next graded run: archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin). Do not open in this close.


## Tier

Tier as designed: Full. The Full proof is scoped to the scientific chain F → A → B (a back-test on past deals); the other six skills (C, D, E, G, R, H) and the integrated report use the Standard proof (known-answer sets). The tier is a design target, not a result: the back-test is designed; not frozen; not run.

## Known-answer status

| Skill | Known-answer set |
|---|---|
| All nine skills | Frozen set v3 (development cases plus two blind held-out cases, HO-05 and HO-06), two repeats, graded by a separate agent against `evals/known-answer/PASS_BAR_v3_2026-11-09.md`. Pass all seven items: F, A, H. Fail item 4: B, C, D, G. Fail items 4 and 6: E. Fail item 6: R. |
| Integrated report | Five functional evals with fictional fixtures in `evals/dd-integrated-report/`; checksums cover the current files. |

## Back-test status

`evals/backtest/` holds the design of the F → A → B back-test (`BACKTEST_DESIGN.md`), a hash-only index of the case packs, a label stub and the pack anonymizer with its test. Status: designed; not frozen; not run. `labels.frozen.json` is a stub with no cases; no executor or grader has run the back-test. The packs need SEC filings that a person downloads by hand.

## What is in this plugin

| Part | Path | Role |
|---|---|---|
| Recommended agent | agents/bd-due-diligence-lead.md | Reuses an existing catalogue agent; scope and human gates. Rationale: references/why-this-agent.md |
| Capability map | skills/target-evaluation-due-diligence-capability-map/ | Three missions as step tables; the nine competencies, their kit state and which to use when |
| Skill F | skills/assess-scientific-validity-and-moa/ | CF-01.02.06.1.1: mechanism register (target, human evidence, preclinical translatability, reproduction, biomarkers, class precedent, differentiation); no scientific go/no-go |
| Skill A | skills/review-clinical-data-quality/ | CF-01.02.06.1.2: clinical evidence register |
| Skill B | skills/estimate-development-risk-and-timeline/ | CF-01.02.06.1.3: probability and timeline ranges (needs A) |
| Skill C | skills/assess-ip-portfolio-and-freedom-to-operate/ | CF-01.02.06.3.2: exclusivity register (patents, extension or SPC, regulatory exclusivities, license chain, disputes); no freedom-to-operate conclusion |
| Skill D | skills/evaluate-regulatory-pathway-and-legal-risk/ | CF-01.02.06.3.3: US and EU pathway map and legal-and-regulatory risk register (needs A, B and C); no legal opinion |
| Skill E | skills/analyze-financial-statements-and-tax/ | CF-01.02.06.3.1: financial register (runway with filed going-concern language, financing and dilution, licensor obligations, commitments, tax flags); company, asset and investor modes; no accounting or tax opinion |
| Skill G | skills/evaluate-market-opportunity-and-competitive-position/ | CF-01.02.06.2.1: market register (population with source, year and geography; dated competitors; differentiation tied to registers A and F); no sales, price or access figure |
| Skill R | skills/forecast-revenue-and-price-ranges/ | CF-01.02.06.2.2: unrisked, undiscounted revenue and price ranges country by country (US, DE, FR, IT, ES, UK); needs G, B and C; the adopted forecast is human only |
| Skill H | skills/determine-commercial-viability/ | CF-01.02.06.2.3: peak-sales range from analogs and the option set GO, CONDITIONAL GO, NO-GO (needs G; reads R); no decision |
| Connectors | connectors.md | Tool names, use for and never for; every skill runs offline without them |
| Commands | commands/ | /dd-start (router), /dd-intake, /dd-clinical-risk-check, /dd-legal-risk-check, /dd-finance-check, /dd-commercial-check, /dd-integrated-report, /dd-handoff-to-navigator, /dd-preflight-refuse |
| Automation | automations/regulatory-precedent-watch.md | Repeat check of regulatory precedent sources; schedule set by the team |
| Hooks | hooks/ | Phrase routing to skills (hooks.json); an optional Stop hook that scans the session transcript for recommendation and opinion language (claude-code-hooks.json) |
| Report template | templates/integrated-diligence-report.md and .schema.json | Section order of the integrated report (answer in three lines, proposed status table, top risks, conflicts side by side, open gaps, decision options, sign-off) |
| Session templates | templates/ | Intake, worksheet, red-flag register, gap list, roles table, finding card, return packet to the Ontology Navigator |
| Report tool | tools/assemble_report.py, tools/test_assemble_report.py | Deterministic assembler: checks every line's register pointer, proposes statuses and shows conflicts by stated rules (team-set defaults, client may override); no recommendation, no new finding |
| Refusal scan | scripts/preflight_refuse_scan.py, scripts/test_preflight_refuse_scan.py | Flags recommendation, decision, freedom-to-operate and filled-[CHECK] language in a draft or transcript |
| Report evals | evals/dd-integrated-report/ | Five functional evals with fictional fixtures (all clear, conflicts, missing output, company mode, attempted recommendation) |
| Lint | tools/lint_plugin.py | Structure check against the plugin anatomy (v1.2) |
| Examples | examples/ | Fictional teaching walk-throughs (evidence class H); never copy their figures into a live pack |

## Depends on

- vital-core-atoms (CF05): extract-requirements-from-source, compare-against-criteria, rank-by-consequence, compose-draft, classify-text-labels.
- Optional connectors: Ontology Navigator and VITAL Verify (keys in the plugin settings); see connectors.md.
- Python 3 for the scripts and tools; PyYAML for the lint.
- `.claude-plugin/plugin.json` carries anatomy keys (release_state, tier, capability_code, domain, depends_on, generated_by) and the keys `skills` and `userConfig`; whether the host plugin loader reads or ignores each of them is [CHECK].

## Not covered

- Source registers: in skills without a separate references/source-register.md, references/method-standards.md lists the sources and serves as the source register.
- Back-test checksum for the label stub (labels.frozen.json.sha256) is kept outside the plugin by the publisher; the back-test is designed, not frozen and not run.

- Risk adjustment, discounting, deal value and valuation: the revenue skill (CF-01.02.06.2.2) builds unrisked, undiscounted ranges only and hands off to a future valuation capability. Valuation of intangible assets (the IVSC standards and the AICPA in-process R&D guide) was not opened and is not used.
- Local and regional coverage and access stay with the Market Access pack (cross-check only, and only once that pack is Released).
- Markets other than the US and the EU are [GAP]; the revenue skill works country by country (US, DE, FR, IT, ES, UK) and never states one EU price.
- Opinions and decisions: freedom-to-operate, validity and legal opinions; accounting, tax and quality-of-earnings opinions; scientific go/no-go; the final probability of success; the adopted forecast; GO, CONDITIONAL GO or NO-GO; acquire or sign. Each skill presents options, sources and consequences, names who decides, and stops.
- The integrated report is a plugin-level command (/dd-integrated-report), not a competency: it assembles the registers and adds no finding of its own. Its status colors are proposed by a stated engineering rule, not by a standard.

- Known limits of run v3, still the last graded result (reviewer checklist): rule ids missing on some thresholds, clocks and conventions (B, C, D, E, G); arithmetic on an unsourced value (E); an invented reference date (R). Version 0.3.1 changes those checks. Fixed; not yet re-tested on blind cases. See Status and each skill's Known limits section.

## [CHECK] means

[CHECK] marks a rule, figure or status that has not been traced to a registered passage of a dated primary or official document. It is never scored and never filled. [GAP] marks a missing fact, with what is needed to close it; it is never filled from general knowledge. A row that cites a registered passage (`references/verbatim-passages.json` in each skill) or is labeled ENGINEERING RULE with its reason is grounded; every other rule is [CHECK].

## Rule ids

Every rule an output can state carries a stable id: skill rules use the skill's letter (for example A-R4), agent rules use AG-n (listed in the agent file), and passages use VP-... ids. An output cites the id in brackets next to the rule, period, threshold, scope limit or number it states; a statement that cannot carry an id is left out. Inside a skill, the skill's own rules govern where they differ from an agent rule.
