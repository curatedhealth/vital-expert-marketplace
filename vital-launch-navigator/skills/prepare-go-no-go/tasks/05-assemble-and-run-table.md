Input:     the completed memo input file
Atom:      compose-draft
Tool:      python3.13 scripts/hardstop_table.py memo-input.json
Template:  templates/go-no-go-memo.md
Output:    the memo with the hard-stop table, options by market, Plan B, pointers and a blank decision slot; the findings list
Check:     script exit 0, or every finding is shown as [GAP]; the first line states the hard-stop count or "No hard stops defined"; no recommendation text
Human:     none; the decider reads the memo
