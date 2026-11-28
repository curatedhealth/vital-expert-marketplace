Input:     the watch rows; readings or notes from each feed owner
Atom:      classify-text-labels (labels <- the team's trigger kinds; text <- each free-text feed note; states <- one label / cannot tell)
Tool:      none
Template:  templates/watch-list-document.md, section "Readings"
Output:    readings per row as the feed owners supplied them; free-text notes labeled with the team's trigger kinds
Check:     no reading was estimated; a missing reading is written "[GAP]"; a note labeled "cannot tell" is left unlabeled
Human:     the feed owner confirms their readings
