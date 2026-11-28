Input:     all sections
Atom:      compose-draft
Tool:      python3.13 scripts/hallmarks.py trajectory-input.json
Template:  templates/trajectory-card.md
Output:    the trajectory classification card and the final script result
Check:     script exit 0, or every finding listed as [GAP] on the card; the freeze record, benchmark setters, analog reasons and classifier are present; the card states it is observational evidence
Human:     the launch lead signs by name
