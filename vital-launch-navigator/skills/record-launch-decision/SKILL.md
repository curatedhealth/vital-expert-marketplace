---
name: record-launch-decision
description: "Use at the end of any launch decision (a gate decision, a strategy revision or a war room decision) to build the decision record defined in the shared record standard and prepare it for two named signers. Produces a built and verified draft record, a completeness check, a gaps list and a signature status of prepared for signature or blocked. Not for taking the decision, not for scoring, not for signing (people do), not for running the gate (use run-gate-review)."
metadata:
  level: CF04
  register_code: CF-04.01.09.4.7       # per design package 03 (C7); not in migration 20261108100000
  verb: record
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.4 Launch Readiness
  agent: launch-navigator-agent
  atoms: [compose-draft]
  requires: []
  feeds: []
  tools: [scripts/record_completeness.py, Navigator decide_build_record, Navigator decide_verify_record, Navigator decide_prepare_signoff, Decision Companion make-decision (optional), Decision Companion record-dissent (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer cases are fictional and mechanical; no expert review. Source quotes registered; method support is partial (see references).
---

# Record the launch decision

## What competent output looks like
- One record in the shape of the shared decision record standard (ten parts), built from what the upstream skills and the people produced; nothing invented to fill a part.
- Every missing part is listed as [GAP] and the signature status is "blocked". A complete record reads "prepared for signature". It never reads "signed".
- The choice and the verdict are in a named person's name. Gate verdicts use Pass, Conditional, Hold or Escalate; other decisions use Proceed, Investigate first or Handle it internally.
- The predicted outcome is a range (low, mid, high) with a metric and a date the team entered; confidence is a percent that the range holds (owner ruling Q-02; calibration lineage in [VP-E-007], abstract only).
- Every assumption carries a signal, a threshold that reopens the decision, and an owner [CHECK: the signpost source, RAND assumption-based planning, was not readable].
- Dissent is a name with a text, or a named "none" (owner ruling Q-13; dissent capture is a LEX non-negotiable, [VP-L-001]). The journal has its four answers, written by a person [VP-L-002].
- Two distinct named signers, one of them the decider (owner ruling Q-03; general single-decider roles in [VP-E-002, VP-E-004]). A committee is recorded under Advise.
- The completeness script exits 0, or every finding is listed as [GAP] in the record.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake; assemble the record from Companion and Navigator state and the upstream skills (task 01) | compose-draft | agent alone |
| 2 | Journal answers and confidence percent (task 02) | none | human only |
| 3 | Assumptions with signals; the launch_gate block (task 03) | compose-draft | agent drafts; human reviews |
| 4 | Completeness check, then build and verify the draft record (task 04) | scripts/record_completeness.py; Navigator decide_build_record, decide_verify_record | agent alone |
| 5 | Name two signers, one the decider (task 05) | none | human only |
| 6 | Prepare sign-off (task 06) | Navigator decide_prepare_signoff | agent alone |

## Rules specific to the method
- Prepared, never signed. The skill does not set a signed status and the script refuses a record that claims one.
- The skill does not take the decision, score, pick an option, set a weight or write a confidence. People enter them.
- Weights belong to the team. A weight without a named setter makes the script refuse.
- The premortem and red-team requirement per gate comes from the team's settings; the script reads them and refuses to run without them. LEX examples (red team before every gate G1 to G5, pre-mortem at G3 and G4) appear only as prompts labelled "example".
- The window for filing the record is the team's. The skill writes no window and no time limit.
- A revision is a new linked version (`<decision ID>.<n>`); the earlier record is never overwritten.
- A safety signal reopens nothing in this record. It goes to pharmacovigilance, where signal management is its own system [VP-E-008, VP-E-009].
- The prediction and the journal are written before the outcome is known [VP-L-002: the outcome and lessons are separate fields "filled later"]. Part 10 (actual outcome, prediction error, lessons) is filled at or after the next gate, by people.

## Method anchoring
Each judgment names a standard in references/method-standards.md (RD-1 to RD-9). No standard on file means [CHECK]. The record shape is the project's shared decision record standard (a draft design for owner review). Passages are registered in references/verbatim-passages.json. Support is partial: RAPID and DACI lineage is verified in the original pages; the Mediating Assessments Protocol, calibration, bias checklist and red-team sources were abstract-only, preview-only or unreachable, so independent scoring before discussion and the signpost rule stay [CHECK].

## Connectors
Navigator `decide_build_record`, `decide_verify_record` and `decide_prepare_signoff` for the draft record and the two-signer preparation; Companion `make-decision` and `record-dissent` for the process steps. Never for choosing, scoring or signing. Without them: fill templates/decision-record.md by hand and run the script on templates/record-input.json. At build time both servers returned HTTP 401, so no tool call has been tested.

## Quality bar
Script exit 0, or every finding listed as [GAP] in the record; two distinct named signers with the decider among them; the signature status reads "prepared for signature" or "blocked"; no value in the record came from the agent.
