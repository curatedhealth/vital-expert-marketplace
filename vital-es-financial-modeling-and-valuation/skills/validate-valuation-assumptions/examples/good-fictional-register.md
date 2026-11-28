# Good example (FICTIONAL VX-100; fictional, not a real product)

Inputs: evals/fixtures/good-assumptions-input.json (six assumptions, benchmark cumulative probability 0.123, analog high 900 USD m, exclusivity end 2036, rate documentation).

**Answer first**
- Checks: the mid cumulative probability 0.136 is above the benchmark 0.123 and is flagged (FV-01); peak net revenue 640 is within the analog range up to 900; the launch-year item has no register pointer and is a gap [scripts/assumptions.py on the fixture].
- No statement that the valuation is validated; a named reviewer decides. Adopted valuation: HUMAN ONLY. Status: UNSIGNED.

Each flag names its consequence and the owner who could resolve it.

## Fact patterns and the passages they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| a probability above the benchmark is flagged | benchmark success rates | VP-B-001, VP-B-004 |
| peak revenue set against the analog high | forecasts of sales have run high | VP-H-001 |
| the rate needs method and evidence | IVS 103 | VP-V-030, VP-V-031 |
| risk declared in the rate and in the cash flows is flagged | rate and probability are separated | VP-V-003, VP-V-005 |
