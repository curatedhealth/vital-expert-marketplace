Input:    tasks 01 to 04 outputs; references/failure-modes.md
Atom:     compare-against-criteria (criteria = every mode in references/failure-modes.md, IP-01 to IP-09; state set: triggered / not triggered / cannot tell)
Tool:     none
Template: none
Output:   failure-mode screen (each mode resolved) and questions for counsel (each tied to a register row or a mode), including any 156(a) condition shown as [GAP] and any terminal-disclaimer [CHECK]
Check:    "triggered" names a register_ref; "not triggered" has a written reason; "cannot tell" has a gap entry; validate_register.py reads the mode list from failure-modes.md. Rule: a question asks counsel to decide; it never answers itself
Human:    the named patent counsel (or named IP reviewer) decides; the skill states no opinion
