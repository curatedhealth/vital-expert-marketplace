---
name: plan-launch-budget-and-capacity
description: "Use to put cross-functional money and people against each launch step, stage funding to the gates the team defined, and give the Navigator sequence check the capacity it needs. Produces a budget and capacity plan with a demand-versus-capacity table, an over-allocation list, a tranche table tied to gates and a step list exported for the sequence check, prepared for the finance owner and sponsor. Not field force sizing, territory design or MSL deployment, not a P&L, not for approving or releasing spend, not for setting any amount or capacity (people do)."
metadata:
  level: CF04
  register_code: CF-04.01.09.5.5       # live row (migration 20261108100000, Draft), Launch Budget and Capacity Planning
  verb: plan
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.5 Launch Operating Model & Resourcing
  agent: launch-navigator-agent
  atoms: [compose-draft, rank-by-consequence]
  requires: [set-decision-rights]
  feeds: [build-wave-plan, sequence-indications]
  tools: [scripts/capacity_plan.py, scripts/staged_funding.py, Navigator sequence_check, Navigator delegation_place]
  tier: Standard
  version: 0.2.0
  release_state: Draft. Structure complete; scripts tested on fictional cases; McKinsey sources not reached; no expert review.
---

# Plan launch budget and capacity

## What competent output looks like
- The team's step list is the only step list. The skill added no step.
- Every function head named in the plan stated that function's demand and capacity per step, in a unit the team chose. A step with demand and no stated capacity is marked [GAP].
- The over-allocation list comes from the script and the team's numbers. The skill set no amount, no capacity and no threshold.
- Funding is staged to gates the team defined, with a release rule per tranche and a named person who set it. A tranche is a plan line, never a release.
- The constraint inventory of lead-time items was entered by function owners; the values are theirs.
- The step list handed to the Navigator sequence check carries `{id, depends_on, capacity}` for every step, or the export is withheld.
- Both scripts exit 0, or every open item is listed as [GAP]. The finance owner and sponsor decide; the document says "prepared for decision" until they do.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Function heads state demand and capacity per step (task 01) | none | human only |
| 2 | Constraint inventory of lead-time items from function owners (task 02) | none | human only |
| 3 | Compare demand with capacity; list over-allocation (task 03) | scripts/capacity_plan.py; rank-by-consequence (orders the list by consequence labels the team wrote; assigns none) | script alone; human reviews |
| 4 | Stage funding against gates (task 04) | scripts/staged_funding.py | agent drafts; human reviews |
| 5 | Release rules and approvals (task 05) | none | human only |
| 6 | Export for the sequence check; assemble the plan (task 06) | Navigator sequence_check, delegation_place; compose-draft | agent alone; finance owner and sponsor decide |

## Rules specific to the method
- Fund in stages tied to milestones the team defines, so spend does not run far ahead of market readiness [VP-E-001].
- A cut made on outdated performance expectations can be fatal; set the release rules before the first soft read so a cut is a recorded decision, not a reflex [VP-E-002].
- Check that the roster includes people who have launched before; list the coverage as a fact the team entered [VP-E-004].
- Resourcing is a known weak spot: in one vendor survey only 13% rated launch team resourcing "Exceptional", sample size not stated [VP-E-003]. Never quote it as a benchmark.
- Shifting resources from in-line brands to fund the launch, resource benchmarks per function and a training figure per launch come from McKinsey papers that were not reached [CHECK].
- No verified source exists for AI-made budget allocation or capacity planning [CHECK]. The agent drafts and totals only; people decide every number.
- The LEX 60/30/10 capacity share by opportunity band is unsourced and not adopted [VP-L-001]. LEX lead-time items (specialty pharmacy contracts, MLR cycle) are examples of what to ask for, never values [VP-L-002] [VP-L-003]. The Resource Allocation Model LEX points to is not in the notes: [GAP] [VP-L-005].
- A budget-variance signal feeds Performance; the rule and threshold are the team's (LEX has an example, VP-L-004).
- Navigator `sequence_check` needs `{id, depends_on, capacity}` for every step and never ranks; with one missing capacity it stores nothing. `delegation_place` takes items with a choice of people_only, agent_with_review or agent, an oversight owner and a review point; regulated work needs an exception with a reason and a named person. People make each choice.
- Out of scope, refused in one line with a pointer to the commercial or medical function plugin (not installed today): field force sizing, territory design, MSL deployment.
- The scripts refuse to run without a named sponsor, a named finance owner, a unit or currency and the team's numbers. No default amount exists.
- No calendar entries, time limits or pressure wording are written by the skill.

## Method anchoring
Each judgment names a standard in references/method-standards.md (BC-1 to BC-10). No standard on file means [CHECK]. External passages are registered in references/verbatim-passages.json; McKinsey S1 and S2 were not reached, so their claims are [CHECK].

## Connectors
Navigator `sequence_check` for dependencies and capacity (never for ranking or approving spend) and `delegation_place` for people-only, agent-with-review or agent placement (people choose). Without them the scripts' export file is the hand-off. At build time the Navigator server returned HTTP 401, so no tool call has been tested; payload fit was read from the tool code.

## Quality bar
Both scripts exit 0 or every finding is a listed [GAP]; every funded step has named people; the export is complete or withheld; no number came from the skill; the finance owner and sponsor decisions are recorded by them.
