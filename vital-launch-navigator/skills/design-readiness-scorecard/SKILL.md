---
name: design-readiness-scorecard
description: "Use when a launch team needs the readiness scorecard it will run through to its gates: the make-or-break dimensions, what ready looks like for each in outcome language, a maturity scale, an owner per dimension, and the weight and bar the team sets. Produces a scorecard definition and a lint report. Not for scoring (use assess-launch-readiness), not for a long checklist, not for a project plan, and it never supplies a weight, bar or scale level."
metadata:
  level: CF04
  register_code: CF-04.01.09.4.2        # live row (migration 20261108100000, Draft)
  verb: design
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.4 Launch Readiness
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [assess-launch-readiness, design-gate-framework]
  tools: [scripts/scorecard_lint.py, Navigator catalogue_search (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional and unreviewed; no expert review.
---

# Design the readiness scorecard

## What competent output looks like
- A short list of make-or-break dimensions the team chose from a menu. The skill does not fix the number; the team may add. The source says a launch should be exceptional at a handful of success factors rather than merely good at everything [VP-E-001]; applying that to scorecard length is [CHECK] (DS-1).
- Every dimension has a named owner who accepted ownership, an outcome statement ("what ready looks like") that names something observable, and an evidence list.
- The maturity scale has a label, a meaning and a named source for every level. A vendor scale is a menu, not a standard.
- Every weight and every bar was entered by a named person. The script exits 2 if there are none, and never supplies one.
- The scorecard is tied to the gate checkpoints the team set. It is not a 300-item equal-weight checklist [CHECK] (DS-1, FM-D1).
- The launch lead's acceptance is recorded, not assumed.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md); offer the dimension menu; the team picks (task 01) | none | agent drafts; human chooses |
| 2 | Define "what ready looks like" per dimension in outcome language (task 02) | compare-against-criteria (criteria = outcome-language rule, DS-2) | agent drafts; human reviews |
| 3 | Draft the maturity scale and what each level means, with a source per level (task 03) | compose-draft | agent drafts; human reviews |
| 4 | Owners accept; the team sets each weight and bar (task 04) | none | human only |
| 5 | Lint, lock and write to the record (task 05) | scripts/scorecard_lint.py; compose-draft | agent alone; launch lead accepts |

## Rules specific to the method
- A weight or bar is a number a named person set. If none is entered, the cell reads `[GAP]`. The script refuses to infer one.
- Outcome language, not activity language: "plan approved" is an activity; the statement names what is observably true [CHECK] (DS-2: the only support is a LEX note about P1 work products, VP-L-001, class V).
- A menu is a menu. Vendor dimension lists and maturity labels may be offered as prompts marked "example" (for example Lumanity's Behind, Building, Benchmark, Best-in-Class [VP-E-002]); none becomes the team's scale until a named person adopts it and the source is recorded (platform rule).
- A request to "score readiness" goes to assess-launch-readiness.
- No calendar entries, time limit or pressure wording is written. The cadence is the team's.

## Method anchoring
Each judgment names a standard in references/method-standards.md (DS-1 to DS-5) and a registered passage in references/verbatim-passages.json. No passage on file means [CHECK].

## Connectors
Navigator `catalogue_search` for pillar and PH03 context, read only. Never for scoring or for choosing dimensions, weights or bars. Without it, the dimension menu in templates/ is used as written.

## Quality bar
Script exit 0, or every finding listed as [GAP] in the document; every dimension has an accepted owner; every level has a named source; the launch lead's acceptance is recorded by the lead.
