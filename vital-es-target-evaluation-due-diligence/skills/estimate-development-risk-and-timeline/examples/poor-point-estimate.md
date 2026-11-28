# Poor example (fictional; do not copy)

"We estimate a 45% chance of approval and 3 years to market, because the data look strong and the team
is experienced. The EU should be similar to the US."

Wrong: no benchmark; a point estimate; adjustments with no reason or reference; EU stated from the US figure
(EU is [GAP]); no sensitivity; no owner for the number. The scripts reject the inputs this would need: E_BENCH,
E_ADJ_REASON, E_ADJ_REF, E_ABOVE_BENCHMARK; validate_estimate.py rejects the text itself (E_SINGLE_POINT for "45% chance" and "3 years to market", E_EU_POS for an EU figure; see evals/fixtures/poor-estimate.json); the output would show UNSIGNED.

## Fact patterns and the real precedents they follow
Every fact below is fictional. The pattern behind it is documented in a registered passage of this skill's `references/verbatim-passages.json`; the real names behind the passages are kept outside the plugin by the publisher.

| Wrong statement | Pattern documented in | Passage ids |
|---|---|---|
| "45% chance of approval" with no benchmark | the benchmark reports probabilities by stratum and phase; an overall approval from phase 1 of the order of 8% | VP-B-001, VP-B-010 |
| "The EU should be similar to the US" | EU counts are opinions among applications with withdrawals, a different denominator from the FDA approval-after-submission figure | VP-B-002, VP-B-032, VP-B-033 |
| "3 years to market" | benchmark durations are 10.5 years from phase 1 on average over successful transitions | VP-B-003 |
