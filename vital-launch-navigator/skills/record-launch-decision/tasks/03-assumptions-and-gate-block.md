Input:     the draft record; the assumption register if one exists; the gate wrapper fields (gate code, verdict, conditions)
Atom:      compose-draft
Tool:      none
Template:  templates/decision-record.md, part 7 and the launch_gate block
Output:    each assumption with its signal, the threshold that reopens the decision and an owner; the launch_gate block (gate code, decision type, verdict, conditions with owners)
Check:     no assumption lacks a signal, a threshold or an owner (otherwise [GAP]); a Conditional verdict has conditions with owners
Human:     the decider confirms; each assumption owner confirms their line
