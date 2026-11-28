Input:     the register; the scorecard record
Atom:      compose-draft
Tool:      python3.13 scripts/gap_register_check.py gaps.json
Template:  templates/gap-closure-plan.md
Output:    register check result and the updated scorecard record
Check:     exit 0, or every finding listed; exit 2 means a team bar is missing; acceptance of a gap carries a name
Human:     the owner shows closure evidence; the named person confirms
