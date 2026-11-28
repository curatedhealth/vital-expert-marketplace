Input:     the drafted pack; the team's settings (intake item 6)
Atom:      none
Tool:      python3.13 scripts/gate_pack_check.py gate.json
Template:  templates/gate-input.json
Output:    the pack check result and the pre-read ready for release
Check:     script exit 0, or every finding listed in the pack as [GAP]; the answer-first line is printed
Human:     the decider releases the pre-read
