Input:     rule table, back-test, routes
Atom:      compose-draft
Tool:      python3.13 scripts/signal_rules_eval.py rules.json
Template:  templates/rule-table.md
Output:    the published rule table with owners and the register link
Check:     script exit 0 or each finding listed as [GAP]; the record says "prepared for acceptance"
Human:     every response owner accepts; the decider accepts the severity map by name
