Input:    judged rows, failure-mode screen
Atom:     compose-draft (structure = templates/evidence-register.md)
Tool:     python3 scripts/validate_register.py register.json --pretty (fixture: evals/fixtures/good-register.v2.json; shape: templates/register.schema.json)
Template: templates/evidence-register.md
Output:   evidence register (markdown + register.json), one-page summary leading with the three most consequential gaps
Check:    every rule, threshold, scope limit, convention, owner or number carries its id ([A-Rn], [A-ENGn], [A-GOVn], VP-A-..., AG-n or an input locator), never a file name, or is left out (A-R13); answer-first lines say what each gap blocks, no evaluative "puts ... at risk" line (A-R16); flags are written with the script's flag_basis text in full (A-R18); a [CHECK] or GAP value feeds nothing and the open items say what it blocks (A-R14); no adjustment number without a source (A-R15); no general-knowledge statement (A-R16); script exit 0; zero unresolved triggered modes; register carries failure_mode_screen, gaps, reviewer and clinical_go_no_go HUMAN ONLY; options recommended false; reviewer named before sign-off. Rule: the script output is attached unmodified; a failing run is fixed in the input, never by editing the output
Human:    the named clinical development reviewer signs the register (A-GOV1)
