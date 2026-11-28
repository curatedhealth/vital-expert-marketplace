---
name: assess-launch-readiness
description: "Use when named owners must say, independently and with evidence, how ready each scorecard dimension is at a checkpoint, and the team needs the scores collected, locked and rolled up with spread, weakest dimension and a sensitivity check. Produces a readiness summary and a roll-up report from scores that people entered. Not for deciding go or no-go (use prepare-go-no-go), not for designing the scorecard (use design-readiness-scorecard), not for status reporting, and it never scores or states Pass or Hold."
metadata:
  level: CF04
  register_code: CF-04.01.09.4.1        # live row (migration 20261108100000, Draft)
  verb: assess
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.4 Launch Readiness
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, rank-by-consequence]
  requires: [design-readiness-scorecard]
  feeds: [close-readiness-gaps, run-gate-review]
  tools: [scripts/readiness_rollup.py, Navigator readiness_check (optional, fit to be checked), VITAL Verify check_claim (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional and unreviewed; no expert review.
---

# Assess launch readiness

## What competent output looks like
- Every score was entered by a named person, the dimension's owner, before discussion. The skill never enters, adjusts or suggests a score.
- The scale, the weights and the bar per dimension are the team's. The script exits 2 without them.
- The summary starts with one verdict-free line, for example "3 of 7 dimensions below the team's bar; weakest: access". It never says Pass, Conditional, Hold or Escalate. That word belongs to the decider at the gate.
- The weakest dimension is shown on its own, not only inside the mean.
- Scores with `evidence: none` are kept and flagged, not dropped.
- Every claim an owner cites as evidence is either checked against its quoted passage or marked [CHECK].

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) and evidence request (task 01) | none | agent alone |
| 2 | Each owner scores their own dimension privately (task 02) [CHECK: the protocol steps were not read in the original; VP-E-001 names the protocol only] | none | human only |
| 3 | Collect and lock the scores (task 02) | none | agent alone |
| 4 | Roll up: median, spread, below-bar set, weighted index, sensitivity (task 03) | scripts/readiness_rollup.py | agent alone |
| 5 | Draft the answer-first summary (task 04) | compare-against-criteria (criteria = the team's bar per dimension), rank-by-consequence (only when asked, to order below-bar dimensions) | agent drafts; human reviews |
| 6 | Discussion, then re-score (task 05) | none | human only |
| 7 | Final roll-up with sensitivity (task 05) | scripts/readiness_rollup.py | agent alone |

## Rules specific to the method
- People score, AI never scores. A score entered under a tool or model name is refused.
- Scores are locked before discussion [CHECK] (AR-3). Do not average away a red flag; report the median, the spread and the weakest dimension separately [CHECK] (AR-2). Both are the design package's reading of the Mediating Assessments Protocol, whose steps were not read in the original (VP-E-001 names the protocol only).
- A readiness review is a working session that aligns on progress and next steps, not a "tick the box" audit [VP-E-002], and is held around key milestones [VP-E-003].
- Never state which baseline of launch under-performance applies as fact: published baselines differ by source, sample and comparator. McKinsey 2014: about two-thirds of 210 new drugs missed prelaunch consensus sales expectations in year one [VP-E-005]. Bain 2017: nearly half of launches over eight years under-performed analyst expectations [VP-E-006]. Deloitte 2023: a third of 284 US launches (2012 to 2021) missed expected sales impact [VP-E-007]. Name the source whenever one is quoted.
- No calendar entries, time limit or pressure wording is written. Sequence follows dependency; the team sets the schedule.
- The design package's research found no independent, quantified evidence that a specific readiness scorecard improves launch outcomes; this absence claim has no registered source [GAP] (AR-6). Say so when asked why this method.

## Method anchoring
Each judgment names a standard in references/method-standards.md (AR-1 to AR-8) and a registered passage in references/verbatim-passages.json. No passage on file means [CHECK].

## Connectors
VITAL Verify `check_claim` for any claim an owner cites as evidence. Navigator `readiness_check` may record the final named factor scores (it stores a name and a score and computes no index; fit is [CHECK]). Never to score on a person's behalf, release scores or choose. Without connectors, the script computes on the file the team supplies and unchecked claims stay [CHECK].

## Quality bar
Script exit 0, or every finding listed in the summary; every below-bar dimension has an owner and a next action field (blank is [GAP]); the summary contains no verdict word; the weakest dimension appears on its own line; no score, weight or bar came from the skill.
