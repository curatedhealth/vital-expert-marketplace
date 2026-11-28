---
name: rank-portfolio-options
description: "Use when a portfolio team must compare competing launches, indications or markets for finite resources on explicit criteria, with weights and scores set by named people and value ranges supplied by finance. Produces an options-by-criteria matrix with weighted scores, the finance value range beside each score, rank stability when the weights move, and a decision slot for the portfolio lead. Not a valuation, not a ranking made by the tool, not the choice itself (the portfolio lead decides)."
metadata:
  level: CF04
  register_code: CF-04.01.09.3.6        # pending: no live row yet
  verb: rank
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.3 Portfolio Optimization
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [sequence-indications, sequence-launch-countries, run-gate-review, record-launch-decision]
  tools: [scripts/mcda_rank.py, Navigator methods_mcda_rank (optional), Navigator portfolio_place (optional), Verify check_claim (optional)]
  tier: Standard
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional; no expert review. Method report with full text not reachable (abstract only).
---

# Rank portfolio options

## What competent output looks like
- The options and the criteria are the team's. Every criterion carries a weight and the name of the person who set it. The skill sets no weight.
- Every option is scored on every criterion by a named person, on a scale the team set, with a higher score meaning more attractive. The skill scores nothing.
- Each option carries a value range (P10, P50, P90) entered by the finance owner. The range sits beside the weighted score and is never blended into it.
- The output shows rank by weighted score, rank by P50 value, ties, ranges that overlap, and every rank change when a weight moves by the step the team chose.
- The portfolio lead has chosen and stated the trade-off, or the line reads "prepared for decision".
- No weight, score, scale, value or option comes from LEX or TYK2 examples.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Team names options and criteria (task 01) | none | human only |
| 3 | Team sets weights, the scale and the sensitivity step (task 02) | none | human only |
| 4 | Named people score each option on each criterion; finance enters value ranges (task 03) | compare-against-criteria (criteria = the team's criterion definitions; states = scored / unscored) | agent drafts the grid; human scores |
| 5 | Compute weighted scores, value ranges side by side, rank stability (task 04) | scripts/mcda_rank.py | agent alone |
| 6 | Trade-off statement and decision slot (task 05) | compose-draft | agent drafts; human decides |
| 7 | Panel gate before the portfolio is committed (run-gate-review, portfolio profile) | none | human only |

## Rules specific to the method
- Criteria carry explicit weights and scores that are combined into one value score per option, and options are then ordered [VP-E-003]. Weights written and set by named people: the script refuses to run without them. The requirement that they be named people is a platform rule from the owner (people score, AI never scores); it is not drawn from a source.
- A risk-adjusted net present value on its own is a single point estimate [VP-E-004]; the range is shown beside the score [VP-E-005].
- Quantitative and qualitative lenses can point to different portfolios [VP-E-007]. When the team runs more than one lens (for example value-maximizing and near-term cash), it runs the script once per lens with that lens's value ranges, and the lenses are discussed side by side rather than merged [VP-E-008].
- There is no single best portfolio independent of the company's objectives [VP-E-006]. The skill therefore names no winner; the portfolio lead states the trade-off chosen and why.
- A structured, explicit approach to multi-criteria decisions can improve decision quality [VP-E-001]. The report's own design and review checklist [VP-E-002] was read only as an abstract; no checklist item is stated here. Any rule drawn from its body is [CHECK].
- Rank stability under weight change is shown for every criterion at the step the team chose. A step-size rule is [CHECK]: no source was opened that sets one.
- Budget constraints: the skill shows ranks, it does not select a funded set. A selection under a budget is the team's step (method for it is [CHECK]; the budget-constraint section of the MCDA report was not reachable).
- The script refuses to run (exit 2) without a weight and setter per criterion, a score and scorer per option and criterion, a scale and its setter, a value range and setter per option, and the sensitivity step and its setter.

## Method anchoring
Each judgment names a standard in references/method-standards.md (RP-1 to RP-8) and a register row where one exists. No standard on file means [CHECK].

## Connectors
Navigator `methods_mcda_rank` and `portfolio_place` can run the same arithmetic or place options on a grid, only on weights and scores the team entered and only after the team has set them. Verify `check_claim` for source statements. Never to set a weight, score a criterion or choose an option. Offline fallback: scripts/mcda_rank.py and a markdown record.

## Quality bar
Script exit 0 or every finding listed as [GAP]; every weight and score traced to a named person; value ranges signed by the finance owner; ranges and rank changes shown, no option recommended; the decision line says who decided or "prepared for decision".
