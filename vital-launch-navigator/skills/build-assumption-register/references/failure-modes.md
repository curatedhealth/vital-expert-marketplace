# Failure modes: build-assumption-register

| ID | Failure | Seen as | Guard | Status |
|---|---|---|---|---|
| FM-R1 | Assumptions stay implicit, so triggers are absent and change comes late | no register, or topics instead of bets | task 01 elicitation; script lists assumptions with no signpost | [CHECK] (design guard; no external source traced) |
| FM-R2 | Trigger not instrumented | signpost with no feed or rule | script flags "not instrumented" | [CHECK] (design guard; no external source traced) |
| FM-R3 | Register too short to matter | count below what the team wanted | script compares to the team-set minimum; the skill supplies none | [CHECK] (design guard; no external source traced) |
| FM-R4 | Threshold copied from a LEX table | a familiar percentage appears | script refuses a threshold with no named setter; intake forbids | [CHECK] (design guard; no external source traced) |
| FM-R5 | Signpost easy to misrepresent | a self-reported claim as the only indicator | method standard AR-3; owner review at task 03 | [CHECK] (design guard; no external source traced) |
| FM-R6 | "Monitored" claimed without a signpost | status set by hand | script flags status monitored with no signpost | [CHECK] (design guard; no external source traced) |
