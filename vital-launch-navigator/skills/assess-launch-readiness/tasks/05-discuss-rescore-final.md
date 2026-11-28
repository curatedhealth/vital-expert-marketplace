Input:     summary; owners' discussion
Atom:      none
Tool:      python3.13 scripts/readiness_rollup.py scores.json (second round, separate file)
Template:  templates/rollup-input.json
Output:    final roll-up and sensitivity note for the second round
Check:     first-round and second-round files are kept apart; no averaging across rounds [CHECK: AR-2]; script exit handled as in task 03
Human:     owners re-score their own dimension; the decider reviews
