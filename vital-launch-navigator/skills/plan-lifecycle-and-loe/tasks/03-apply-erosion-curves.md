Input:     erosion-input.json filled by the team
Atom:      none
Tool:      python3.13 scripts/erosion_apply.py erosion-input.json
Template:  templates/lifecycle-document.md, section "Erosion scenarios"
Output:    eroded series per curve, value lost per curve, periods beyond a curve marked [GAP]
Check:     exit 0 or every finding carried to "Open items"; exit 2 means a baseline, loss-of-exclusivity point or curve chooser is missing and the run stops
Human:     the brand lead reads the scenarios; the skill does not choose one
