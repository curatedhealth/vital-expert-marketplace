---
name: close-readiness-gaps
description: "Use when a readiness dimension is below the team's bar and someone must decide how to close it: restate each gap as an outcome, list closure options including accepting the gap and delaying, record who chose and who owns it, and escalate critical-path blockers to a named forum. Produces a gap closure plan and a register check. Not for finding gaps (use assess-launch-readiness), not for project planning, and it never chooses an option, names an owner or sets a time limit."
metadata:
  level: CF04
  register_code: CF-04.01.09.4.3        # live row (migration 20261108100000, Draft)
  verb: close
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.4 Launch Readiness
  agent: launch-navigator-agent
  atoms: [rank-by-consequence, compose-draft]
  requires: [assess-launch-readiness]
  feeds: [assess-launch-readiness, run-gate-review]
  tools: [scripts/gap_register_check.py]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional and unreviewed; no expert review.
---

# Close readiness gaps

## What competent output looks like
- Each gap is a dimension whose median fell below the team's bar. A dimension at or above the bar is not listed as a gap.
- Each gap is restated as an outcome: what will be observably true when it is closed [CHECK] (CG-2).
- The option set always includes "accept the gap" and "delay", next to the closure options the team thinks of.
- A person chose the option, and that person is named. A person owns the gap, and that person is named. [CHECK] (CG-1) The skill never marks a gap "assigned" without an owner.
- Accepting a gap is a recorded decision with a named person, not a quiet default.
- Every critical-path blocker has a named escalation forum [CHECK] (FM-G5). Decision rights follow the team's own authority matrix. A decision-rights framework such as RAPID gives clear decision roles with one person who decides [VP-E-001, VP-E-002]; using it for gap escalation is the team's choice [CHECK].
- Nothing carries a date, a time limit or pressure wording wording. The team sets those.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md); restate each gap in outcome language (task 01) | none (the criterion is the team's bar, not an atom) | agent drafts; human reviews |
| 2 | List closure options including accept and delay (task 02) | none | agent alone |
| 3 | Choose an option and name the owner (task 03) | none | human only |
| 4 | Escalate critical-path blockers to the named forum (task 04) | rank-by-consequence (only when asked, to order gaps) | agent drafts; human decides |
| 5 | Check the register and update the scorecard record (task 05) | scripts/gap_register_check.py; compose-draft | agent alone |

## Rules specific to the method
- The team's bar decides what is a gap. The script exits 2 without the bar and its setter.
- A person chooses. The skill lists options and consequences; it does not recommend, rank by preference or pick.
- Closure is an outcome, not an activity: "payer outreach completed" is an activity; "each in-scope market has a written coverage position" is an outcome [CHECK] (method standard CG-2).
- Acceptance of a gap is recorded with a name [CHECK] (CG-3). A silent accept is a finding.
- Ordering by consequence is offered only on request, and the order is a draft for the team.

## Method anchoring
Each judgment names a standard in references/method-standards.md (CG-1 to CG-5) and a registered passage in references/verbatim-passages.json. No passage on file means [CHECK].

## Connectors
None live. Decision rights come from the team's authority matrix (design-gate-framework); the Companion `daii` skill helps a team fill one. Never to choose an option. Without connectors, the register is a file and the script checks it.

## Quality bar
Script exit 0, or every finding listed in the plan; every gap below the team's bar has a named owner and a named chooser, or `[GAP]`; every critical-path blocker has a named forum; nothing was chosen, owned or dated by the skill.
