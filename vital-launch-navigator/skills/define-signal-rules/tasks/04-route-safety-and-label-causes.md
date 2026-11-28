Input:     rules; safety feed list; any root-cause hypotheses
Atom:      classify-text-labels (labels: commercial, pv; evidence class)
Tool:      none
Template:  templates/rule-table.md, section "Routes"
Output:    each safety metric as a pv pointer row with no severity, response or arc; each root-cause hypothesis labeled with its evidence class
Check:     no safety metric has a commercial rule; the script reports no route finding
Human:     the pharmacovigilance owner is informed; the skill assigns nothing to them
