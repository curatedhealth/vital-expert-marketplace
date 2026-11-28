Input:     cascade-input.json from task 03
Atom:      none
Tool:      python3.13 scripts/price_cascade.py cascade-input.json
Template:  templates/sequence-document.md, section "Cascade results"
Output:    per sequence and market: referenced price, effective price, erosion, access time against the benchmark, MFN flag; markets not launched
Check:     exit 0 or every finding carried to "Open items"; exit 2 means a price, rule, source, cap statement or flag is missing and the run stops; no sequence is recommended
Human:     the Market Access lead reads the cascade; the portfolio lead reads the table
