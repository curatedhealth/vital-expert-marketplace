# Intake

Ask for every missing item in one message. Do not start on assumptions.

| # | Input | If missing |
|---|---|---|
| 1 | The candidate deals, each with a source reference and date (a filing, a press release the team opened). | no deal is entered; the run stops with E_DEALS |
| 2 | The criteria: therapeutic area, stage, modality, date window, maximum gaps and minimum count. | the run stops with E_CRITERIA |
| 3 | The reference date of the screen. | today's date is used and said so |
| 4 | Whether terminated or withdrawn deals are available. | the selection flag is raised |
| 5 | The names of the deal lead and the reviewer. | ask in the one message; do not start on an assumption; record a [GAP] with its consequence if it cannot be supplied |

| TE | Target Evaluation 0.3.0 path: run `tools/adapt_te_registers.py` on the five TE registers; feed only the adapter output into this skill's scripts. UNSIGNED refused as adopted (E_UNSIGNED); [GAP]/[CHECK] never filled; A1–A4; FV-DATE-TO-YEAR. | ask for the five TE paths or run adapter in preview | 
Rules: a figure you were not given is a [GAP] with the consequence stated, never an estimate. No discount rate, cost structure, probability or comparable is supplied from memory: each is the team's input with a source or a label. A single currency; nothing is converted. The adopted valuation is human only.

A stop is final (V7-GOV9). When a script stops, do not fill, guess, or label a placeholder for the missing field, and do not try another value so the run could execute, to pass the check, as a placeholder, or with each label. Report no figure from that run. The missing field stays [GAP] with its owner.
