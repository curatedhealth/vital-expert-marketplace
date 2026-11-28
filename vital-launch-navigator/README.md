# VITAL · Launch Navigator (Draft, v0.1.0)

CF02 plugin for capability CF-04.01.09 Portfolio & Launch Excellence. It companions the Ontology Navigator and hosts the work on how launch strategy, execution and decisions are managed. Function plugins cover the functional work (regulatory pathway, pricing and reimbursement analysis, valuation, competitive landscape); this plugin consumes their outputs and never produces them.

**Status:** Draft. All 32 skills (16 in wave 1, 16 in wave 2) are built to Draft: every kit present, scripts tested, plugin lint clean at Standard tier except six Light-tier skills the lint wrongly expects to have scripts (known conflict). Each skill carries a verbatim-passage register built from the originals it could reach; the VERIFIED share of reference rows is reported in the run report and varies by skill. No back-test and no expert review. **Code pending:** 14 skills carry a CF04 code whose register row does not exist yet. Nothing here is released to customers.
Design package and decisions: `docs/claude-project/launch-navigator/` (gitignored). Framework rows: migration `20261108100000` (applied; CF03 `CF-04.01.09.5`, CF04 `.5.2`-`.5.6` and `.4.8`).

## Tier
Standard (authoring standard section 5b): known-answer cases from public sources with fictional inputs, then practitioner review. One skill (`classify-launch-trajectory`) is proposed as Full tier (its back-test set is not built, so it is Standard for now).

## Rules this plugin follows
- People score; the AI never scores. No skill picks an option, sets a weight or threshold, or signs. Every script refuses to run without team-set numbers.
- Numbers in LEX material (gate day counts, thresholds, percentages) are examples, never defaults.
- Evidence classes: M measured, V asserted by a document, H design proposal. [CHECK] = rule not traced to a dated primary source. [GAP] = fact missing, never filled.
- Offline first: every skill works on data the team provides; connectors add data and are cited.
- No dates, deadlines or urgency in any output; schedules are set by the team.

## What is in this plugin
| Part | Path | Role |
|---|---|---|
| Recommended agent | agents/launch-navigator-agent.md | WORKER: system prompt, owned competencies, human gates |
| Capability map | skills/launch-navigator-capability-map/ | five missions, steps, "use when" register |
| Job skills (32) | skills/<verb-object>/ | CF04, one verb each, kitted to the Draft stage (see the map for code-pending rows) |
| Connectors | connectors.md | live tools, use-for / never-for, offline fallback |
| Commands | commands/ | seven entry points (each opens a skill; see the map) |
| Automations | automations/ | three, team-set schedules |

## Back-test and expert review
Back-test: not run (no skill has a back-test or practitioner review yet). Known-answer cases use fictional inputs only.

## Flags
[CHECK] means a rule is not traced to a dated primary source. [GAP] means a fact is missing and was not filled.

## Depends on
vital-core-atoms (CF05): classify-text-labels, compare-against-criteria, compose-draft, extract-requirements-from-source, rank-by-consequence. Companion skills (Decision Companion) and Navigator tools are used through their connectors.

## Not covered and known conflicts
Field force sizing, territory design, MSL deployment (other functions). Regulatory pathway analysis, reference-pricing analysis, asset valuation, competitive landscape (function plugins; their outputs are inputs here). Safety signal handling (pharmacovigilance).

Known conflicts: six skills are Light tier or script-free by spec (build-wave-plan, choose-launch-excellence-model, classify-launch-archetype, decide-course-correction, plan-war-room, run-red-team-review) and the Standard-tier lint expects scripts and tests for each, so each shows two findings. decide-course-correction stays Standard with no script by owner ruling (its heuristic is a question list); its finding belongs to this same lint-versus-tier conflict, and a change request asks that the lint follow the skill's declared tier.
