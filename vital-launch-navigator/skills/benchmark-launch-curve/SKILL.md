---
name: benchmark-launch-curve
description: "Use when launch performance is off its band or a signal asks why, to compare actuals with the analog launch curves the team chose and list candidate underperformance drivers. Produces a time-aligned curve comparison, percent of peak by period, a gap to the analog median, and a drivers list for a person to prioritize. Not a diagnosis on its own, not the choice of analogs (the team does), not the course-correction decision (use decide-course-correction)."
metadata:
  level: CF04
  register_code: CF-04.01.09.2.2
  verb: benchmark
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.2 Launch Performance
  agent: launch-navigator-agent
  atoms: [extract-requirements-from-source, compose-draft]
  requires: []
  feeds: [decide-course-correction]
  tools: [scripts/curve_align.py]
  tier: Standard
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional; no expert review.
---

# Benchmark the launch curve

## What competent output looks like
- The analog set was chosen by a named person, and every analog carries a stated selection rationale. The skill never picks an analog and never adds one.
- The team set the minimum number of analogs a period needs before it is compared. Periods with fewer are listed "not compared" with [GAP]; nothing is extrapolated.
- Series are time-aligned to each launch's own start, so launches from different calendar periods line up on the same axis.
- Each compared period shows the analog minimum, median and maximum, the actual, the gap to the median, the position against the analog range, and percent of each analog's own peak. An analog whose peak was not reached is flagged, so its percent of peak is read as percent of observed maximum.
- Analogs that end before the compared period are named as censored. The count of analogs behind every period is shown.
- Environment shifts since each analog launched are stated by the team as a caveat (FM-B2). The skill does not judge comparability.
- The drivers list is candidates for a person to prioritize. It names no cause as the answer.
- The script exits 0, or every outside-range period and gap is listed.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Team chooses the analog set, the rationale per analog and the minimum count (task 01) | none | human only |
| 3 | Time-align the actual and analog series to each launch's start (task 02) | extract-requirements-from-source (requirements = the team's analog criteria; source = the analog documents) | agent alone |
| 4 | Compute percent of peak and the gap (task 03) | scripts/curve_align.py | agent drafts; human reviews |
| 5 | List candidate drivers: reach, access, persistence and others the team names (task 04) | compose-draft | agent drafts; human reviews |
| 6 | Team prioritizes drivers; hand to decide-course-correction (task 05) | none | human only |

## Rules specific to the method
- The analog set, each rationale and the minimum analog count are the team's. The script refuses (exit 2) without a named selector and a team minimum.
- Censoring [CHECK, no source found; BC-5 is a [GAP]]: a short analog series can make later periods look better or worse than they were. The skill names censored analogs per period and does not average over them silently (FM-B1).
- Environment shifts: an analog from an earlier market may not transfer; a vendor text notes the launch environment may have changed [VP-E-008]. The team states shifts; the skill repeats them next to the result (FM-B2).
- Position against the analog range is a fact about numbers. It is not a diagnosis. Drivers are hypotheses with their evidence class.
- A percent-of-peak figure published by a source is a [CHECK] prompt, never a reference value.

## Method anchoring
Each judgment names a standard in references/method-standards.md (BC-1 to BC-6). Standards without a registered passage in references/verbatim-passages.json are [CHECK] or [GAP].

## Connectors
Analog curves and access analogs arrive as files from the team or the feed owners. Verify `qualify_source` and `check_claim` for any analog document cited. Navigator `methods_scenario` can compute from numbers people entered. Never to choose an analog, never to supply an analog curve. Without a connector, the bundled script computes on entered data.

## Quality bar
Script exit 0, or every outside-range period and gap listed; every analog has a rationale and a named selector; the minimum count is the team's; censored analogs named; drivers marked as candidates; no cause stated as proven.
