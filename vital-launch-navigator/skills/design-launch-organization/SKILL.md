---
name: design-launch-organization
description: "Use to choose how a launch is led and staffed: the options for a launch lead, a core team and a global-local split, the team's own criteria, the sponsor's decision, and an operating-model charter with a named person per required function. Produces an organization charter and a charter lint report. Not for sizing a field force, designing territories or deploying medical science liaisons (refused, see Rules), not for scoring the options (people score), not for the decision-rights matrix itself (use set-decision-rights)."
metadata:
  level: CF04
  register_code: CF-04.01.09.1.2        # live row (existing CF04; migration 20261108100000 re-parents it under CF-04.01.09.5 and keeps the code, Draft)
  verb: design
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.5 Launch Operating Model & Resourcing
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [set-decision-rights, design-gate-framework, plan-governance-forums]
  tools: [scripts/charter_lint.py, Decision Companion daii (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; no known-answer expert review; first build wave (owner ruling Q-07).
---

# Design the launch organization

## What competent output looks like
- The options for leading and staffing the launch are laid out beside criteria the team set. Scores, if any, are entered by named people; the skill scores nothing.
- The sponsor decides, by name. The charter records who decided and on what criteria.
- The charter names the mandate and sponsor, the launch lead and reporting line, what the lead decides, recommends or does not touch across strategy, resourcing and staffing, the core team roster, the global-local split, and pointers to the decision-rights matrix and forum calendar.
- Every function the team listed as required has one named person, or the row is [GAP]. A group is not a name.
- Prior launch experience is recorded per person where known; unknown is [GAP]. No count is treated as enough or too little by the skill.
- Nothing in the charter covers field force sizing, territory design or MSL deployment.
- The script exits 0, or the open items are listed as [GAP].
- The sponsor has ratified the charter (recorded, not assumed).

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md); stop if no sponsor | none | agent asks; human supplies |
| 2 | List the organization options with what is known about each (task 01) | none | agent drafts; human reviews |
| 3 | Team sets criteria; people score the options (task 02) | compare-against-criteria (criteria = the team's own list; the agent lays out facts per option, the score cells stay blank) | agent drafts the side-by-side; human only scores |
| 4 | Draft the charter (task 03) | compose-draft | agent drafts; human reviews |
| 5 | Sponsor decides (task 04) | Companion daii (optional) | human only |
| 6 | Assemble the charter and lint it (task 05) | compose-draft; scripts/charter_lint.py | agent alone; sponsor ratifies |

## Rules specific to the method
- Excluded, in every step: field force sizing, territory design and MSL deployment. A request for any of these gets a one-line refusal and a pointer to the commercial or medical function plugin (not installed today). The script also refuses a charter that contains them (owner ruling 8e).
- No sponsor, no run. The first question is who sponsors the launch.
- Options are the team's to weigh. The skill lists a loosely coordinated cross-functional team, a dedicated launch team under a launch lead, and an outsourced or hybrid support model, and says what the cited sources report about each [VP-E-001, VP-E-013, VP-E-016]; it never recommends one. No source reports a measured effect, so no benefit is quoted (OG-1).
- Decision rights are stated per area (strategy, resourcing, staffing); the micro-battle source gives the launch lead decision rights or at least strong recommendation rights on all three [VP-E-003]. Whether the lead holds them over resourcing and staffing is a fact to record, with the team's reason when the lead does not (FM-OG-1).
- The required-function list is the team's. A source says the functions "must" at a minimum include a listed set [VP-E-005]; that list is an example prompt, never a default.
- LEX roles (head of launch excellence, launch operations lead), the three-cluster variant and LEX team sizes are shown as prompts labeled "example" [LEX: VP-L-002, VP-L-005, VP-L-006; not external method]. The Bain article gives 10 to 20 as the micro-battle team size [VP-E-002]; the team sets its own.
- The claim that a launch-lead model decides "2 to 3 times faster" than a matrix is not in the source read; never quote it (FM-OG-5).
- Role-level language (RL01 to RL05) is the platform seniority ladder, not launch titles.
- No calendar entries, no time limits, no pressure wording.

## Method anchoring
Each judgment names a standard in references/method-standards.md (OG-1 to OG-10) and the passages in references/verbatim-passages.json (external ids VP-E, LEX ids VP-L). No standard on file means [CHECK]. The question "are launch leaders comparable in status to regional heads" has no reachable source (OG-2) and is marked [CHECK].

## Connectors
Companion `daii` for the decision-rights part of the charter if available; otherwise the three-line decision-rights block in the template is filled by hand and `set-decision-rights` produces the full matrix. Navigator `catalogue_search` for ontology context only. Never to choose an option, name a lead or score.

## Quality bar
Script exit 0 or every finding listed as [GAP]; the sponsor named; the criteria show their setter; the decision shows its decider; every required function has a named person or [GAP]; no excluded topic in the charter; the sponsor's ratification recorded.
