---
name: run-launch-retrospective
description: "Use after the value-realization gate, or at a review point the team set, to compare intended with actual launch results, learn without blame, record lessons with owners and playbook changes, propose and curate patterns, and assemble the next-launch seed. Produces a retrospective report, pattern records with the steward's decision, and a next-launch seed. Not a performance review of people, not an automatic pattern publisher (a named steward decides), not for scoring anything."
metadata:
  level: CF04
  register_code: CF-04.01.09.1.3        # live row (existing CF04; migration 20261108100000 re-parents it under CF-04.01.09.2 and keeps the code, Draft)
  verb: review
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.2 Launch Performance
  agent: launch-navigator-agent
  atoms: [classify-text-labels, compare-against-criteria, compose-draft]
  requires: []
  feeds: [build-launch-scenarios, classify-launch-archetype, design-gate-framework]
  tools: [scripts/prediction_error.py, Decision Companion learning-loop (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; no known-answer expert review; steps 7 and 8 rest on LEX method detail only (open gap Q1).
---

# Run the launch retrospective

## What competent output looks like
- Intended results and actual results sit side by side, from the frozen KPIs, the decision log and the trajectory history; anything not on file is [GAP].
- The session was blame-free with a trained facilitator named by the team [CHECK: no reachable source for the blame-free and facilitator rule, RR-1]. Root causes are marked controllable or not controllable [CHECK]. No person is scored (platform rule).
- Every lesson is a general rule with a named owner, and every playbook change names who accepts it [CHECK: RR-2b].
- Launch attributes are coded in the team's own scheme so the launch can serve as an analog later.
- Prediction error is computed from the decision records by the script, using limits the team set; open records are closed through the learning loop.
- Every proposed pattern carries scope, type, evidence basis, counter-signals, and a named steward's decision (promote, defer or reject) [LEX: VP-L-001, VP-L-002, VP-L-004; not external method]. No pattern is made available by the skill or by a script.
- The next-launch seed lists what carries forward and marks every missing part as [GAP].
- The script exits 0, or every finding is listed as [GAP] in the report.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Assemble intended versus actual (task 01) | compose-draft | agent alone; owners check |
| 3 | Blame-free session and root causes (task 02) | none | human only (trained facilitator) |
| 4 | Lessons as general rules with owners; playbook changes (task 03) | none | agent drafts; human decides |
| 5 | Code launch attributes; close prediction records (task 04) | classify-text-labels; scripts/prediction_error.py; Companion learning-loop (optional) | agent drafts and runs; human confirms |
| 6 | Propose patterns (task 05) | compare-against-criteria (criteria = the pattern schema in references/method-standards.md) | agent drafts; human reviews |
| 7 | Steward classifies and decides each pattern by name (task 06) | none | human only |
| 8 | Assemble the next-launch seed (task 07) | compose-draft | agent drafts; human accepts |
| 9 | Assemble the report and check (task 08) | compose-draft; scripts/prediction_error.py | agent alone; steward accepts the lessons |

## Rules specific to the method
- The retrospective is about the launch, not about people. A lesson that names a person as the cause is rewritten as a general rule or removed (FM-RQ-1).
- A pattern is never made available automatically. The steward promotes, defers or rejects it, by name, after the checks in task 06. The skill records the decision and does not make it (FM-RQ-4).
- Patterns live in workspace pages for now (owner closure of Q-11). A later Memory store is not assumed; the pattern page pointer is the link field.
- LEX thresholds, review days and promotion scores are shown as prompts labeled "example", never as defaults. The team sets every limit the script uses.
- Confidence is stated in percent. Importance and satisfaction style 1 to 10 scales are not used for confidence.
- No calendar entries, no time limits, no pressure wording. Review points are the team's.
- No external method for pattern libraries was found; steps 6 to 8 (pattern proposal, steward decision, next-launch seed) are LEX method detail, labeled LEX, and marked [CHECK] (open gap Q1). The LEX passages are VP-L-001 to VP-L-008 in references/verbatim-passages.json.
- The team's own recent launches are a first benchmark only as a question to ask ("How did our last three launches perform vs. expectations?") [VP-E-001], not a rule.

## Method anchoring
Each judgment names a standard in references/method-standards.md (RR-1 to RR-9) and the passages in references/verbatim-passages.json (external ids VP-E, LEX ids VP-L). No standard on file means [CHECK]; no formula source for prediction error is an open gap (RR-6, [CHECK]).

## Connectors
Decision Companion `learning-loop` to close open records (prediction error), if available; otherwise the question list in task 04 is used. Navigator `decide_*` tools only to read records the team already made. VITAL Verify `check_claim` for any cited external source, if available; otherwise [CHECK]. Never to name a pattern's value, score a lesson or decide a promotion.

## Quality bar
Script exit 0 or every finding listed as [GAP]; no lesson without an owner; no pattern without a steward's named decision; the report shows the facilitator's name; the report is blame-free; the seed lists every missing part.
