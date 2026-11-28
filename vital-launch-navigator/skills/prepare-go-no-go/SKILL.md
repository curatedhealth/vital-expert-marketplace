---
name: prepare-go-no-go
description: "Use before a launch go/no-go decision, and for any market-level hold, delay or withdraw decision, to put the team's hard stops with their current evidence, the options by market including hold and withdraw, the named Plan B, and pointers to the pre-mortem and red team into one memo for the named decider. Produces the memo and a gap list. Not for making the call (the decider does), not for running the gate session (use run-gate-review), and it never defines a hard stop, sets a threshold or recommends."
metadata:
  level: CF04
  register_code: CF-04.01.09.4.6        # code pending: row not yet in the capability register
  verb: prepare
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.4 Launch Readiness
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: [design-gate-framework, assess-launch-readiness]
  feeds: [run-gate-review, record-launch-decision]
  tools: [scripts/hardstop_table.py, Decision Companion tradeoff (optional), Decision Companion widen-options (optional), VITAL Verify check_claim (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional and unreviewed; no expert review.
---

# Prepare the go/no-go memo

## What competent output looks like
- The first line says how many hard stops the team defined, or "No hard stops defined" so the decider is told before anything else.
- Each hard stop was written by a named person before the evidence was read [VP-L-001]. Each carries the state a named person entered (triggered, clear, or not yet known) and the evidence behind that state. The skill enters no state itself.
- Options are listed per market and always include hold and withdraw next to go.
- A Plan B is named by the decider or the team, not by the skill [VP-L-002].
- The memo points to the pre-mortem output and the red-team summary, or shows `[GAP]` where the team did not run one.
- The decision slot is blank. The memo contains no verdict word and no recommendation.
- No number in the memo came from the skill. Every number has a named setter [VP-L-001].

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | The team defines its hard stops and names the setter of each (task 01) | none | human only |
| 3 | Check each hard stop against current evidence; a person enters the state (task 02) | compare-against-criteria (criteria = the hard stop as the team wrote it) | agent drafts; human enters the state |
| 4 | List options by market including hold and withdraw (task 03) | Companion widen-options (optional) | agent drafts; human reviews |
| 5 | Name Plan B (task 04) | Companion tradeoff (optional) | human only |
| 6 | Assemble the memo and run the table script (task 05) | compose-draft; scripts/hardstop_table.py | agent alone |
| 7 | Hand the memo to the decider; the decision goes to run-gate-review and record-launch-decision (task 06) | none | human only |

## Rules specific to the method
- A hard stop is a condition the team wrote down before the evidence arrived. The LEX specification says hard stops are "explicitly defined per engagement (no invented thresholds)" [VP-L-001]. The skill therefore supplies none.
- LEX hard-stop wording (regulatory approval, supply cover, compliance gates, value dossier approval, pre-mortem complete) appears only as prompts labeled "example" [VP-L-003][VP-L-004][VP-L-006]. The LEX pages disagree with each other on which stop belongs to which gate, so none is a default.
- A conditional outcome is a decider's choice recorded with a mitigation plan [VP-L-005]; the memo leaves it to the decider.
- Cutting investment on outdated performance expectations is flagged as a risk when it appears among the options [VP-E-001][VP-E-002].
- A numeric stop with no named setter is refused by the script (exit 2).
- Bias questions: sunk cost and the other items of a decision-bias checklist are put to the team as questions, and the checklist source is [CHECK] until the original is opened (S5 in references/source-register.md).
- Market-level hold and withdraw criteria have no published framework. The memo asks the team for its own and marks the criteria source `[GAP]`.

## Method anchoring
Each judgment names a standard in references/method-standards.md (GN-1 to GN-7). A rule with no registered passage is marked [CHECK]. Passages are in references/verbatim-passages.json.

## Connectors
Companion `tradeoff` and `widen-options` may help list options and name what is traded away; they never name a winner. VITAL Verify `check_claim` for factual state claims, if available; otherwise mark the claim `[CHECK]`. Without connectors the script renders the table from the team's file.

## Quality bar
Script exit 0, or every finding listed in the memo; every hard stop has a named setter; every entered state has evidence and a named checker; every market lists hold and withdraw; Plan B has a name; the decision slot is blank; no recommendation anywhere.
