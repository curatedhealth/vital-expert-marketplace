# Intake: assess-launch-readiness

Ask for all of these in one message.
1. The scorecard (from design-readiness-scorecard): dimensions, outcome statements, scale. Missing: stop and route to design-readiness-scorecard.
2. One named scorer per dimension (the owner). Missing: record `owner: [GAP]`; that dimension cannot be rolled up.
3. The team's weights and the team's bar per dimension, with the name of who set each. Missing: stop. The script refuses to run, and the skill suggests none.
4. The evidence list per dimension and its class (M measured, V asserted by a document, O owner ruling, H design proposal). Missing: a score is entered only when tagged `evidence: none`; it is flagged in the output.
5. The milestone list with the critical path, if the team has one. Missing: the critical-path view is "not provided".
6. Which checkpoint this is, and whether the previous roll-up exists. Missing: proceed; no comparison is drawn.

Don't: never score, never propose a weight or a bar, never fill a missing score, never carry a bar from another launch. If asked to "just score it", refuse and ask the owners. If asked to say Pass or Hold, refuse and route to run-gate-review or prepare-go-no-go.
