Input:     intake items 5 and 6; the criterion definitions from task 01
Atom:      compare-against-criteria (criteria <- the team's definitions; subject <- each option; states <- scored by a named person / unscored)
Tool:      none
Template:  templates/rank-document.md, section "Scores and value ranges"
Output:    a grid of scores with the scorer per cell; value range per option with the finance setter; blank cells read [GAP]
Check:     no cell was scored by the agent; every score sits inside the team's scale; ranges satisfy P10 <= P50 <= P90
Human:     each named scorer enters their scores; the finance owner signs the ranges
