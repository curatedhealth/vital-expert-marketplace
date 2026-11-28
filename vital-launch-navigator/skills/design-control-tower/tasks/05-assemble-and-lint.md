Input:     all sections; the team's watch list limit and who set it
Atom:      compose-draft
Tool:      python3.13 scripts/watchlist_lint.py watchlist.json
Template:  templates/watchlist-document.md; templates/watchlist-input.json
Output:    the watch list document and the lint result
Check:     script exit 0, or each finding listed as [GAP] in the document; the acceptance line says "prepared for acceptance"
Human:     the launch decider accepts the list size by name
