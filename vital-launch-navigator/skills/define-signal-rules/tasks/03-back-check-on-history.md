Input:     rules JSON (templates/rules-input.json); series and baseline from the team
Atom:      none
Tool:      python3.13 scripts/signal_rules_eval.py rules.json
Template:  templates/rule-table.md, section "Back-test"
Output:    hits per period and the false-alarm count on the baseline for each series rule
Check:     the script ran (exit 0 or 1); a refusal (exit 2) is reported as "missing team input", not worked around; event rules are listed as logged by hand
Human:     the setter reviews the false-alarm count and changes limits with a stated reason
