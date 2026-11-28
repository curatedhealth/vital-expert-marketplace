Input:     the drivers list
Atom:      none
Tool:      python3.13 scripts/curve_align.py curves.json
Template:  templates/curve-comparison.md, section "Priority and hand-off"
Output:    the drivers in the order the named person set; the hand-off to decide-course-correction
Check:     the order is the person's, with their name; script exit 0 or every finding listed; the review line says "prepared for review"
Human:     the launch lead prioritizes and accepts by name
