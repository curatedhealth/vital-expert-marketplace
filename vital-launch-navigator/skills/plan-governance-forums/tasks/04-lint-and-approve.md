Input:     templates/forums-input.json filled from the register
Atom:      none
Tool:      python3.13 scripts/forum_lint.py forums.json
Template:  templates/forum-register.md
Output:    the forum register and the lint result
Check:     script exit 0 or each finding listed as [GAP]; the line says "prepared for approval"
Human:     the sponsor approves by name
