Input:     rank-input.json filled by the team (templates/rank-input.json)
Atom:      none
Tool:      python3.13 scripts/mcda_rank.py rank-input.json
Template:  templates/rank-document.md, sections "Ranking" and "Rank stability"
Output:    weighted score and rank per option; P50 value rank beside it; ties; overlapping value ranges; every rank change under the weight step
Check:     exit 0 or every finding carried to "Open items"; exit 2 means a weight, score, scorer, scale, range or setter is missing and the run stops; no option is recommended
Human:     the portfolio lead reads the matrix
