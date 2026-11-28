Input:     the market list; the hard-stop table; scorecard pointer
Atom:      none
Tool:      Decision Companion widen-options (optional)
Template:  templates/memo-input.json, field "markets"
Output:    for each market a list of options that includes go, hold and withdraw, plus any the team adds
Check:     hold and withdraw are present or the team said they are not options; a cut in investment on outdated expectations is flagged [VP-E-001]
Human:     the decider reviews the options
