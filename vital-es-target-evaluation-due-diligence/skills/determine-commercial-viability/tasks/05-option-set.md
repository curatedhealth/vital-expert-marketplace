Input:    the conditions from task 03 and the access interface from task 04
Atom:     rank-by-consequence (orders the open items by what each puts at risk; it does not rank the options)
Tool:     python3 scripts/option_set.py (options block)
Template: none
Output:   GO, CONDITIONAL GO and NO-GO, each with recommended: false, conditions, evidence for, evidence against and what would change the call; counts of met, not met, straddles and gap; ranking_stability (options not ranked; the hurdle test rechecked on each leave-one-out range when analog_range carries leave_one_out); decisions_needed with who decides
Check:    all three options present; every option carries recommended: false; every open item names an owner skill; every decision names who decides. Rule: the commercial decision is HUMAN ONLY [H-R7]; with exactly three analogs stability is "cannot be checked" [ANALOG-MIN-3] and the per-analog hurdle comparison is shown [PER-ANALOG-HURDLE]; never a two-analog range or median [H-R1]
Human:    the decision owner decides; the named reviewer with commercial experience reviews the output; the skill states no opinion
