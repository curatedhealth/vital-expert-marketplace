# Intake: track-launch-performance

Ask for all of these in one message.
1. The metrics the team tracks and the reporting period label for this report. Missing: ask; do not propose a metric list.
2. The frozen band set: its identifier, who froze it, the horizon it covers, and low, mid and high for each metric and period. Missing: record `band: [GAP]` and stop before step 3. Never fill a band from a published source, a LEX example or another launch.
3. The actuals for the period, with the feed owner for each. Missing: record `actual: [GAP]`; do not estimate.
4. The open signals (rule_id and owner) from the signal log, if one exists. Missing: proceed; the report says "no signal log supplied".
5. Which metrics are safety metrics. Those get a pharmacovigilance pointer row and are not compared.
6. The trajectory card or last report, if one exists. Missing: proceed.

Don't: never assume a band, a threshold or a horizon. Never merge bands from two sets. If asked to "set the bands from industry benchmarks", refuse and ask the team.
