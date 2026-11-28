Input:     task 01 output
Atom:      rank-by-consequence (optional)
Tool:      scripts/capacity_plan.py
Template:  templates/budget-capacity-plan.md, section "Capacity"
Output:    capacity table and over-allocation list
Check:     script exit 0, or each finding listed; the script refused if sponsor, finance owner or unit was missing
Human:     sponsor reviews responses
