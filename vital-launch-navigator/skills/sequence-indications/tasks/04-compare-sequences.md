Input:     sequence-input.json filled by the team
Atom:      none
Tool:      python3.13 scripts/indication_sequence_compare.py sequence-input.json
Template:  templates/sequence-document.md, section "Sequence comparison"
Output:    total per sequence at low, base and high; rank per band; rank changes between bands; ties shown; sequences by doctrine; open items
Check:     exit 0 or every finding carried to "Open items"; exit 2 means a value, coefficient, setter or combining rule is missing and the run stops; no sequence is recommended
Human:     the portfolio lead reads the comparison
