---
name: define-signal-rules
description: "Use to turn the team's watched feeds and register signposts into signal rules in one grammar: metric, detector, limits, window, severity, response, arc, route and assumption link, then back-check the rules on a team-supplied history. Produces a rule table, a false-alarm back-test and a link to the register. Not for copying a rule list from the dossier, not for choosing limits (the team does), and never for handling safety signals (they go to pharmacovigilance as a read-only pointer)."
metadata:
  level: CF04
  register_code: CF-04.01.09.2.5        # code pending: row to be created from wave2_cf04_rows/define-signal-rules.json
  verb: define
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.2 Launch Performance
  agent: launch-navigator-agent
  atoms: [classify-text-labels, compose-draft]
  requires: [design-control-tower, build-assumption-register]
  feeds: [track-launch-performance, decide-course-correction]
  tools: [scripts/signal_rules_eval.py, Decision Companion premortem (optional)]
  tier: Standard
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer cases written, not yet reviewed by a practitioner.
---

# Define signal rules

## What competent output looks like
- Every rule uses the one grammar in templates/rule-table.md; no rule code is shared with any LEX catalog.
- Every series rule has a detector, parameters and limits that a named person set from the team's own baseline or analog band. The skill supplies none; the script refuses without them.
- The detector set was chosen and frozen before monitoring started, and the number of rules is small enough that every one has a named response owner [CHECK].
- Safety metrics are routed to pharmacovigilance as a read-only pointer row; no commercial severity or response is assigned [VP-E-012] [VP-L-005].
- The back-test shows how many alarms the rules raise on a quiet baseline.
- Event rules (one trigger, no series) are logged by hand with the same log entry.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Team picks the detector set and freezes it (task 01) | none | human only |
| 3 | Team sets limits, windows and severities (task 02) | none | human only |
| 4 | Back-check on a team-supplied history (task 03) | scripts/signal_rules_eval.py | agent alone |
| 5 | Route safety metrics to pv; label root-cause claims by evidence class (task 04) | classify-text-labels | agent drafts; human decides |
| 6 | Owners accept responses; decider accepts the severity map; publish (task 05) | compose-draft | agent alone; decider accepts |

## Rules specific to the method
- A run-rule detector is a team choice; common choices are one point beyond three sigma, two of three beyond two sigma on one side, four of five beyond one sigma on one side, eight on one side of the center [VP-E-001] [VP-E-002] [VP-E-003] [VP-E-004]. These are examples of published forms, not defaults.
- Each added rule raises the false-alarm rate: one rule alone gives a false alarm about once in 371 points on average, and four together about once in 91.75 [VP-E-005] [VP-E-006]. The team decides whether the cost is worth paying [VP-E-007].
- Limits come from the team's own baseline; do not change them without a stated reason [VP-E-008], and small baselines make the real behavior differ from the assumed one [VP-E-009].
- Stage the handling of a signal: detect, validate, confirm, analyze and prioritize, assess and recommend. This is borrowed from the pharmacovigilance process as an analogy [VP-E-010] [VP-E-011]. Validate before acting: a signal may be an artifact of the data.
- Attribute a root cause only after the whole sequence is viewed: one vendor's full-history analysis moved the share of cancellations attributed to payers from 13% to almost 40% [VP-E-013] [VP-E-014] (vendor, one data set).
- Every rule has defined thresholds, severities and response owners [VP-L-003]; severity words are watch, act, escalate and the response times are the team's.
- Numeric limits in LEX tables (for example "15% below trajectory") are illustrations and are never used as inputs [VP-L-001].
- No published pharma launch source applies run rules to launch indicators; this use is the design package's own suggestion [CHECK].

## Method anchoring
Each judgment names a standard in references/method-standards.md (SR-1 to SR-13). No standard on file means [CHECK].

## Connectors
A pharmacovigilance system is function-owned and read-only; used only to confirm that the pointer row exists. Decision Companion `premortem` outputs can supply candidate signposts. Never used to set limits.

## Quality bar
Script exit 0; every [GAP] listed; no rule without a named response owner; no safety metric in a commercial route; the severity map accepted by the decider by name; the record says "prepared, not signed".
