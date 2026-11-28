Input:     rows with owners and cadence; the rule ids from define-signal-rules (or `[GAP]` until it runs)
Atom:      none
Tool:      none
Template:  templates/watchlist-document.md, section "Rows" (rule and route columns)
Output:    every row linked to a rule id and a response owner, or [GAP]; safety rows with route pv and no rule severity
Check:     no commercial rule is attached to a pv row; every other row has a rule or [GAP]
Human:     each response owner accepts; the launch decider accepts the severity map later in define-signal-rules
