Input:     all sections
Atom:      compose-draft
Tool:      python3.13 scripts/scorecard_lint.py scorecard.json
Template:  templates/scorecard-document.md
Output:    the scorecard document and the lint result
Check:     exit 0, or every finding listed as [GAP]; exit 2 means a team input is missing; acceptance line says 'prepared for acceptance'
Human:     the launch lead accepts by name
