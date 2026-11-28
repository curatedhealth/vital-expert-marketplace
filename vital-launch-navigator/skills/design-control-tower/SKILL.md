---
name: design-control-tower
description: "Use to decide what the launch team watches, who owns each watch, how often each feed refreshes, and which rule and response each watched row is tied to. Produces a watch list, row design, owners, cadence and linked rules, plus a lint report. Not a dashboard build, not a data integration project, not the signal rules themselves (use define-signal-rules), and never a place to handle safety signals."
metadata:
  level: CF04
  register_code: CF-04.01.09.2.4        # code pending: row to be created from wave2_cf04_rows/design-control-tower.json
  verb: design
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.2 Launch Performance
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: [build-assumption-register]
  feeds: [define-signal-rules, track-launch-performance]
  tools: [scripts/watchlist_lint.py, Navigator chain_trace (optional)]
  tier: Light
  version: 0.2.0
  release_state: Draft. Structure complete; no known-answer set run, no expert review.
---

# Design the control tower

## What competent output looks like
- Every watched row has a named feed owner, a source, a refresh cadence the owner can support, and a linked rule and response (or is marked [GAP]).
- The watch list size is a number the launch decider accepted; the skill never proposes one.
- Safety metrics appear only as read-only pointer rows routed to pharmacovigilance, with no commercial severity or response.
- The tower is described as staffed by named people who use it to decide, not as a dashboard [VP-L-001] [VP-L-002] [VP-L-003].
- The lint script exits 0, or each open item is listed as [GAP].

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | List candidate rows from the feed menu and the register signposts (task 01) | compare-against-criteria | agent drafts; human reviews |
| 3 | Feed owners confirm source, owner and latency (task 02) | none | human only |
| 4 | Choose a cadence per row against volatility (task 03) | none | agent drafts; human decides |
| 5 | Link every row to a rule and response; route safety rows to pv (task 04) | none | agent drafts; human decides |
| 6 | Decider accepts the watch list size; assemble and lint (task 05) | compose-draft; scripts/watchlist_lint.py | agent alone; decider accepts |

## Rules specific to the method
- Tie each row to a rule and a named response; a row with neither is a [GAP] [CHECK].
- Match cadence to how fast the feed moves, not to a calendar habit [VP-E-004] [VP-E-005]. Both sources are vendor material; state that.
- Feeds are produced and owned by functions; this skill designs the view and never builds an integration [VP-E-003].
- Safety metrics are handled by the pharmacovigilance process; the tower keeps one read-only pointer row [VP-E-008].
- The feed menu in templates/ is a starting point (LEX example, class V) [VP-L-005]; the team chooses its own rows.
- Arc 2 triggers are owned and instrumented before the tower is described as monitoring [VP-L-007].
- A team may run a control tower with a short daily huddle and a weekly leadership briefing; this is one unnamed company's practice, not a standard [VP-E-001] [VP-E-002].

## Method anchoring
Each judgment names a standard in references/method-standards.md (CT-1 to CT-12). No standard on file means [CHECK]. Passage ids point to references/verbatim-passages.json.

## Connectors
Function-owned feeds only (the owner hands over data). Navigator `chain_trace` for outcome links if available. A PV system is read-only and function-owned. Never used to set a cadence, limit or severity.

## Quality bar
Script exit 0; every [GAP] listed; no row without a rule or a pv route; the decider's acceptance of the list size recorded; handed to define-signal-rules without edits.
