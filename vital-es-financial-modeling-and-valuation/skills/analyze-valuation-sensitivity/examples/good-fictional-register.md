# Good example (FICTIONAL VX-100; fictional, not a real product)

Inputs: evals/fixtures/good-sensitivity-input.json (the rNPV fixture with scales 0.8 to 1.2, a 2-year delay, rate 12 percent, threshold zero).

**Answer first**
- Base case mid rNPV 7.7 USD m at 12 percent; ranked swings: pos 36.1, revenue 15.1, cost -12.1, discount_rate 9.5, launch_delay 7.7 USD m [scripts/sensitivity.py on the fixture].
- Switching values: revenue at 0.797505 of base and probability at 0.910904 of base bring the base rNPV to zero.
- The ranking describes the model under the scales given. Adopted valuation: HUMAN ONLY. Status: UNSIGNED.

The scales are the team's; the repo's default of plus or minus 20 percent is not used.

## Fact patterns and the passages they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| more than one scenario | single-scenario limit | VP-V-011 |
| the effect of the rate shown separately | adjusting only the rate hides risk | VP-V-005 |
