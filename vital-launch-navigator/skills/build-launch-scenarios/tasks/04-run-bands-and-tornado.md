Input:     scenario-input.json filled by the team
Atom:      none
Tool:      python3.13 scripts/scenario_bands.py scenario-input.json
Template:  templates/scenario-document.md, sections "Bands" and "Tornado"
Output:    envelope (all drivers at low, base, high), one-way swing per driver ranked, scenario values, open items
Check:     exit 0 or every finding carried to "Open items" as [GAP]; exit 2 means a range, setter or formula is missing and the run stops
Human:     the strategy lead reads the tornado and says what it means; the skill does not
