Input:     intake items 1 and 4; templates/feed-menu.md (example prompts)
Atom:      compare-against-criteria (criteria: each row maps to a leaf or a signpost, or is dropped)
Tool:      Navigator chain_trace (optional)
Template:  templates/watchlist-document.md, section "Candidate rows"
Output:    candidate rows, each with the leaf or signpost it serves; safety metrics marked for pv routing
Check:     no row lacks a leaf or signpost; no row was added from the example menu without a team choice
Human:     the launch decider confirms which candidates go forward
