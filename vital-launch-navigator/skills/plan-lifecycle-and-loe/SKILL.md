---
name: plan-lifecycle-and-loe
description: "Use when a brand team needs to plan lifecycle extensions and loss-of-exclusivity defence early: erosion scenarios from analog curves the team chose, extension options, multi-front defence levers, and a decision slot. Produces a lifecycle plan document and an erosion table. Not patent strategy (legal), not pricing, not a forecast of when exclusivity ends (legal states that), not a choice of defence (the brand lead decides)."
metadata:
  level: CF04
  register_code: CF-04.01.09.3.1        # existing CF04, Portfolio Optimization
  verb: plan
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.3 Portfolio Optimization
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [monitor-lifecycle-triggers, run-gate-review]
  tools: [scripts/erosion_apply.py, Verify check_claim (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional; no expert review.
---

# Plan lifecycle and loss of exclusivity

## What competent output looks like
- The loss-of-exclusivity point is a fact the legal owner stated, in the team's own period labels. The skill never computes it, recalls it or estimates it. If absent it reads [GAP] and the erosion step does not run.
- Every erosion curve is an analog curve that a named person chose, with its source. The skill supplies none and extrapolates none: a period beyond the end of a curve is marked [GAP] and left out of totals.
- Extension options (for example a new route or form) are listed with an owner, an evidence need and a decision slot. The skill does not rank them.
- Defence is planned on several fronts; the cited source names four (patients, prescribers, payers, pharmacy distribution channels) [VP-E-007], and the team names its own. Every front has a named owner (platform rule). Rule-driven price pressure (for example a government price negotiation) is treated as a loss-of-exclusivity-like event only where the team judges it applies, and the rule citation carries its source.
- The brand lead has decided or the line reads "prepared for decision". Legal has confirmed the dates or the line reads "legal confirmation: [GAP]".
- No curve, timing rule, horizon or number comes from LEX or TYK2 examples.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Team places the brand in an archetype (task 01) | none | human only |
| 3 | Team chooses analog erosion curves and states the loss-of-exclusivity point (task 02) | none | human only |
| 4 | Apply the curves to the baseline (task 03) | scripts/erosion_apply.py | agent alone |
| 5 | Draft extension options and the multi-front defence plan (task 04) | compare-against-criteria (criteria = the front-coverage rule, LC-4 in references/method-standards.md) | agent drafts; human reviews |
| 6 | Assemble, set up the situation-room section, brand lead decides, legal confirms (task 05) | compose-draft | agent drafts; human decides |

## Rules specific to the method
- The script refuses to run (exit 2) without a team baseline, a team-stated loss-of-exclusivity period with a named stater, and at least one curve with a named chooser. It supplies no default curve and no horizon.
- Erosion is the team's analog applied to the team's baseline. The output is a scenario, not a prediction, and shows the analog's source beside the numbers.
- Defend value, not only volume: the plan shows net value lost, not units alone (LC-3) [VP-E-003] [VP-E-004].
- Planning start timing, patent-cliff timing and long-horizon trajectories in LEX and in trade summaries are method detail only; they appear as prompts marked "example", never as defaults. The team states when it will start (LC-2).
- LEX uses two conflicting timings for lifecycle-management work (conflict C-LEX-26). The skill shows that a conflict exists and the team chooses its own; it takes neither.

## Method anchoring
Each judgment names a standard in references/method-standards.md (LC-1 to LC-12). No standard on file means [CHECK]. LC-1 to LC-5, LC-7 and LC-8 were checked against the original IQVIA blog (a vendor-authored source, not a study); LC-10 and LC-11 rest on LEX only and stay [CHECK]. Planning start time is not stated by the skill; the cited source says many brands wait until two years out, which is often too late [VP-E-001].

## Connectors
Verify `check_claim` for any cited external statistic or rule against its quoted passage. Legal or the function owner hands over the loss-of-exclusivity facts by file. Never to supply a date, a curve or a patent view. Offline fallback: the script and a markdown record; claims marked [CHECK].

## Quality bar
Script exit 0 or every finding listed as [GAP]; the loss-of-exclusivity point names who stated it and whether legal confirmed; every curve names its chooser and source; the decision line says who decided or "prepared for decision".
