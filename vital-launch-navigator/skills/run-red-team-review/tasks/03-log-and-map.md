Input:     the findings as written
Atom:      none
Tool:      none
Template:  templates/findings-register.md, columns "Attacks" and "Raised by"
Output:    one register row per finding mapped to an assumption id or claim; findings with no matching assumption are listed as "no matching assumption"
Check:     no finding was edited, merged, dropped or re-rated; every finding keeps its raiser and its own severity
Human:     none; the red team corrects a mapping when needed
