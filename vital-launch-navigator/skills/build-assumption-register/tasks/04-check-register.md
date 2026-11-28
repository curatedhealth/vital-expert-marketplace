Input:     the completed templates/register-input.json
Atom:      none
Tool:      python3.13 scripts/register_check.py register.json
Template:  templates/register-document.md, section "Checks"
Output:    findings, count of triggers wired, list of assumptions with no signpost
Check:     exit 0, or every finding listed as [GAP]; the minimum count is the team's
Human:     none (script)
