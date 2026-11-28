# Good example (FICTIONAL VX-100; fictional, not a real product)

Inputs: evals/fixtures/good-scenario-input.json (five drivers, a six-item required list, three named scenarios with weights 0.2, 0.5 and 0.3).

**Answer first**
- The low scenario takes peak net revenue 300, probability 0.064, cost 120, rate 0.14 and a 2-year delay; the high scenario takes 980, 0.228, 100, 0.10 and no delay [scripts/scenarios.py on the fixture].
- Coverage gap: terminal_change has no range; the consequence is stated and nothing is filled. Weights sum to 1.0; no expected value is computed.
- Adopted valuation: HUMAN ONLY. Status: UNSIGNED.

The table is a set of inputs for the rNPV model; running it is the previous skill's job.

## Fact patterns and the passages they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| relying on one scenario would limit the assessment | single-scenario limit | VP-V-011 |
| costs and delays need scenarios | scenario simulation of costs | VP-V-012 |
| flexibility is outside an NPV table | real options contrast | VP-V-022 |
