Input:     the hard stops; the evidence the owners supplied
Atom:      compare-against-criteria (criteria <- the hard stop text; subject <- the evidence; states <- consistent with the stop being triggered / consistent with clear / cannot tell)
Tool:      VITAL Verify check_claim for factual claims (optional)
Template:  templates/memo-input.json, fields "state", "state_evidence", "state_checked_by"
Output:    a draft reading per hard stop, and the state a named person entered
Check:     the state is entered by a person; "cannot tell" becomes "unknown"; every triggered or clear state lists its evidence
Human:     the named checker enters the state
