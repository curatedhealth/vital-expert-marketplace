Input:     watch rows and readings as JSON (templates/watchlist-input.json)
Atom:      none
Tool:      python3.13 scripts/trigger_watch.py watchlist.json
Template:  templates/watch-list-document.md, section "State per trigger"
Output:    state per row (crossed, not crossed, not evaluated), crossed list, gap list, pointer rows
Check:     exit 0, or every crossed row and gap carried into the document; exit 2 means a limit, window, setter or route is missing: return to task 01
Human:     the response owner reads each crossed row
