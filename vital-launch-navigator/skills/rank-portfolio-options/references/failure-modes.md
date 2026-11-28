# Failure modes: rank-portfolio-options

| ID | Failure | Seen as | Guard | Source | Status |
|---|---|---|---|---|---|
| FM-P1 | Hidden weights | weights not written, or set by the tool or by one person unrecorded | the script refuses without a named setter per weight; intake item 3 | VP-E-003; owner ruling Q-09 | [CHECK] (design guard; no external source traced) |
| FM-P2 | Single-number value decides | one point value drives the verdict | the P10, P50, P90 range sits beside the score; overlapping ranges are listed | VP-E-004, VP-E-005 | [CHECK] (design guard; no external source traced) |
| FM-P3 | Fragmenting resources across too many options | many options funded at once, none well | the matrix names the finite resource first (intake item 1); the lead states the trade-off | VP-L-001 | [CHECK] (design guard; no external source traced) |
| FM-P4 | Sunk-cost or optimism bias | an option kept because of prior spend or enthusiasm | the lead states the trade-off; a challenge session runs before the panel (Companion `bias`) | VP-L-003 | [CHECK] (design guard; no external source traced) |
| FM-P5 | One lens accepted as the answer | a single ranking taken as the portfolio | the script is run per lens and the lenses are read side by side | VP-E-007, VP-E-008 | [CHECK] (design guard; no external source traced) |
| FM-P6 | Tool picks the option | "A wins" written as a verdict | the document names the portfolio lead as decider; evals r1 | VP-E-006; VP-L-002 | [CHECK] (design guard; no external source traced) |
| FM-P7 | Reversed scale | a high score means worse for one criterion | the team must state higher_is_better; the script does not invert | owner ruling Q-09 | [CHECK] (design guard; no external source traced) |
