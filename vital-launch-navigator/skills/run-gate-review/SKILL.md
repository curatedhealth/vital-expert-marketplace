---
name: run-gate-review
description: "Use to prepare, run and close a gate review at any gate the team defined: the pre-read pack, independent scoring before discussion, the panel session, the decider's verdict (Pass, Conditional, Hold or Escalate), the conditions list and the hand-off to the decision record. Produces a gate pack, a pack check, a session agenda with a blank verdict slot and a conditions register. Not for building the content of the gate, not for the decision record alone (use record-launch-decision), not for giving a verdict. The session itself is human only."
metadata:
  level: CF04
  register_code: CF-04.01.09.4.4       # per design package 03 (C4); not in migration 20261108100000
  verb: run
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.4 Launch Readiness
  agent: launch-navigator-agent
  atoms: [compose-draft]
  requires: [design-gate-framework]
  feeds: [record-launch-decision]
  tools: [scripts/gate_pack_check.py, Decision Companion premortem (optional), Decision Companion bias (optional), Decision Companion daii (optional), Navigator decide_* (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer cases are fictional and mechanical; no expert review. Source quotes registered; method support is partial (see references).
---

# Run the gate review

## What competent output looks like
- A decision is on the table and one named decider owns it [VP-E-001, VP-L-002]. A gate that is a status meeting is stopped (FM-GR-1) [VP-L-001].
- The pack holds every item the team listed, each with a pointer to where it lives. The script checks presence; it does not judge content.
- Independent scores were locked before discussion, entered by named people [CHECK: the independent-scoring source was not readable]. The skill scores nothing (platform rule: people score, AI never scores).
- Pre-mortem and red team are present at the gates the team lists, from the team's settings, not from a LEX default.
- The verdict is Pass, Conditional, Hold or Escalate, given by the decider. The skill leaves the verdict slot blank.
- Dissent is captured by name, or as a named "none" [VP-L-003; owner ruling Q-13].
- A Conditional verdict has a remediation register: action, owner and the time limit text the team set [VP-L-004, VP-L-005]; how closure is evidenced is a design addition [CHECK].
- The record is handed to record-launch-decision. Nothing is marked signed or ratified.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake; pre-gate assessment pack: re-score request, register review, signal summary (task 01) | compose-draft | agent drafts; human reviews |
| 2 | Pack check, then distribute the pre-read (task 02) | scripts/gate_pack_check.py | agent alone |
| 3 | Independent scoring before discussion (task 03) | none | human only |
| 4 | Pre-mortem at the gates the team lists (task 04) | Companion premortem | human only |
| 5 | Red team at the gates the team lists (task 04) | none (run-red-team-review when built) | human only |
| 6 | Panel session: evidence, challenge, dissent, estimate-talk-estimate (task 05) | none | human only |
| 7 | Verdict by the decider (task 05) | none | human only |
| 8 | Record via record-launch-decision (task 06) | compose-draft | agent drafts; human reviews |
| 9 | Post-gate actions: conditions assigned, next-gate criteria confirmed, triggers reviewed (task 06) | compose-draft | agent drafts; human reviews |

## Rules specific to the method
- The session is human only. The agent prepares the pack, checks it and records afterward; it does not chair, score, challenge or give a verdict.
- The gate framework from design-gate-framework is required. Without it (the gate's decision, decider and team-set exit criteria), stop and route to design-gate-framework. LEX example gates and criteria appear only as prompts labelled "example".
- Blocking rule: no gate panel without a readiness scorecard prepared in advance [VP-L-006; LEX text only, no external source].
- One decider. The panel advises. A panel is not a decider (owner ruling Q-03; [VP-E-001] names clearly defined gatekeepers as a remedy).
- Scores are locked before the panel talks. Estimate, talk, estimate again; people enter each estimate [CHECK: no readable primary source].
- Conditional means proceed with a mitigation plan [VP-L-005]. The time limit in the remediation register is text the team enters; the skill writes none.
- No calendar entries, time limits or pressure wording are written by the skill. The window for filing the record is the team's.

## Method anchoring
Each judgment names a standard in references/method-standards.md (GR-1 to GR-13). No standard on file means [CHECK]. Passages are in references/verbatim-passages.json. The evidence that any gate design improves launch outcomes is general decision-process research, not launch-specific (McKinsey Quarterly 2010 reports manager-reported outcomes, [VP-E-004, VP-E-005]); say so when asked.

## Connectors
Companion `premortem`, `bias` and `daii` for process steps; Navigator `decide_*` for the draft record; Verify `check_claim` on factual state claims in the pack. Never for a verdict. Without them: use the question lists in tasks 04 and 05 and the template. At build time both servers returned HTTP 401, so no tool call has been tested.

## Quality bar
Pack check exit 0, or every finding listed as [GAP] in the pack; scores locked before discussion; the verdict given by the named decider and recorded as theirs; conditions have owners; the record handed to record-launch-decision.
