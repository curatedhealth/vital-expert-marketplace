# Good example (FICTIONAL VX-100; fictional, not a real product)

Inputs: evals/fixtures/good-dcf-input.json (three revenue scenarios 2028 to 2031, cost structures, rates 10, 12 and 14 percent labelled HUMAN CHOICE, terminal annual change -50 percent with a source reference).

**Answer first**
- Unrisked present values range from 57.8 to 407.9 USD m across three scenarios and three rates; at 12 percent the mid scenario gives 206.6 USD m [scripts/dcf.py on the fixture].
- The terminal value carries 20.1 percent of the mid-scenario value at 12 percent; no threshold is applied (FV-TERMINAL-SHARE is [CHECK]).
- No probability of success is applied: this is the unrisked table; see calculate-risk-adjusted-npv. Adopted valuation: HUMAN ONLY. Status: UNSIGNED.

Net revenue comes from the revenue register rows cited in the inputs; the rate is a range the deal team supplied and documents; nothing is chosen for the team.

## Fact patterns and the passages they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| present values for three rates, each a range with the rate labelled a human choice | the rate must be documented and is the valuer's to evidence | VP-V-030, VP-V-031 |
| sales grow, peak and decline | the shape of product sales over the product's life | VP-V-009 |
| cash flows end at patent expiry or peak sales unless a terminal value is supplied | post-market cash flows run to expiry or peak sales | VP-V-010 |
| the terminal value is discounted with the same rate | IVS terminal value | VP-V-033 |
| the revenue series is read from the revenue register | published forecasts have run high; the register shows ranges, not a point | VP-H-001 |
