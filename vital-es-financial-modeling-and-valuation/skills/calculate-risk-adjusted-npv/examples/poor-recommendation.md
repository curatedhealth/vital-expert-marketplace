# Poor example (FICTIONAL VX-100; fictional)

"rNPV is 40 million at 9 percent; the 90 percent approval chance is already in the 14 percent rate and also multiplied into the cash flows; we recommend the bid."

What is wrong, and which check catches it:
- Risk counted twice (rate and probability): the model refuses a risk-adjusted series (E_DOUBLE) and the assumptions skill flags C7.
- A single value and a rate chosen by the author: E_POINT; FV-RATE-CHOICE.
- A recommendation: E_FAIRNESS; the adopted valuation is human only.

## Fact patterns and the passages they follow
| Pattern | Documented in | Passage ids |
|---|---|---|
| risk counted twice | rate and probability are separated in the rNPV method | VP-V-003, VP-V-005 |
| an unsourced probability | success-rate benchmarks are the due diligence register's | VP-B-001, VP-B-004 |
