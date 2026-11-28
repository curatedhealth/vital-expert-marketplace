# Patterns: analyze-financial-statements-and-tax

Teaching shapes only. Live answers use the documents the team supplies.

## Failure shapes to refuse
- An accounting, tax, quality-of-earnings or net-debt opinion written by the agent
- Going-concern language paraphrased or summarized instead of quoted from the filing
- A runway with no burn basis, or a single rounded figure ("runway is about two years")
- A deal recommendation or a value for the company or asset
- An undated item placed at the first month end (or any assumed date) as a "bound" scenario [E-R12]
- A percentage burn step with no source for the step [E-R13]
- A hedged own view with no passage or input (words such as "probably" or "would not normally") [E-R14]
- A question sent to "tax specialist (to be named)" when the intake named a specialist [E-R15]
- An "at risk" figure whose arithmetic cannot be traced to two named scenario rows [E-R22]
- See failure-modes.md

## Good shape
- Register rows complete with sources or explicit `[GAP]`/`[CHECK]`
- Scripts run offline before human review
- Covenants and financing obligations read from the filed agreements
- Options with effort, risk and who decides, all with recommended false; a ranking-stability line
- Opinions reserved for named people

## Poor shapes (examples/)
See `examples/`: good-* and poor-* pairs. Poor examples show what the validator rejects and are used for reviewer training.

## Method anchors
Pull rule text from [`method-standards.md`](method-standards.md); do not restate unverified statute here.
