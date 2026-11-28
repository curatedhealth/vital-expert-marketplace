---
name: anchor-forecast-to-reference-class
description: "Use when a launch team wants to see where a forecast (for example a P50) sits against how comparable launches actually turned out before the team accepts it. Takes a set of analogs that people chose, with the match criteria and the forecast and actual outcome of each at a stated timepoint, and returns the analog table, the distribution, the percentile position of the value, a plain-words base rate and caveats. Not a replacement for the asset-specific forecast, not a source of analogs, not a recommendation to apply an uplift."
metadata:
  level: CF04
  register_code: CF-04.01.09.1.7        # pending, no live row
  verb: anchor
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.1 Launch Strategy
  agent: launch-navigator-agent
  atoms: [extract-requirements-from-source, compare-against-criteria, compose-draft]
  requires: [build-launch-scenarios]
  feeds: [build-launch-scenarios, run-gate-review]
  tools: [scripts/reference_class.py, Verify qualify_source (optional), Navigator Curator evidence read (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; no expert review.
---

# Anchor the forecast to a reference class

## What competent output looks like
- A list of analogs that named people chose, with the match criteria they used, each with source, forecast, actual and a stated timepoint.
- A distribution of actual-to-forecast ratios (minimum, quartiles, median, maximum), the percent rank of the value under test among the analog actuals, and a base rate in one plain sentence.
- Caveats stated: how analogs were chosen, timepoints not pooled, evidence on the method is mixed.
- If the team picked probability levels, the arithmetic at those levels is shown and labeled as not a recommendation. The skill holds no uplift constant and decides nothing about applying one.
- The strategy lead's acceptance of the analog set is recorded by name, as "prepared, not signed".

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | People choose the criteria and the analogs (task 01) | none | human only |
| 3 | Extract forecast, actual, timepoint and source for each analog (task 02) | extract-requirements-from-source | agent with review |
| 4 | Distribution and position (task 03) | scripts/reference_class.py | agent alone |
| 5 | State the base rate in words and the caveats (task 04) | compare-against-criteria | agent with review |
| 6 | Team decides whether to adjust the forecast; assemble (task 05) | compose-draft | human decides; agent drafts |

## Rules specific to the method
- The method takes the outside view: it places the forecast in the distribution of outcomes of comparable past cases and does not forecast the specific events of the case [VP-E-002] [VP-E-003].
- Three steps: identify a relevant reference class, establish its distribution from credible data on enough cases, compare the case to that distribution [VP-E-001]. How many cases are enough is the team's number (the script has no default); the LEX note gives n of at least 10 as an engagement example [VP-L-001] [CHECK].
- Forecast error is measured as (actual / forecast - 1) x 100 [VP-E-005].
- Evidence on the method is mixed and its validity and limits are open questions [VP-E-006] [VP-E-007]. No pharma validation study of reference-class forecasting was located in the research notes [GAP]. The skill states this in every output.
- Pharma forecast-error figures from the research notes (71%, 58%, 45%; 40% miss by more than 20%) were not reachable in an original in this run and are not quoted [CHECK].
- Analog selection criteria for launches (indication, order of entry, unmet need, chronic or acute, market satisfaction, genericization) come from a vendor blog and are [CHECK]. The team sets and records its own criteria. Access analogs recent, same benefit type, similar price [CHECK].
- Curator evidence and user-supplied analogs are the only data sources (ruling Q-17). Nothing from `nav_benchmarks_*`. An empty store is `[GAP]`.

## Method anchoring
Each judgment names a standard in references/method-standards.md (RC-1 to RC-10). The reference-class steps are anchored in [VP-E-001]; the pharma use is an adaptation of a method documented for infrastructure projects and is [CHECK] as to fit.

## Connectors
Navigator `bridge_for_driver` or `value_range` carry the Curator citation `{record_id, version, grade}` when a figure is read from the store. Verify `qualify_source` for each analog document, never for choosing analogs. Never to fetch or invent analogs. Without them the team hands over a table of analogs with sources.

## Quality bar
Script exit 0, or every finding listed as `[GAP]`; each analog has a source; the criteria setter and analog chooser are named; mixed timepoints are not pooled; the strategy lead's acceptance is recorded as "prepared, not signed".
