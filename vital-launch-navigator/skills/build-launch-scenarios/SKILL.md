---
name: build-launch-scenarios
description: "Use when a launch team needs low, base and high scenarios on the drivers that move value most, each with a trigger event and a pre-agreed move. Produces a scenario table, a tornado of driver swing, and a list of open items. Not a point forecast, not an NPV model owned by finance, not a choice of scenario (people choose), not a reference-class check (use anchor-forecast-to-reference-class)."
metadata:
  level: CF04
  register_code: CF-04.01.09.1.1        # existing CF04, Launch Strategy
  verb: build
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.1 Launch Strategy
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [anchor-forecast-to-reference-class, build-assumption-register, run-gate-review]
  tools: [scripts/scenario_bands.py, Navigator methods_scenario (optional), Navigator methods_risk_tornado (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional; no expert review.
---

# Build launch scenarios

## What competent output looks like
- The drivers in the scenarios are the ones the team named as most uncertain and highest in impact. Each has an owner, a team-set low, base and high, a named person who set the range, and a source or a stated [GAP].
- Every scenario names a trigger event and a move (proactive or reactive) with a named owner. A scenario with a trigger and no move, or a move and no trigger, is listed as open. LEX names scenarios disconnected from choices and thresholds as a failure [VP-L-001]; no external source is registered, so the rule is [CHECK] (SC-4).
- The tornado shows the swing of each driver on its own. The skill reports the ranking and states that people decide what it means.
- The output is a range with its position stated, never a single number. The reference-class position is shown beside it when anchor-forecast-to-reference-class has been run, or marked "not yet run".
- The decider has accepted the risk posture in the document, by name, or the line reads "prepared for acceptance".
- No range, formula or posture comes from the LEX or TYK2 examples.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Team names the most uncertain, highest-impact variables (task 01) | none | human only |
| 3 | Team enters the formula, ranges, owners and sources (task 02) | none | human only |
| 4 | Draft the scenario tree with triggers and moves (task 03) | compare-against-criteria (criteria = the trigger-and-move rule, SC-4 in references/method-standards.md) | agent drafts; human reviews |
| 5 | Run the bands and the tornado (task 04) | scripts/scenario_bands.py | agent alone |
| 6 | Assemble, show the reference-class position, the decider accepts the posture (task 05) | compose-draft | agent drafts; human decides |

## Rules specific to the method
- The script refuses to run (exit 2) without a team-set low, base and high for every driver, a named range-setter for each, and a formula the team wrote. It supplies no default range and assumes no distribution.
- The all-low, base and all-high bands are an envelope in which every driver is at its own low, base or high at the same time. They are not P10, P50 and P90 unless the team states that mapping and who set it (SC-2, [CHECK]: the mapping is the design package's inference; LEX calls P10/P50/P90 probabilistic scenarios [VP-L-002]). Whether "low" is the worse end depends on the formula; the skill does not say.
- A driver swing is a one-way sensitivity: one driver moves, the others stay at base. It ranks uncertainty; it does not rank priority. [CHECK] (SC-1: original not reachable)
- A request to name the scenario to plan on is a refusal. The skill shows the table and names the decider.
- Scenario names, probabilities and trigger levels from LEX examples appear only as prompts marked "example".

## Method anchoring
Each judgment names a standard in references/method-standards.md (SC-1 to SC-8). No standard on file means [CHECK]. The originals behind SC-1 and SC-3 could not be reached (UNVERIFIED), so the scenario-method rules in this skill rest on LEX and the team's own rulings and are marked [CHECK]. The only external passage registered supports a context statement, not a rule (a 47 percent "Foundational" self-rating of scenario planning in one vendor benchmark [VP-E-001]).

## Connectors
Navigator `methods_scenario` and `methods_risk_tornado` for the same arithmetic on numbers people entered, when the server is reachable; otherwise the bundled script does it. Never to choose a scenario or supply a range. Verify `check_claim` for any cited external figure. Offline fallback: the script and a markdown record.

## Quality bar
Script exit 0 or every finding listed as [GAP]; every scenario has a trigger and a move or is listed as open; the posture line says who accepted it or "prepared for acceptance"; the reference-class position is present or marked "not yet run".
