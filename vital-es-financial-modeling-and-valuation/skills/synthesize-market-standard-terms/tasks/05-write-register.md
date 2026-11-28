Input:    tasks 01 to 04 and templates/market-terms-register.md
Atom:     compose-draft
Tool:     python3 scripts/validate_register.py register.json
Template: templates/market-terms-register.md
Output:   the market-terms register: answer in three lines, synthesis, cross-check, caveats, decisions
Check:    validate_register exit 0; HUMAN ONLY fields
Human:    the named reviewer signs

A stop is final (V9-GOV9). If the script stops, do not fill a missing field and do not report a figure from that run.
