Input:    tasks 01 to 04 and templates/scenario-communication.md
Atom:     compose-draft
Tool:     python3 scripts/validate_register.py register.json
Template: templates/scenario-communication.md
Output:   the register: answer in three lines, range, what would change the call, decisions, questions
Check:    validate_register exit 0; HUMAN ONLY fields
Human:    the named reviewer signs

A stop is final (V6-GOV9). If the script stops, do not fill a missing field and do not report a figure from that run.
