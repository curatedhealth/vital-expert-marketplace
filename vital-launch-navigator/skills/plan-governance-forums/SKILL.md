---
name: plan-governance-forums
description: "Use to define the forums that govern the launch: purpose, members, decision authority, inputs, outputs and escalation. Frequencies are set by the team. Produces a forum register and a lint report. Not an org chart, not a meeting calendar the agent invents, not the decision-rights matrix (use set-decision-rights), and not field force sizing, territory design or MSL deployment (refuse and point to the commercial or medical function plugin)."
metadata:
  level: CF04
  register_code: CF-04.01.09.5.3        # live row, Draft, name "Launch Governance Forum Planning"
  verb: plan
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.5 Launch Operating Model & Resourcing
  agent: launch-navigator-agent
  atoms: [compose-draft]
  requires: [set-decision-rights]
  feeds: [plan-war-room, run-gate-review]
  tools: [scripts/forum_lint.py]
  tier: Light
  version: 0.2.0
  release_state: Draft. Structure complete; no expert review.
---

# Launch governance forum planning (plan-governance-forums)

## What competent output looks like
- Every forum has a purpose, named members, a stated authority (decide, advise or inform), inputs, outputs, an escalation target and a named owner.
- A forum that decides names exactly one decider, a person; a committee advises.
- Each frequency was written by a named person on the team; the skill supplies none, and an unset frequency is listed as [GAP].
- No two forums share a remit.
- Members and authority are read from the decision-rights matrix; the forum register adds no new decider.
- A request about field force size, territories or MSL deployment is refused in one line and pointed to the commercial or medical function plugin.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Offer the forum-type template as prompts (task 01) | none | agent drafts; human reviews |
| 3 | Team selects the forums the launch needs and sets each frequency (task 02) | none | human only |
| 4 | Fill members and authority from the decision-rights matrix (task 03) | compose-draft | agent drafts; human reviews |
| 5 | Lint, then the sponsor approves (task 04) | scripts/forum_lint.py | agent alone; sponsor approves |

## Rules specific to the method
- Agree the frequency and the focus of touchpoints with senior leadership, and set a full-year review schedule once the forums exist; this comes from one vendor case with no outcome data [VP-E-001] [VP-E-002].
- Give each forum one clear mandate; where accountability is diluted across functions, decisions stall [VP-E-003] (discussion document, not a study).
- Separate decision forums from implementation forums [CHECK].
- A forum that holds decision authority has a decider named in the decision-rights matrix; otherwise it advises [CHECK].
- The LEX forum set (steering, regional check-in, launch room, daily stand-up, global-local sync) is a list of examples from one LEX page [VP-L-001] [VP-L-002] [VP-L-003] [VP-L-004] [VP-L-005]; other LEX pages list a different set. Frequencies and phases in those rows are the team's to set and are never defaults.
- A situation room with a clear mandate from top management is described in a McKinsey compendium that this lane could not open [CHECK].

## Method anchoring
Each judgment names a standard in references/method-standards.md (GV-1 to GV-8). No standard on file means [CHECK].

## Connectors
Decision Companion `daii` for the decision-rights matrix if available; otherwise the matrix from set-decision-rights is the input. None live for forum design.

## Quality bar
Script exit 0 or each finding listed as [GAP]; no forum that decides without one named decider; the sponsor's approval recorded by name; the document says "prepared for approval".
