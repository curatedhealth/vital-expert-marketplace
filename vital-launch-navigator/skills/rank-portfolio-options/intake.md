# Intake: rank-portfolio-options

Ask for all of these in one message.
1. The options being compared (assets, indications or markets) and what resource is finite. Missing: ask; do not propose options.
2. The criteria the team will use and what a higher score means for each. Missing: ask; do not supply a criterion list.
3. The weight for each criterion and who sets it. Missing: stop; record `weight: [GAP]`. The script refuses to run.
4. The scale (lowest, highest) and who set it. Missing: stop.
5. Who scores each option on each criterion. Missing: record `scored_by: [GAP]`; the grid stays empty for that cell.
6. The value range (P10, P50, P90) for each option and the finance owner who set it. Missing: record `[GAP]`; no ranking is run.
7. The step by which the weights will be moved in the stability check and who chose it. Missing: stop.
8. The portfolio lead (decides) and the finance owner (signs the ranges). Missing: `[GAP]`.

Don't: never assume a weight, a scale, a score, a value or a sensitivity step. Never rank "to get started". If asked to pick one, state that the portfolio lead decides, show the matrix, and stop.
