---
name: set-decision-rights
description: "Use when recurring launch decisions need one named decider and the roles around each: who decides, who advises, who is informed, who implements, who must agree and where a veto escalates. Produces a decision-rights matrix with an escalation path per decision and a check report, prepared for the sponsor to ratify. Not an org chart, not for designing the launch organization (use design-launch-organization), not for sizing a field force, territories or MSL deployment, not for choosing who decides (the team does)."
metadata:
  level: CF04
  register_code: CF-04.01.09.5.2       # live row (migration 20261108100000, Draft)
  verb: set
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.5 Launch Operating Model & Resourcing
  agent: launch-navigator-agent
  atoms: [classify-text-labels, compose-draft]
  requires: []
  feeds: [design-gate-framework, run-gate-review]
  tools: [scripts/rights_matrix_check.py, Decision Companion daii (optional), Decision Companion record-dissent (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer cases are fictional and mechanical; no expert review. Source quotes registered; method support is partial (see references).
---

# Set decision rights

## What competent output looks like
- The team wrote the list of recurring launch decisions. The skill added none.
- Every decision has exactly one named Decide, a person, never a committee (owner ruling Q-03; one decider in general decision roles: [VP-E-002, VP-E-011]). Advise, Inform and Implement are filled, with no blank Implement.
- Every Agree role (a veto) has an escalation target and brings an alternative or escalates [VP-E-003]. An Agree with no way forward is flagged.
- Every decision has an escalation path to a named role.
- Interfaces where decisions stall (global and local, center and business unit, function and function, inside and outside) [VP-E-005] were checked by the team and the findings are listed.
- The sponsor has ratified the matrix (recorded, not assumed). The document says "prepared for ratification" until a person ratifies.
- The script exits 0, or every finding is listed as [GAP].

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake; the team lists its recurring launch decisions (task 01) | classify-text-labels (optional, to group the team's own list) | human only |
| 2 | Draft the matrix with Decide, Advise, Inform, Implement (task 02) | compose-draft; Companion daii (optional) | agent drafts; human reviews |
| 3 | Assign names (task 03) | none | human only |
| 4 | Check interfaces where decisions stall (task 04) | none | agent drafts; human reviews |
| 5 | Resolve vetoes: an Agree brings an alternative or escalates (task 05) | none | human only |
| 6 | Run the matrix check and assemble the document for ratification (task 06) | scripts/rights_matrix_check.py; compose-draft | agent alone |

## Rules specific to the method
- One name in Decide. Two deciders or none is the first failure to look for.
- The skill names no one. People assign every role; the agent never proposes a decider.
- A veto without an alternative is not a decision right [VP-E-003]. An Agree carries an escalation target.
- Ratification is the sponsor's. The skill records "prepared for ratification" and never marks it ratified.
- Out of scope, refused in one line with a pointer to the commercial or medical function plugin (not installed today): field force sizing, territory design, MSL deployment.
- The LEX global-local starter matrix and any decision list from LEX appear as prompts labelled "example". They are never the team's list.
- "DAII" is the platform's own term for the four roles; the sources read (Bain RAPID [VP-E-001], Atlassian DACI [VP-E-010]) use other role names and do not use "DAII". RAPID and DACI are cited as lineage only.
- No calendar entries, time limits or pressure wording are written by the skill.

## Method anchoring
Each judgment names a standard in references/method-standards.md (DR-1 to DR-11). No standard on file means [CHECK]. Passages are in references/verbatim-passages.json. There is no verified numeric benchmark for decision cycle time or decision-rights clarity; do not quote one.

## Connectors
Companion `daii` for the four roles and `record-dissent` for a recorded objection, if available; otherwise templates/decision-rights-document.md is filled by hand. Never for naming a decider. At build time the Companion server returned HTTP 401, so no tool call has been tested.

## Quality bar
Script exit 0, or every finding listed as [GAP]; exactly one Decide per row; every Agree has an escalation target; the sponsor's ratification recorded in the document by the sponsor; no name was proposed by the agent.
