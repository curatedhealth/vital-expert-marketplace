# Failure modes: design-control-tower

| ID | Failure | Seen as | Guard | Source | Status |
|---|---|---|---|---|---|
| FM-T1 | No escalation path or thresholds in the design | a row with no rule or response | lint flags "no linked rule: [GAP]" | [CHECK] | [CHECK] (design guard; no external source traced) |
| FM-T2 | Averaging hides volatility | monthly cadence on a fast-moving feed | task 03 states the reason for each cadence | VP-E-004 (vendor) | [CHECK] (design guard; no external source traced) |
| FM-T3 | Accountability diluted across clinical and commercial | a row with two owners or none | lint flags a missing owner | VP-E-006 | [CHECK] (design guard; no external source traced) |
| FM-T4 | Field drift from strategy not tracked | no row tied to a signpost | task 01 requires a leaf or signpost | [CHECK] | [CHECK] (design guard; no external source traced) |
| FM-T5 | Safety treated as a commercial KPI | adverse-event row with a severity | lint flags a safety-looking commercial row | VP-E-008 | [CHECK] (design guard; no external source traced) |
| FM-T6 | Dashboard mistaken for the product | list of charts, no decisions | quality bar requires a named response | VP-L-001 | [CHECK] (design guard; no external source traced) |
| FM-T7 | Row count chosen by the agent | a list size with no named setter | script refuses without a team-set limit | R (Q-09) | [CHECK] (design guard; no external source traced) |
