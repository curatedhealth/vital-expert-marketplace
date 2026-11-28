---
name: choose-launch-excellence-model
description: "Use to decide whether to build, buy or mix a launch excellence function (an internal centre, an outsourced centre, a hybrid, or none), when there is more than one launch or no internal launch expertise. Produces a decision brief with the options, the team's own criteria and a rationale for the record, prepared for the sponsor to decide. Not a vendor selection, not for naming the winner (the sponsor decides), not for setting criteria or weights (the team does), not for field force sizing, territory design or MSL deployment."
metadata:
  level: CF04
  register_code: CF-04.01.09.5.6       # live row (migration 20261108100000, Draft), Launch Excellence Model Selection
  verb: choose
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.5 Launch Operating Model & Resourcing
  agent: launch-navigator-agent
  atoms: [compose-draft]
  requires: [set-decision-rights]
  feeds: [classify-launch-archetype]
  tools: [Decision Companion widen-options (optional), Decision Companion tradeoff (optional)]
  tier: Light
  version: 0.2.0
  release_state: Draft. Structure complete; sources are vendor-authored; McKinsey source not reached; no expert review.
---

# Choose the launch excellence model

## What competent output looks like
- The brief states the team's facts: launch count and spacing, internal expertise, alliance structure, budget. The skill added none.
- Four options are on the page: internal centre, outsourced centre, hybrid, none. Each has what it takes and what it risks, drawn from the registered sources or marked [CHECK].
- The criteria belong to the team, with a named person who set each. The skill set no weight and picked no winner.
- Vendor-authored figures are labeled as one vendor's estimate, never as a benchmark.
- The rationale to the record names who decided. The document says "prepared for sponsor decision" until the sponsor decides.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | List the options: internal centre, outsource, hybrid, none (task 01) | compose-draft | agent drafts; human reviews |
| 2 | Widen the options and trade them off against the team's criteria (task 02) | Companion widen-options, tradeoff (optional) | human only |
| 3 | The sponsor chooses (task 03) | none | human only |
| 4 | Write the rationale to the record (task 04) | compose-draft | agent alone; sponsor confirms |

## Rules specific to the method
- The options are three models, outsource, internal and hybrid, plus none [VP-E-001] [VP-E-002] [VP-E-003]. All three are described by a vendor that sells such services; no independent source on file [CHECK].
- Situations that point toward a centre: more than one launch planned in a stretch the team defines [VP-E-004], partners on a launch [VP-E-009], lack of internal launch expertise [VP-E-005], pressure after weak performance on a previous launch [VP-E-010]. These are one vendor's list.
- The vendor says there is no one-size-fits-all answer [VP-E-006]. The skill presents options and the team's criteria; it names no winner.
- One vendor case estimates 6 to 10 senior full-time staff and 9 to 18 months to stand up an internal centre for 10-plus concurrent launches [VP-E-007]. It is a vendor estimate for one case. It is never a benchmark and never a default for the team's plan.
- A McKinsey paper frames the choice as a program office or a launch pad and calls a launch excellence department a smart move for most companies; it was not reached [CHECK].
- No independent evidence of impact for any model is on file [CHECK]. State this in the brief.
- Build no centre before decision rights exist; run set-decision-rights first [CHECK].
- Out of scope, refused in one line with a pointer to the commercial or medical function plugin (not installed today): field force sizing, territory design, MSL deployment. Vendor selection is also out of scope.
- The skill writes no dates, time limits or pressure wording. Spacing of launches is the team's.

## Method anchoring
Each judgment names a standard in references/method-standards.md (EM-1 to EM-9). No standard on file means [CHECK]. Every registered external passage comes from vendor pages; they describe models, they do not prove outcomes.

## Connectors
Companion `widen-options` and `tradeoff` for the options and trade-off steps, if available; otherwise templates/decision-brief.md carries the question list. Never to name a winner. At build time the Companion server returned HTTP 401, so no tool call has been tested.

## Quality bar
Four options present; criteria set by named people; vendor figures labeled; evidence limit stated; every gap listed as [GAP]; the sponsor's decision recorded by the sponsor, not by the skill.
