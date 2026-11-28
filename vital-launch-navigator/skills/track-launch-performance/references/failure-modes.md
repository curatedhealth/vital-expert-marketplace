# Failure modes: track-launch-performance

Failure modes are design-derived guards. A row without a registered passage is [CHECK].

| ID | Failure | Seen as | Guard | Status | Passage |
|---|---|---|---|---|---|
| FM-P1 | Report without a decision | a performance report that ends at the numbers | template requires a "Decisions needed" section; task 05 check | [CHECK] (design guard; no source) | none |
| FM-P2 | Horizon too short | success judged on a window shorter than the horizon the band set states | the band set states its horizon; the report repeats it | [CHECK] (design guard; one vendor argues for a 36-month window, see TP-2) | VP-E-006, VP-E-007 |
| FM-P3 | Pooled or borrowed bands | bands from two sets, or a published band copied in | script refuses mixed band sets and any band without a frozen setter | [CHECK] (design guard; sources do define bands differently, see TP-3) | VP-E-001, VP-E-003, VP-E-004 |
| FM-P4 | Position read as verdict | "outside band" written as "failing" | task 03 check; classification belongs to classify-launch-trajectory | [CHECK] (design guard; no source) | none |
| FM-P5 | Silent gap filling | a missing actual replaced with an estimate or last period | script lists [GAP] and compares nothing | [CHECK] (design guard; no source) | none |
| FM-P6 | Safety metric compared as a commercial KPI | adverse-event counts shown against a band | script refuses it (exit 2); pointer row only | [CHECK] (design guard, see TP-6) | VP-E-009 |
