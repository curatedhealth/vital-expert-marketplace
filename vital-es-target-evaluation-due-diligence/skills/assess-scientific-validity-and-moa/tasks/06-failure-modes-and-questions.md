Input:    the outputs of tasks 01 to 05; references/failure-modes.md
Atom:     compare-against-criteria (triggered / not triggered / cannot tell)
Tool:     none
Template: none
Output:   the failure-mode screen for FM-01 to FM-06, each triggered mode with register_ref and report_ref (CF-01.02.06.1.1:<section>[<n>]); questions for the named scientist; gaps with consequences
Check:    "triggered" points to a register row; "not triggered" has a written reason; "cannot tell" has a gap. the first question is the confirm-inputs question [F-R18]; no question presupposes a fact the inputs do not give, and no question carries general knowledge about a class, target, model or regulator [F-R14]; every gap has a consequence [F-R16]. Rule: every question is one the scientist can answer from named evidence
Human:    the named scientist reviews every mode marked triggered
