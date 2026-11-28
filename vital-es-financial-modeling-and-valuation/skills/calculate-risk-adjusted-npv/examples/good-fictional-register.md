# Good example (FICTIONAL VX-100; fictional, not a real product)

Inputs: evals/fixtures/good-rnpv-input.json (three development stages, probabilities and costs with source references, three revenue scenarios, rates 10, 12 and 14 percent labelled HUMAN CHOICE).

**Answer first**
- rNPV ranges from -21.9 to 97.4 USD m over three scenarios and three rates; at 12 percent the mid scenario gives 7.7 USD m against an unrisked 206.9 USD m [scripts/rnpv.py on the fixture].
- Cumulative probability of success: low 0.0640, mid 0.1357, high 0.2282; each stage probability carries its source; the final probability is a person's to set.
- The rate is the team's range; no default exists; the probability is applied once. Adopted valuation: HUMAN ONLY. Status: UNSIGNED.

The cascade is shown stage by stage so the reader can see which probability moves the result most; sensitivity is the next skill's job (analyze-valuation-sensitivity).

## Fact patterns and the passages they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| rNPV as a probability-weighted refinement of DCF | the rNPV definition | VP-V-002 |
| probabilities applied at each milestone | success probabilities at each clinical and regulatory milestone | VP-V-001 |
| the rate does not carry the drug's own risk | separation of cost of capital and probability | VP-V-003, VP-V-004 |
| an above-benchmark probability needs a reason | success-rate benchmarks | VP-B-001, VP-B-004 |
| the rate range is documented | IVS rate documentation | VP-V-030 |
