Input:    all above
Atom:     compose-draft (structure = templates/estimate.md)
Tool:     python3 scripts/validate_estimate.py estimate.json (schema templates/estimate.schema.json)
Template: templates/estimate.md
Output:   estimate document and estimate.json with failure_mode_screen (every id in references/failure-modes.md), gaps, reviewer (null = UNSIGNED), options with recommended false, decisions_needed with deciding role, pointers as CF-01.02.06.1.3:<path>
Check:    validate_estimate.py exit 0; answer first in at most three lines; UNSIGNED shown until owner named; open items, decisions and next skill listed. Rule: attach the script outputs unmodified; no single-point figure, recommendation, verdict or EU probability in any text; every rule, period, threshold, scope limit or number carries its id ([B-Rn], VP-B-..., AG-n or an input field) or is left out [B-R23]; no "owner ruling", file name or bare ENGINEERING RULE label as a basis (cite B-Rn, B-ENGn, B-GOVn); no threshold without its id; no effect stated for a [GAP], [CHECK] or candidate value; no date the inputs do not give [B-ENG11]; only passage ids this skill registers or names [B-R21]; a blocked timeline is stated as blocked, never filled from another row [B-R9, B-R18]
Human:    the named owner signs [B-GOV5, B-GOV8]; the final probability and timeline number is the owner's
