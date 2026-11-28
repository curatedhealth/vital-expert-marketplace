---
name: build-value-driver-tree
description: "Use when a launch team needs to decompose the value the launch has to create into drivers that people can measure and own: a tree from one value target through dimensions and levers to measurable leaves, each with an owner, baseline, target, unit impact, source and a team-set low and high. Produces a tree, a leaf table, a one-way swing ranking and a gap list. Not for sequencing markets (Portfolio mission), not for scoring or choosing priority (people do that), not a finance model."
metadata:
  level: CF04
  register_code: CF-04.01.09.1.4        # pending, no live row
  verb: build
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.1 Launch Strategy
  agent: launch-navigator-agent
  atoms: [rank-by-consequence, compare-against-criteria, compose-draft]
  requires: []
  feeds: [build-launch-scenarios, build-assumption-register, run-gate-review]
  tools: [scripts/vdt_rollup.py, Navigator bridge_for_driver (optional), Navigator methods_risk_tornado (optional), Verify (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; no expert review.
---

# Build the value driver tree

## What competent output looks like
- One value target at the top, then dimensions, levers and measurable leaves. Every leaf has a named owner, a baseline, a target, a unit impact (dollars per unit of improvement), a team-set low and high, a source and an evidence class.
- A leaf with no dollar impact shows `impact: [GAP]`. The skill never estimates it.
- The answer comes first: "N leaves quantified of M; largest swing: ...". The ranking is by swing in dollars, as arithmetic. People decide priority.
- Every downstream KPI traces to a named leaf; an orphan is listed.
- The named strategy lead validated the structure and the finance owner signed the dollar logic, both recorded by name, or the item is `[GAP]`.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Leadership names the value dimensions (task 01) | none | human only |
| 3 | Draft levers per dimension (task 02) | rank-by-consequence (candidates only; no order imposed) | agent drafts; human reviews |
| 4 | Metric sheet: owners supply baseline, target, unit impact, source, low and high (task 03) | none | human only |
| 5 | Roll-up and one-way swing (task 04) | scripts/vdt_rollup.py | agent alone |
| 6 | Strategy lead validates; finance owner signs the dollar logic (task 05) | compose-draft | human only |

## Rules specific to the method
- Numbers come from named owners. A missing number is `[GAP]`; the script refuses a tree with no team-set low and high, and refuses any priority or score field.
- A range is shown with every figure. A single number is never the tree's answer. [CHECK] (single-number warning traced only to a source not reachable in this run; see references/source-register.md S4).
- Priority is not scored here. The LEX note names a scoring scale (VPANES) that no page defines [GAP]; the team sets its own criteria if it scores at all.
- Evidence figures from the Ontology Curator are read through the Navigator and cited with record id, version and grade. An empty store means `[GAP]`.
- LEX numbers (6 dimensions, 25+ levers, dollar figures) are examples only.

## Method anchoring
Each judgment names a standard in references/method-standards.md (VT-1 to VT-7). Tree structure and leaf fields rest on the LEX note [VP-L-001] and are marked [CHECK] as method until an external source is registered. The outcome-driven framing of unmet need is read in [VP-E-001]. One-way sensitivity and tornado ranking: [CHECK]; the guideline paper was not reachable (references/source-register.md S3). Sign-off hard stop as written in LEX: [VP-L-003] (an example; the team sets its own).

## Connectors
Navigator `bridge_for_driver` for driver-to-outcome links, with the Curator citation `{record_id, version, grade}`; Navigator `methods_risk_tornado` to cross-check the script on the same numbers; Verify `check_claim` for each sourced figure. Never to fill an empty figure; never to name the top driver. Without connectors the script runs on the owners' numbers and unverified claims stay `[CHECK]`.

## Quality bar
Script exit 0, or every gap listed; two named signers recorded (strategy lead, finance owner) as "prepared, not signed"; no figure without an owner and a source; the file hands to build-launch-scenarios without edits.
