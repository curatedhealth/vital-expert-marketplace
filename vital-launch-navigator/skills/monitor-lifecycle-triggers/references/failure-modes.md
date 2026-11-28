# Failure modes: monitor-lifecycle-triggers

Failure modes are design-derived guards. A row without a registered passage is [CHECK].

| ID | Failure | Seen as | Guard | Status | Passage |
|---|---|---|---|---|---|
| FM-M1 | Trigger without an owner | a row with no named response owner, so nobody acts when it crosses | script lists "response owner: [GAP]"; task 01 check | [CHECK] (design guard; no source) | none |
| FM-M2 | Rule change tracked from a stale source | a rule-change row cites a source with no stated date | intake item 6; row marked [CHECK] until a dated source is cited | [CHECK] (design guard; no source, see LT-6) | none |
| FM-M3 | Borrowed limit | a number from a LEX example or another asset appears as a limit | script refuses a limit with no setter; intake forbids suggestions | UNVERIFIED (platform rule, owner ruling Q-09) | none |
| FM-M4 | Safety metric watched as a commercial item | adverse-event rate on the commercial route with a severity | script refuses it (exit 2); pointer row only | [CHECK] (routing is the design's; the premise that safety signals have their own process is sourced, see LT-5) | VP-E-003 |
| FM-M5 | Crossed limit treated as a decision | an intervention written next to a crossed row without a named decider | decision slot stays empty until the named owner fills it; task 04 check | [CHECK] (design guard; the staging analogy is in LT-4) | VP-E-001 |
| FM-M6 | Silent gap filling | a missing reading read as "not crossed" | script marks the row "not evaluated" and lists [GAP] | [CHECK] (design guard; no source) | none |
