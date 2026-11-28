---
name: design-gate-framework
description: "Use when a launch team needs the gate framework its gates will run on: the decision at each gate, exit criteria with a named owner and bar-setter, the decision authority and escalation path, and the gate calendar. Produces a gate framework document and a lint report. Not for running a gate session (use run-gate-review), not for scoring readiness (use assess-launch-readiness), not for setting the bars (the team does)."
metadata:
  level: CF04
  register_code: CF-04.01.09.4.8        # live row (migration 20261108100000, Draft)
  verb: design
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.4 Launch Readiness
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [run-gate-review, assess-launch-readiness]
  tools: [scripts/gate_framework_lint.py, Decision Companion daii (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set present; no expert review. Source quotes registered; method support is partial (see references).
---

# Design the gate framework

## What competent output looks like
- Every gate has a stated decision, a named decider, an escalation target and a place in the calendar the team set [VP-L-001, VP-L-003; stated-in-advance is [CHECK]].
- Every exit criterion is written as an observable outcome (not an activity) [VP-L-004, LEX text only; no external source, so [CHECK] for external support], has a named owner, an evidence list, and a bar that a named person set. The skill never supplies a bar (owner ruling Q-09).
- No criterion, bar or calendar entry comes from LEX example values; any such value appears only as a prompt marked "example".
- The lint script exits 0, or the open items are listed as [GAP].
- The sponsor has ratified the document (recorded, not assumed).

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | List the team's gates and the decision at each (task 01) | none | human only |
| 3 | Draft exit criteria in outcome language (task 02) | compare-against-criteria (criteria = the outcome-language rule in references/method-standards.md) | agent drafts; human reviews |
| 4 | Team sets each bar and owner (task 03) | none | human only |
| 5 | Decision authority and escalation (task 04) | Companion daii (optional) | agent drafts; human decides |
| 6 | Calendar against regulatory and commercial milestones (task 04) | none | human only |
| 7 | Assemble the document and lint (task 05) | compose-draft; scripts/gate_framework_lint.py | agent alone; sponsor ratifies |

## Rules specific to the method
- A bar is a number or a statement a named person set. If none is entered, the criterion is marked "bar: [GAP]". The script refuses to infer one.
- Outcome language, not activity language: "evidence plan approved" is an activity; the criterion names what is observably true (method standard GF-2; LEX text only [VP-L-004], external support [CHECK]).
- One decider per gate. A panel advises; a panel is not a decider (owner ruling Q-03; the general single-decider role is described in [VP-E-003]).
- LEX example gate sets (G1 to G5), hard stops and numbers are method detail only; show them as prompts labelled "example", never as defaults.

## Method anchoring
Each judgment names a standard in references/method-standards.md (GF-1 to GF-7). No standard on file means [CHECK]. Passages are in references/verbatim-passages.json. Support for GF-1 and GF-2 is LEX text and one abstract only (Cooper 2008); no full-text stage-gate source was reachable.

## Connectors
Companion `daii` for the decision-rights matrix if available; otherwise the matrix in templates/ is filled by hand. Navigator `catalogue_search` for PH03 context. Never to set a bar.

## Quality bar
Script exit 0; every [GAP] listed; the sponsor's ratification recorded in the document; the document hands to run-gate-review without edits.
