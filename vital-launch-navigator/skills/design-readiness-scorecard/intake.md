# Intake: design-readiness-scorecard

Ask for all of these in one message.
1. The launch context: asset, markets in scope, launch archetype if known. Missing archetype: ask; if still unknown, record "not yet set".
2. The team's named dimension owners and the launch lead. Missing: output marks `owner: [GAP]` and stops before step 4.
3. The gate checkpoints the team uses and, if they exist, the exit criteria from design-gate-framework. Missing: each dimension's gate cell reads `[GAP]`.
4. Dimensions the team already tracks, if any. Missing: offer the menu in templates/scorecard-document.md as examples only.
5. The scale the team wants and who set it. Missing: the scale section reads "not yet set"; the script will refuse to lint.
6. The weight and bar per dimension and who sets each. Missing: stop at step 4; do not suggest numbers.

Don't: never assume dimensions, a count of dimensions, a scale, a weight, a bar, a cadence or a date. If asked to "suggest the bars" or to "use the standard scale", refuse and ask the team. If asked to score, route to assess-launch-readiness.
