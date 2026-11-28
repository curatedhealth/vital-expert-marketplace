Input:     the counts table from the analytics owner; benchmarks from task 01
Atom:      none
Tool:      python3.13 scripts/hallmarks.py trajectory-input.json
Template:  templates/trajectory-input.json
Output:    breadth, return-writing and depth in percent, each beside the team's benchmark, and a list of [GAP] hallmarks
Check:     exit 0 or 1; exit 2 means the script refused (no frozen definition, no benchmark or setter, or inconsistent counts) and the run stops until the team supplies it; a hallmark with missing counts stays [GAP]
Human:     the analytics owner confirms the counts
