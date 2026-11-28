---
name: plan-war-room
description: "Use before launch to define when a war room opens, who is in it, who decides, what it watches and when it closes, so the trigger and the rules exist before they are needed. Produces a war room charter, a decision-record template and a rehearsal log, prepared for the sponsor to approve. Not the signal rules (use define-signal-rules), not a status report, not for choosing the people (the team does), not for field force sizing, territory design or MSL deployment."
metadata:
  level: CF04
  register_code: CF-04.01.09.5.4       # live row (migration 20261108100000, Draft), Launch War Room Planning
  verb: plan
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.5 Launch Operating Model & Resourcing
  agent: launch-navigator-agent
  atoms: [compose-draft]
  requires: [set-decision-rights]
  feeds: [define-signal-rules]
  tools: [Decision Companion premortem (optional)]
  tier: Light
  version: 0.2.0
  release_state: Draft. Structure complete; no external method source reached; no expert review.
---

# Plan the war room

## What competent output looks like
- Activation criteria name the signal rule or evidence that opens the war room. A war room is never opened on a feeling. The team wrote the criteria; the skill supplied none.
- One named person decides. Members are named by function and person, or marked [GAP].
- The KPIs watched and their refresh rhythm are the team's, with a named owner of each feed.
- Exit criteria say what is observably true when the war room closes, and who closes it.
- The charter carries a decision-record template, a resolution confirmation and a status pack outline.
- A rehearsal was run on one scenario the team chose, and the log is attached.
- The document says "prepared for sponsor approval" until the sponsor approves it by name.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Activation criteria tied to the team's signal rules (task 01) | none | human only |
| 2 | Members and the decider (task 02) | none | human only |
| 3 | KPIs watched and refresh rhythm (task 03) | none | human only |
| 4 | Exit criteria (task 04) | none | human only |
| 5 | Draft the charter and record templates (task 05) | compose-draft | agent alone; sponsor approves |
| 6 | Rehearse on a scenario the team picks (task 06) | Companion premortem (optional) | human only |

## Rules specific to the method
- A war room has activation criteria before it exists. Convening without evidence at the top severity tier is a false alarm, a named failure [VP-L-003]. The method claim itself has no external source on file [CHECK].
- The named decider convenes the war room and the response runs through a decision record and a resolution confirmation [VP-L-001] [VP-L-002]. These are LEX statements (class V), shown as examples; the period for convening is the team's.
- The war room closes. A charter without exit criteria is incomplete [CHECK].
- The status pack has four parts: status aggregation, dependency conflict detection, risk register update, executive summary [VP-L-005] (LEX example).
- Pharma evidence for war rooms is thin; the only case in the research notes is an anonymized medtech one that was not reached [CHECK]. Say so in the charter.
- Out of scope, refused in one line with a pointer to the commercial or medical function plugin (not installed today): field force sizing, territory design, MSL deployment.
- Every number, period and tier name is the team's. LEX values (the convening period, the severity names) appear only as prompts labelled "example".
- The skill writes no dates, time limits or pressure wording.

## Method anchoring
Each judgment names a standard in references/method-standards.md (WR-1 to WR-9). No standard on file means [CHECK]. No external passage is registered for this skill: the L.E.K. war room case page returned 404 and the McKinsey compendium was not reached. LEX passages are class V and are never presented as external method.

## Connectors
Companion `premortem` for the rehearsal scenario, if available; otherwise templates/war-room-charter.md carries the same question list. Navigator `catalogue_search` for PH03 context only. Never to decide that a war room opens. At build time the Companion server returned HTTP 401, so no tool call has been tested.

## Quality bar
Every activation criterion points at a team rule; one named decider; exit criteria present; decision-record template, resolution confirmation and status pack outline present; rehearsal logged; every missing fact listed as [GAP]; sponsor approval recorded by the sponsor, not by the skill.
