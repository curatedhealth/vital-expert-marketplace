---
name: build-wave-plan
description: "Use when the indication order and the country order are already chosen and a team must combine them into launch waves with a resource overlay, dependencies and a lag check per market. Produces a wave table with team-set boundaries, owners and stated resources, the dependency list, what each wave unlocks, and a decision slot for the portfolio lead. Not a project plan, not a way to choose the orders (use sequence-indications and sequence-launch-countries), and not a source of schedules or resources (the team and the Operating Model owners set them). No external method was found for building waves."
metadata:
  level: CF04
  register_code: CF-04.01.09.3.5        # pending: no live row yet
  verb: build
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.3 Portfolio Optimization
  agent: launch-navigator-agent
  atoms: [compose-draft]
  requires: [sequence-indications, sequence-launch-countries]
  feeds: [run-gate-review, record-launch-decision, plan-launch-budget-and-capacity]
  tools: [Decision Companion sequence_check (optional)]
  tier: Light
  version: 0.2.0
  release_state: Draft. Light tier; no script by design. No external method found for building waves; anchored on the team's own inputs. No known-answer script, no expert review.
---

# Build the wave plan

## No external method found
No published method for building launch waves was found. The only LEX wave wording is a gate exit statement and a phrase about demand by wave [VP-L-001] [VP-L-002], and no study comparing wave strategies on realized revenue was found. This skill is therefore a structured way to combine two orders the team already chose, with a resource overlay and checks that the team can see. It teaches no wave doctrine. Any statement of how waves should be built is [CHECK] until a source is registered. This is the Light tier by owner ruling until an anchor is found.

## What competent output looks like
- The indication order and the country order are the team's, taken from the outputs of sequence-indications and sequence-launch-countries. If either is missing, the plan shows the waves without the missing dimension and lists it as [GAP].
- Each wave boundary was set by a named person. The skill proposes none.
- Each wave has an owner, and its people and budget as stated by the owners of the Operating Model work. If not stated, the resource column reads [GAP]; the skill estimates none.
- Lag is visible per market: the plan shows, for each market, the gap between the first wave and the market's wave, against a tolerance the team entered. Without a tolerance the cell reads [GAP].
- Dependencies are listed with what each wave unlocks.
- The portfolio lead has decided, or the line reads "prepared for decision".
- No wave count, boundary, tolerance, resource or schedule comes from LEX or TYK2 examples.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Merge the two chosen orders into a draft wave table (task 01) | compose-draft | agent drafts; human reviews |
| 3 | Team sets wave boundaries (task 02) | none | human only |
| 4 | Resource overlay as stated by the owners (task 03) | none | human only |
| 5 | Dependencies, what each wave unlocks, lag per market (task 04) | Decision Companion sequence_check (optional) | agent drafts; human reviews |
| 6 | Read the table against the check rules (task 05) | none | agent alone |
| 7 | Decide, then panel gate before the plan is committed (run-gate-review, portfolio profile) | none | human only |

## Rules specific to the method
- The team's earlier choices are inputs, not outputs: the skill does not reorder indications or markets.
- A wave boundary is a number or statement a named person set. If none is entered the boundary reads [GAP].
- The skill proposes no schedule and states no dates. Timing entries are the team's.
- Resource figures are the Operating Model owners'. The skill transcribes them with their stater and sums nothing the owners did not state.
- The statement that traditional practice starts in free-pricing countries is a prompt from a ten-year model abstract [VP-E-001]; it is not a wave rule. The effect of the EU joint clinical assessment on intra-EU waves is anticipated, not measured [VP-E-002]. A partial ex-U.S. launch is called a losing strategy in many cases by one vendor [VP-E-003]. All three are prompts for the team's conversation, not method; a rule from them is [CHECK].
- The gate wording "Wave 1 vs Wave 2 launch plan locked" is a LEX example gate statement [VP-L-001], an example only.

## Method anchoring
No external method is on file. Standards in references/method-standards.md (WP-1 to WP-5) are owner rulings or [CHECK]. No standard on file means [CHECK].

## Connectors
Decision Companion `sequence_check` tests dependencies if each step has `{id, depends_on, capacity}` supplied by the team; it never ranks. Verify `check_claim` for any source statement. Never to propose a wave boundary, a resource or a schedule. Offline fallback: the markdown template.

## Quality bar
Every wave has an owner or [GAP]; every boundary has a setter or [GAP]; lag visible per market or [GAP]; no resource or date invented; no wave count recommended; the decision line says who decided or "prepared for decision".
