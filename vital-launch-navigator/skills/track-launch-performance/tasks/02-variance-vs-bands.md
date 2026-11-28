Input:     the frozen band set and actuals as JSON (templates/performance-input.json)
Atom:      none
Tool:      python3.13 scripts/variance_vs_bands.py performance.json
Template:  templates/performance-report.md, section "Actual against band"
Output:    a row per metric and period: actual, mid, variance absolute and percent, position; gap list
Check:     exit 0, or every outside-band row and gap carried into the report; exit 2 means the band set, band order or a pooled set is wrong: return to intake item 2
Human:     the metric owner reads their rows
