---
name: run-red-team-review
description: "Use when a launch decider wants an independent counter-case on a strategy or readiness view before ruling: prepare the brief packet for a red team that is not on the launch team, log its findings against the assumptions, record the decider's named response to each finding, and hand the result to the decision record. Advisory only. Not a sign-off, not a second gate panel, not a pre-mortem (use the Companion premortem), and it never judges a finding, sets a severity or decides."
metadata:
  level: CF04
  register_code: CF-04.01.09.4.5        # code pending: row not yet in the capability register
  verb: run
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.4 Launch Readiness
  agent: launch-navigator-agent
  atoms: [compose-draft]
  requires: [design-gate-framework]
  feeds: [run-gate-review, record-launch-decision]
  tools: [Decision Companion bias (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; Light tier, no script; known-answer cases are fictional and unreviewed; no expert review.
---

# Run a red-team review

## What competent output looks like
- The red team is named and independent: no member reports to, or sits on, the launch team. If independence is missing or unknown, the output says "not independent" in its first line and does not call the result a red-team result [VP-E-002][VP-L-001].
- The question the red team attacks is written down by the decider before the red team starts, and the material under review is listed.
- The red team writes its findings alone, before the gate panel meets [VP-L-003].
- Every finding names the assumption or claim it attacks, the red-team member who raised it, and the severity that member assigned. The skill assigns no severity.
- The decider (one named person) answers every finding by name: addressed, accepted as a risk, or rejected with a reason. A finding with no answer is shown as open [VP-L-005]. The third answer, "rejected with a reason", goes beyond the quoted rule [CHECK].
- The output is advisory. It contains no verdict word and no recommendation to proceed or stop [VP-L-004].
- The result is handed to record-launch-decision as an attached list of findings and responses.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md); write the brief packet (task 01) | compose-draft | agent drafts; decider reviews |
| 2 | The red team writes findings alone (task 02) | none | human only |
| 3 | Log findings and map each to an assumption or claim (task 03) | none | agent alone |
| 4 | The decider responds to each finding by name (task 04) | none | human only |
| 5 | List residual risks and hand to the decision record (task 05) | compose-draft | agent drafts; decider confirms |

## Rules specific to the method
- Independence is checked, not assumed. A member who reports to the launch lead, or works on the launch team, fails the check [VP-E-002]. A rotation from non-launch functions plus an external advisor is a LEX example of how a team may achieve independence [VP-L-001][VP-L-002]; the group size and rotation are the team's choice.
- Advisory: decision authority stays with the named decider [VP-L-004]. A red-team member is never a signer.
- Findings arrive before the panel [VP-L-003]. Findings that arrive after the panel are logged as "late" and are not counted as having been considered.
- Two groups arguing opposite sides of the question is a design option the team may choose; the method claim is [CHECK] until the original is opened (source S2 in references/source-register.md).
- The skill does not judge whether a finding is right, rank findings by importance, or merge findings. If the team asks for an order by consequence, the skill offers a draft order from the severities the red team assigned and labels it a draft.

## Method anchoring
Each judgment names a standard in references/method-standards.md (RT-1 to RT-6). A rule with no registered passage is marked [CHECK]. Passages are in references/verbatim-passages.json.

## Connectors
Companion `bias` for a bias question list on the material under review, if available; otherwise use the list in templates/. No connector scores, ranks or decides. Without connectors the packet and the findings register are markdown files.

## Quality bar
Independence line present and honest; every finding has an assumption link, a raiser and a severity set by the raiser; every finding has a response from the named decider or is shown open; no verdict wording; the hand-off to record-launch-decision lists open findings.
