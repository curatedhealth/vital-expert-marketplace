# Failure modes: benchmark-launch-curve

Failure modes are design-derived guards. A row without a registered passage is [CHECK].

| ID | Failure | Seen as | Guard | Status | Passage |
|---|---|---|---|---|---|
| FM-B1 | Censoring bias | later periods averaged over analogs whose series already ended | script names censored analogs per period and shows n analogs; periods under the team minimum are not compared | [CHECK] ([GAP] (no source for the bias claim; see BC-5)) | none |
| FM-B2 | Environment shifted since the analog | an old analog read as if the access environment were unchanged | intake item 5; the team's stated shifts print beside the result | VERIFIED (both vendor texts warn of this; the guard is the design's) | VP-E-008, VP-E-010 |
| FM-B3 | Analog picked by the agent | an analog appears with no named selector or rationale | script refuses without selected_by and a rationale per analog (exit 2) | UNVERIFIED (platform rule, owner ruling Q-09) | none |
| FM-B4 | Cause stated as proven | "the gap is caused by access" | drivers are candidates with evidence class; task 04 check | [CHECK] (design guard; no source) | none |
| FM-B5 | Silent gap filling | a missing period interpolated | script compares only periods present in the actual series and lists [GAP] where analogs are too few | [CHECK] (design guard; no source) | none |
| FM-B6 | Borrowed peak figure | a published percent-of-peak used as a reference value | method standard BC-2; the script computes percent of each analog's own peak only | [CHECK] (design guard; the published figure is now sourced in BC-2, the ban is the design's) | VP-E-002 |
