---
name: track-launch-performance
description: "Use each reporting period to compare a launch's actuals with the forecast bands the team froze, list open signals, and name the decisions needed. Produces a performance report with actual against band for every metric and a decisions list. Not a dashboard refresh, not the trajectory classification (use classify-launch-trajectory), not the setting of bands (the team does), not for safety signals (those go to pharmacovigilance)."
metadata:
  level: CF04
  register_code: CF-04.01.09.2.1
  verb: track
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.2 Launch Performance
  agent: launch-navigator-agent
  atoms: [compose-draft]
  requires: []
  feeds: [classify-launch-trajectory, benchmark-launch-curve, decide-course-correction]
  tools: [scripts/variance_vs_bands.py, Navigator methods_scenario (optional, bands)]
  tier: Standard
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional; no expert review.
---

# Track launch performance

## What competent output looks like
- Every compared metric and period has a band (low, mid, high) that a named person froze before the launch, under one band set with one stated horizon. Bands from different sets are never pooled.
- Each row shows actual, mid, variance (absolute and percent) and a position: below band, within band or above band. The position is a fact about the numbers. It is not a verdict on the launch.
- A missing actual or a missing band is listed as [GAP]. Nothing is estimated to close it.
- Open signals are listed by rule_id. Each carries its named owner. The report does not validate or close a signal.
- A safety metric is never compared as a commercial KPI. It appears only as a read-only pointer to the pharmacovigilance process.
- The report ends with the decisions needed and who decides each one. A report with no decision list is incomplete (FM-P1).
- The script exits 0, or every outside-band row and gap is listed in the report.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Ingest actuals from the feed owners and match them to bands (task 01) | none | agent alone |
| 3 | Compute variance against the frozen bands (task 02) | scripts/variance_vs_bands.py | agent drafts; human reviews |
| 4 | Draft the performance report (task 03) | compose-draft | agent drafts; human reviews |
| 5 | Owners comment on their metrics (task 04) | none | human only |
| 6 | List the decisions needed and assemble (task 05) | compose-draft | agent alone |

## Rules specific to the method
- A band is three numbers and a setter. If none is entered the script refuses (exit 2). Nothing is inferred from a source's published band wording.
- Freeze one forecast-attainment band set before launch [CHECK]. Never pool baselines that have different thresholds or horizons: published sets do differ (80/120 percent of expected sales in two sources, 90/110 percent in a third) [VP-E-001, VP-E-003, VP-E-004]; the freeze-and-no-pooling rule is the design's (method standard TP-3).
- Variance is computed against the mid. A mid of 0 gives "variance percent undefined" and no division.
- Outside band means a person looks. The skill never calls a launch failing, on track or recovered; classification belongs to classify-launch-trajectory and the launch lead.
- Keep the horizon visible in the report. A horizon shorter than the team's stated one is a stated limit (FM-P2); one vendor argues for a 36-month window rather than 12 months [VP-E-007].

## Method anchoring
Each judgment names a standard in references/method-standards.md (TP-1 to TP-6). Standards without a registered passage in references/verbatim-passages.json are [CHECK].

## Connectors
Feed owners supply actuals as a file or table. Navigator `methods_scenario` can compute bands from numbers people entered; it never sets them. Verify `check_claim` for any external figure cited. Without a connector, the bundled script computes on entered data.

## Quality bar
Script exit 0, or every outside-band row and gap listed; every band has a setter and one band set; the decisions list is present; no safety metric compared; no verdict word on the launch.
