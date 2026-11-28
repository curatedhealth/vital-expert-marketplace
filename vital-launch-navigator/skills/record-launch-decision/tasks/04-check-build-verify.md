Input:     the draft record; the team's settings (intake item 4)
Atom:      none
Tool:      python3.13 scripts/record_completeness.py record.json; then Navigator decide_build_record and decide_verify_record
Template:  templates/record-input.json
Output:    the completeness result, the built record with its read-back, and the gaps list
Check:     script exit 0, or every finding listed as [GAP]; the verification result is reported as it is, never as "clean"
Human:     none at this step; the decider reads the gaps list
