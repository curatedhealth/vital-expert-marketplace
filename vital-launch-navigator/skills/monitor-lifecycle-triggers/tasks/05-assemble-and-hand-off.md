Input:     all sections
Atom:      compose-draft
Tool:      python3.13 scripts/trigger_watch.py watchlist.json
Template:  templates/watch-list-document.md
Output:    the watch list document; in-market rows packaged for define-signal-rules
Check:     script exit 0, or every finding listed as [GAP]; the review line says "prepared for review"
Human:     the portfolio lead accepts by name
