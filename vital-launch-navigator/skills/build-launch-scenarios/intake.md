# Intake: build-launch-scenarios

Ask for all of these in one message.
1. The asset and the output measure the scenarios speak to (for example, annual net sales in a unit the team names). Missing: ask; do not choose a measure.
2. The value formula the team uses to combine drivers, written by the team or by finance (for example, patients times share times net price). Missing: stop; the skill does not write the finance model.
3. The drivers the team judges most uncertain and highest in impact, each with an owner. Missing: ask the team to name them; do not select drivers for them.
4. For each driver: a low, a base and a high, the person who set the range, and its source. Missing range: stop. Missing source: record `source: [GAP]`.
5. The events and the moves: for each scenario, the trigger event the team would watch for and the proactive or reactive move agreed with a named owner. Missing: record `[GAP]`; do not invent a trigger or a move.
6. Value tree leaves with ranges, if a value driver tree exists (build-value-driver-tree). Missing: proceed with the drivers the team lists.
7. Analog data or a reference-class position, if anchor-forecast-to-reference-class has been run. Missing: mark "not yet run".
8. The decider who accepts the risk posture and the finance owner who signs the numbers. Missing: `decider: [GAP]`, `finance owner: [GAP]`.

Don't: never assume a range, a distribution, a probability, a trigger level, a posture or a date. Never pick the scenario to plan on. If a request is to "fill in the ranges" or "use typical ranges", refuse and ask the owners.
