Input:    signed register, failure-mode screen from skill A, benchmark
Atom:     compare-against-criteria (criteria = register findings and triggered failure modes; states: moves probability down / up / no move / cannot tell)
Tool:     none
Template: none
Output:   per adjustment: id, transition, multiplier low / mid / high, bounds_source ("input:<locator>" or a cited B-Rn / VP-B-nnn), reason, ref (register row id or FM id), upward_basis if above 1. A candidate whose bounds no input or cited rule gives: listed as an open item (what it would adjust, reason, ref, the bound the team must supply); it enters no chain, range or sensitivity row and is never run as a what-if; a team bound the input itself calls unsourced ("no source", "internal view, no source") is such a candidate [B-R19]
Check:    every triggered failure mode and every register row with a high or some-concerns risk of bias has either an adjustment or a written no-move reason. Rule: no adjustment from general impression; a person confirms each one. The agent never sets bounds itself; a [CHECK] or [GAP] value never sets or bounds a multiplier [B-R18, B-R19]. An upstream finding is cited by its register row id; another skill's passage ids only where references/failure-modes.md names them [B-R21]
Human:    the BD or investment lead supplies or confirms each adjustment's bounds [B-GOV4]
