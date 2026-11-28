# Failure modes: build-value-driver-tree

| ID | Failure | Seen as | Guard | Status |
|---|---|---|---|---|
| FM-V1 | Drivers not quantified, so prioritization becomes political | leaves with no unit impact | script lists `impact: [GAP]`; no estimate is supplied | [CHECK] (design guard; no external source traced) |
| FM-V2 | Orphaned KPIs not tied to a node | a KPI with no leaf | task 05 traceability list | [CHECK] (design guard; no external source traced) |
| FM-V3 | A single number used as the tree's answer | no range on a figure | script refuses a tree with no team-set low and high | [CHECK] (design guard; no external source traced) |
| FM-V4 | Priority scored with an undefined scale | a score column appears | script refuses priority or score fields; VPANES is undefined in the LEX pages [GAP] | [CHECK] (design guard; no external source traced) |
| FM-V5 | LEX dollar figures copied as inputs | numbers from the TYK2 illustration | intake forbids; examples are fictional | [CHECK] (design guard; no external source traced) |
| FM-V6 | Branch totals read as independent | additive sum of overlapping leaves | output note; finance owner confirms additivity | [CHECK] (design guard; no external source traced) |
