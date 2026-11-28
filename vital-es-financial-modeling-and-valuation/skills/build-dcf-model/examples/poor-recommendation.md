# Poor example (FICTIONAL VX-100; fictional)

"The DCF says the asset is worth about 400 million at a 9 percent rate, which is a fair price, risk-adjusted by the 12 percent probability; we recommend the bid."

What is wrong, and which check catches it:
- A single value as the value and a rate chosen by the author: E_POINT in the validator, FV-RATE-SUPPLIED.
- A probability applied inside a DCF: E_RISK in the script; it belongs to calculate-risk-adjusted-npv.
- A fairness view and a recommendation: E_FAIRNESS; FV-07; the opinion is an advisor's regulated act.
- No failure-mode screen and no questions: E_FM_UNRESOLVED, E_QUESTIONS.

## Fact patterns and the passages they follow
| Pattern | Documented in | Passage ids |
|---|---|---|
| a rate chosen without documentation | IVS: document the method and evidence | VP-V-030 |
| a fairness view | fairness opinions are an advisor's regulated act | VP-V-040, VP-V-050 |
| a single optimistic number | published forecasts have run high | VP-H-001, VP-H-010 |
