Input:    indication, stage, designations (intake item 3); markets in scope
Atom:     none (no atom: a scripted or reading step)
Tool:     none; reads references/rules/pathway-rules.json (route keys, criteria, clocks, status per rule); references/markets/us.md and eu.md
Template: none
Output:   per market: the standard route and each expedited or conditional route that could apply, each with its criteria list
Check:    every route key exists in the rules file for that market; routes resting on a DRAFT guidance are labeled DRAFT; EU routes carry the reform note. the US clock names application type, starting point, receipt date and agreement period keyed to receipt (VP-D-105, VP-D-107, VP-D-108) [D-R8, D-R14]; a route with no verified clock shows "[CHECK] (no verified clock in the references)" and nothing else about timing [D-R17]; no gloss on how a route relates to a clock or an approval without an id [D-R13]. Rule: list routes the evidence might support and routes it clearly cannot; do not rank or choose [D-R9]
Human:    the named regulatory reviewer (counsel for legal rows) reviews the output
