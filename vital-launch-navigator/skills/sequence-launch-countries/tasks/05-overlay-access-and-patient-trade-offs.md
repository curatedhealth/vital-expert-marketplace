Input:     the cascade results; intake items 4 and 8
Atom:      compare-against-criteria (criteria <- the team's access criteria; subject <- each sequence; states <- met / not met / unscored)
Tool:      none
Template:  templates/sequence-document.md, section "Access and patient trade-offs"
Output:    a table of each sequence against the team's access criteria, with the cases where lower erosion means later patient access; vendor-source prompts labelled
Check:     no criterion or threshold came from the agent; unscored cells read [GAP]; the 12 percent erosion and the 532-day median appear only as labelled examples
Human:     the portfolio lead reviews the trade-offs
