---
name: classify-launch-archetype
description: "Use when a launch team needs to place the launch in an archetype on two axes (clinical differentiation and how established the disease or market is) and to state a trajectory hypothesis with the early signals that would tell the classes apart, so resourcing and monitoring match what the team believes. Produces a classification card with evidence per axis, resourcing implication as a question for the strategy lead, trajectory hypothesis and what would change the classification. Not a forecast, not a label to defend, not a resourcing decision."
metadata:
  level: CF04
  register_code: CF-04.01.09.1.6        # pending, no live row
  verb: classify
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.1 Launch Strategy
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [build-value-driver-tree, build-launch-scenarios, anchor-forecast-to-reference-class, classify-launch-trajectory]
  tools: [none, Verify (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete (Light tier, no script); no expert review.
---

# Classify the launch archetype

## What competent output looks like
- Facts on both axes are gathered with their sources; the team judges each axis; the card records who judged and on what evidence.
- The archetype follows from the team's two judgments. The skill does not choose it.
- The card states a trajectory hypothesis as classes and signals that would distinguish them. A probability appears only with the analog data it came from; otherwise the cell says `probability: [GAP]`.
- Missing evidence on an axis marks the card "low confidence" and lists what would change it.
- The card lists the signals that would change the classification.
- The resourcing implication is written as a question for the strategy lead. The skill sets no resourcing level.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Gather facts on both axes (task 01) | none | agent with review |
| 3 | Team judges each axis (task 02) | none | human only |
| 4 | Map to an archetype and its implications (task 03) | compare-against-criteria (criteria = the team's axis judgments) | agent alone |
| 5 | State the trajectory hypothesis (task 04) | none | human only |
| 6 | Write the card (task 05) | compose-draft | agent with review; strategy lead confirms |

## Rules specific to the method
- Archetype schemes differ by source: one scheme crosses unmet need with product differentiation [VP-E-001]; the LEX notes list eight therapeutic archetypes and seven competitive positions [VP-L-001] [VP-L-002]. The card names which scheme the team uses. Mixing schemes in one card is flagged. Which scheme to prefer is [CHECK].
- The two-axis scheme of clinical differentiation and disease or market establishment, drawn from 60 late-stage launches, was not reachable in this run (references/source-register.md S1), so any rule built on it is [CHECK].
- Early trajectory evidence is read within the first months. One source reports that the first six months determine long-term success for more than 80% of its launches [VP-E-003]; its definition of success is its own [VP-E-002] and is not pooled with other sources.
- Probabilities for trajectory classes need analog data the team supplies (see anchor-forecast-to-reference-class). LEX class percentages are unsourced and are never used.
- A scheme that names four trajectory types (Rocket, Shooting Star, Slow Burner, Minnow) is quoted in the LEX notes only [VP-L-003]; its source article was not read [GAP].

## Method anchoring
Each judgment names a standard in references/method-standards.md (CA-1 to CA-8). A rule with no registered passage is [CHECK]. The IQVIA text was read in edition IX; the research notes cite edition VIII, which was not reachable.

## Connectors
None live. Verify `check_claim` can test a cited figure against its passage. Never to choose the archetype. Without it the facts carry their sources and unverified statements are `[CHECK]`.

## Quality bar
Evidence listed per axis with a named judge; no probability without an analog source; missing evidence stated; strategy lead named as confirming, "prepared, not signed"; no dates or pressure wording wording. Tier note: Light, so no script ships; the plugin lint reports this as a known conflict.
