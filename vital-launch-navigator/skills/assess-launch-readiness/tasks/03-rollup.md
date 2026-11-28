Input:     scores file; team scale, weights and bars with setters
Atom:      none
Tool:      python3.13 scripts/readiness_rollup.py scores.json
Template:  templates/rollup-input.json
Output:    median, spread, below-bar set, weakest dimension, weighted index, sensitivity (five weight steps), findings
Check:     exit 0 or 1 with findings listed; exit 2 means a team input is missing and the roll-up does not exist yet
Human:     the team supplies any missing input
