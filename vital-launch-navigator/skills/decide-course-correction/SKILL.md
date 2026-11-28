---
name: decide-course-correction
description: "Use when a performance signal has been confirmed or a register trigger has fired, to decide whether the response is tactical, strategic or none, and to record it: validate the signal, set out root-cause options with their evidence class, apply the tactical-or-strategic question list, include do nothing among the options, require a success measure named before acting, and write the memo for the record. Not an automatic response, not for safety signals (they go to the pharmacovigilance process), and it never decides, picks an option or signs."
metadata:
  level: CF04
  register_code: CF-04.01.09.2.6        # code pending: row not yet in the capability register
  verb: decide
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.2 Launch Performance
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: [track-launch-performance]
  feeds: [record-launch-decision]
  tools: [Decision Companion widen-options, Decision Companion tradeoff, Decision Companion bias, Decision Companion daii, Decision Companion make-decision, VITAL Verify check_claim (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; no script by the spec (the heuristic is a question list); known-answer cases are fictional and unreviewed; no expert review.
---

# Decide a course correction

## What competent output looks like
- The signal is validated first: the memo says whether the data behind it is a real movement or an artifact, who checked, and on what evidence. A signal that fails validation stops the skill there.
- A signal that is a safety signal is routed to the pharmacovigilance process and the skill stops. Signal management for safety is a pharmacovigilance activity, not a commercial one [VP-E-010].
- Root-cause options are listed with the evidence class of each (measured, asserted by a document, owner statement, design hypothesis).
- The level, tactical or strategic, comes from the question list in templates/level-questions.md and is shown as a hypothesis for a named person to confirm [CHECK]. The skill does not pick the level.
- The options include do nothing. Each option states expected effect, reversibility and the review trigger.
- A success measure and how it will be read are named before anyone acts. If none is named the memo shows `[GAP]` and the decision is not marked ready.
- A strategic revision is linked to a register trigger or converging signals, and to a decision record version; otherwise the memo flags "no register link" [VP-L-001][VP-L-002].
- Safety, level, option and signer fields are filled by people. The memo is prepared, not signed.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md); validate the signal (task 01) | compare-against-criteria (criteria = the validation questions) | agent drafts; data owner confirms |
| 2 | Root-cause options with evidence class (task 02) | none | human only |
| 3 | Level: tactical or strategic, using the question list (task 03) | compare-against-criteria | agent drafts the reading; human decides |
| 4 | Options including do nothing (task 04) | Companion widen-options, tradeoff, bias | agent drafts; human reviews |
| 5 | Decide, and name the success measure before acting (task 05) | Companion daii, make-decision | human only |
| 6 | Memo and record (task 06) | compose-draft; hand to record-launch-decision | agent alone drafts; human confirms |
| 7 | If strategic: new linked decision version and a re-opened Strategy mission (task 07) | none | human only |

## Rules specific to the method
- Decide with the information the team has once it is enough for a confident decision; waiting for near-complete information can miss the opportunity [VP-E-001][VP-E-002]. How much is enough is the decider's judgment, not a threshold set here.
- Waiting for an issue before deciding how to handle it is a recognized error [VP-E-003]; the register's triggers are agreed ahead for that reason [CHECK].
- Review forums that can change a decision need decision makers with the authority to adapt any element of the strategy [VP-E-004][VP-E-005]. The memo names the forum and its decider.
- Do not cut investment on outdated performance expectations without a recorded decision; the memo asks what expectation the cut rests on [VP-E-008].
- Level examples. Executional: targeting and call plan, content, channel mix, partner compliance; one case shows share lower where call-plan targets were missed [VP-E-006][VP-E-007]. Strategic: positioning, target population, care pathway, formulation, sequencing, partnership model; one case reports a formulation change aimed at the infusion-capacity pathway [VP-E-009]. The tactical-or-strategic heuristic is a design hypothesis [CHECK].
- A strategic revision needs an Assumption Register trigger or converging signals, and a linked decision record [VP-L-001][VP-L-002]. The count of converging signals is the team's; the LEX count is an example. A strategic revision carries sign-off by senior leadership as the team defines [VP-L-003].
- Pre-authorised responses: a competitive response playbook can list, per threat, an owner, a trigger signal and response steps [VP-L-004][VP-L-005]. This design allows the named decider to pre-authorise tactical moves in the playbook and never a strategic revision; that boundary is a design proposal [CHECK].
- Mid-launch strategy changes without discipline are warned against by the LEX pages; the statement is unsourced there and is not used as evidence [VP-L-006].
- Tactical moves are owned by the named function lead; strategic moves need the named decider plus a second signer.

## Method anchoring
Each judgment names a standard in references/method-standards.md (CC-1 to CC-12). A rule with no registered passage is marked [CHECK]. Passages are in references/verbatim-passages.json.

## Connectors
Companion `widen-options` (include do nothing), `tradeoff`, `bias`, `daii` and `make-decision` for process steps. VITAL Verify `check_claim` for evidence claims. None names a winner. Without connectors, templates/level-questions.md and the memo template carry the same questions.

## Quality bar
Signal validated or the skill stopped; safety signals routed out; every root-cause option has an evidence class; the level is a hypothesis with a named confirmer; do nothing is among the options; a success measure and its reading are named before action; a strategic revision shows its register link and decision-record version; owners and signers are named people; nothing is dated or signed by the skill.
