Input:     the draft report and owner comments
Atom:      compose-draft
Tool:      python3.13 scripts/variance_vs_bands.py performance.json
Template:  templates/performance-report.md, section "Decisions needed"
Output:    the performance report with a decisions list (decision, who decides, options including do nothing)
Check:     script exit 0, or every finding listed as [GAP]; the decisions list exists; the review line says "prepared for review"
Human:     the launch lead accepts by name
