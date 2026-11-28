Input:     analog set and series as JSON (templates/curve-input.json)
Atom:      none
Tool:      python3.13 scripts/curve_align.py curves.json
Template:  templates/curve-comparison.md, section "Comparison by aligned period"
Output:    per aligned period: actual, analog min, median, max, gap, position, n analogs, censored analogs, percent of peak
Check:     exit 0, or every outside-range period and gap carried into the document; exit 2 means a selector, minimum, rationale or series is missing: return to task 01
Human:     the launch lead reads the comparison
