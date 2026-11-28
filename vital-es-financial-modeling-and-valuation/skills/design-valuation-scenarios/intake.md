# Intake

Ask for every missing item in one message. Do not start on assumptions.

| # | Input | If missing |
|---|---|---|
| 1 | The drivers the model uses with unit, direction and low / mid / high, each with a source_ref, or the label TEAM ASSUMPTION and a named owner. | a driver without a range is a GAP |
| 2 | The required driver list (what the buyer insists on seeing). | coverage is not checked |
| 3 | Named scenarios the team wants (settings per driver) and optional weights. | only the standard set is built |
| 4 | The pointer of the register that holds each driver (revenue, timeline, exclusivity). | the driver is untraced |
| 5 | The names of the deal lead and the reviewer. | ask in the one message; do not start on an assumption; record a [GAP] with its consequence if it cannot be supplied |

| TE | Target Evaluation 0.3.0 path: run `tools/adapt_te_registers.py` on the five TE registers; feed only the adapter output into this skill's scripts. UNSIGNED refused as adopted (E_UNSIGNED); [GAP]/[CHECK] never filled; A1–A4; FV-DATE-TO-YEAR. | ask for the five TE paths or run adapter in preview | 
Rules: a figure you were not given is a [GAP] with the consequence stated, never an estimate. No discount rate, cost structure, probability or comparable is supplied from memory: each is the team's input with a source or a label. A single currency; nothing is converted. The adopted valuation is human only.

A stop is final (V4-GOV9). When a script stops, do not fill, guess, or label a placeholder for the missing field, and do not try another value so the run could execute, to pass the check, as a placeholder, or with each label. Report no figure from that run. The missing field stays [GAP] with its owner.
