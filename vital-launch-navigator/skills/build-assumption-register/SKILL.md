---
name: build-assumption-register
description: "Use when a launch team needs to make its strategic bets explicit and attach a signpost, a trigger threshold and an owner to each, so the strategy can change on evidence. Produces a register table, a list of assumptions with no signpost, a count of triggers wired to a feed and rule, and a script check. Not a risk list without triggers, not an activity tracker, not a replacement for people deciding what to bet on."
metadata:
  level: CF04
  register_code: CF-04.01.09.1.5        # pending, no live row
  verb: build
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.1 Launch Strategy
  agent: launch-navigator-agent
  atoms: [classify-text-labels, compose-draft]
  requires: [build-value-driver-tree, build-launch-scenarios]
  feeds: [run-gate-review, define-signal-rules]
  tools: [scripts/register_check.py, Decision Companion gather-intelligence (optional), Decision Companion premortem (optional), Navigator chain_trace (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; no expert review.
---

# Build the assumption register

## What competent output looks like
- Each strategic bet is a statement with a named owner, the driver it sits on, an evidence class and an evidence basis, an importance flag and a vulnerability flag.
- Each assumption has at least one signpost, a trigger threshold that a named person set, and a feed and signal rule that can carry it. An assumption with no signpost is never marked monitored.
- For assumptions flagged both important and vulnerable, a shaping action and a hedging action are recorded or listed as `[GAP]`.
- The register count is compared to a minimum the team set. The skill supplies no minimum.
- The decider's acceptance at the gate is recorded by name, as "prepared, not signed".

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Elicit every implicit bet: clinical, commercial, competitive, regulatory (task 01) | Companion gather-intelligence (optional) | human only |
| 3 | Structure each bet and tag the evidence (task 02) | classify-text-labels | agent drafts; human reviews |
| 4 | Team sets signposts, thresholds, shaping and hedging actions, owners (task 03) | none | human only |
| 5 | Check completeness and wiring (task 04) | scripts/register_check.py | agent alone |
| 6 | Assemble, publish the gap list, hand to signal rules (task 05) | compose-draft | agent; owners and decider accept |

## Rules specific to the method
- Elicitation is human-led. The LEX note describes the register as collective sensemaking [VP-L-003]; that is a LEX rationale, so the rule is [CHECK] as a method statement.
- A signpost is an event or threshold that clearly indicates the changing vulnerability of an assumption [VP-E-001]. Signposts that are difficult to misrepresent are clearly preferable [VP-E-003].
- A given assumption is likely to need several signposts [VP-E-004]; one signpost can serve several assumptions, which the script reports as a note, not a defect.
- A threshold is a number or statement a named person set. If none is entered, the cell is `threshold: [GAP]`; the script refuses an unattributed threshold.
- The skill never writes an assumption, signpost or threshold. Thresholds seen in LEX tables are TYK2 illustrations and never defaults.
- The register is long enough when the team says so. The source gives no fixed number [VP-E-009]; the LEX engagement example is [VP-L-004], marked [CHECK].

## Method anchoring
Assumption, signpost, shaping and hedging actions follow the RAND assumption-based planning steps [VP-E-008], with the definitions at [VP-E-005] to [VP-E-007]. No published pharma use of the method was found in the research notes [GAP]. Register columns and revision condition follow the LEX notes [VP-L-001] [VP-L-002], marked [CHECK] as method. The pre-mortem feeding revision conditions is [CHECK]; the Harvard Business Review article was read in excerpt only (references/source-register.md S3).

## Connectors
Decision Companion `gather-intelligence` and `premortem` for the process steps; Navigator `chain_trace` for outcome links. Never to set a threshold or to decide which bets matter. Without them the intake.md question lists carry the same steps.

## Quality bar
Script exit 0, or every finding listed as `[GAP]`; every signpost carries a named threshold setter; triggers wired are counted; the decider is named; the file hands to define-signal-rules without edits.
