Input:     the findings register
Atom:      none
Tool:      none
Template:  templates/findings-register.md, columns "Response" and "Answered by"
Output:    for each finding the decider's answer: addressed (with how), accepted as a risk, or rejected (with the reason), and the decider's name
Check:     a finding with no answer is marked "open"; "rejected" has a reason; the answers are the decider's words
Human:     the named decider, who answers by name; the skill never answers
