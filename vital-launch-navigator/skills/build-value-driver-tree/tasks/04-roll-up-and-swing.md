Input:     the completed templates/tree-input.json
Atom:      none
Tool:      python3.13 scripts/vdt_rollup.py tree.json
Template:  templates/vdt-document.md, sections "Roll-up" and "Swing"
Output:    branch totals, swing ranking, gap list, answer-first line
Check:     exit 0, or every gap listed; the ranking is labeled arithmetic, not priority
Human:     none (script); the strategy lead reads the result
