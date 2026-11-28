Input:     dimensions; named people (intake items 2, 6)
Atom:      none
Tool:      none
Template:  templates/scorecard-input.json, fields owner, owner_accepted, weight, weight_set_by, bar, bar_set_by
Output:    owners accepted, weights and bars with named setters, or [GAP]
Check:     no weight or bar was supplied by the agent; every number has a setter
Human:     owners accept; each setter states their number; the decider accepts
