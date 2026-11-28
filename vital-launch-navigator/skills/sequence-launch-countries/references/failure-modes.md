# Failure modes: sequence-launch-countries

| ID | Failure | Seen as | Guard | Source | Status |
|---|---|---|---|---|---|
| FM-C1 | Launch everywhere in the same order | one global order applied to every asset | the every-market option sits beside a defer and a one-market option; the choice is per asset | VP-E-007 | [CHECK] (design guard; no external source traced) |
| FM-C2 | Sequence set without modeling the cascade | order fixed market by market | the script cascades each sequence; the document shows referenced and effective prices | VP-L-001, VP-E-001 | [CHECK] (design guard; no external source traced) |
| FM-C3 | MFN layer omitted | no exposure flag per market | the script refuses without an MFN entry; "unknown" is listed as [GAP] | VP-E-007 | [CHECK] (design guard; no external source traced) |
| FM-C4 | U.S. price set without an ex-U.S. reference check | a home price fixed before baskets are read | baskets and rules arrive from Market Access before any sequence is compared; the LEX revenue-share claim is not quoted (generic source) | VP-L-002 | [CHECK] (design guard; no external source traced) |
| FM-C5 | Hardest HTA body first without cross-reference evidence | submission order set by body difficulty | prompt in task 05; Market Access owns the HTA order | VP-L-003 | [CHECK] (design guard; no external source traced) |
| FM-C6 | Erosion avoided at the cost of patient access | later launches chosen only to protect price | the access timing column and trade-off table sit beside price | VP-E-005 | [CHECK] (design guard; no external source traced) |
| FM-C7 | Vendor figure used as a threshold | "two to three years" used as a rule | labelled vendor source; prompts only | VP-E-009 | [CHECK] (design guard; no external source traced) |
| FM-C8 | Cap assumed | effective price lowered without a stated rule | the Market Access lead states the cap per market; the script refuses without it | owner ruling Q-09 | [CHECK] (design guard; no external source traced) |
