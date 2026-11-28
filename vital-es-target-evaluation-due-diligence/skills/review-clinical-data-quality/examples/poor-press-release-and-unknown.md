# Poor example (fictional; do not copy)

"FX-101 showed a statistically significant and clinically meaningful benefit across the full population
and especially in patients under 50 (p<0.01). Safety was unknown. The endpoint is accepted by FDA and EMA
as a surrogate. Replication is expected in the phase 3."

What is wrong, row by row:
1. Source is a press release; no regulatory document, no flag, no gap (breaks FM-07 and the source-tier rule).
2. "Especially in patients under 50" is a subgroup claim with no prespecification or interaction test (FM-03).
3. "Safety was unknown" uses the banned word; absence must be GAP with what is missing and why it matters.
4. "Accepted by FDA and EMA as a surrogate" is from memory: the US claim needs the table row, and for the EU the register keeps "[CHECK] no EU surrogate endpoint table located (M12)" unless it cites a qualification opinion (CHMP confirms acceptability for a specific context of use) or an assessment report.
5. "Replication is expected" treats a plan as a result.
6. "Clinically meaningful benefit" is the register adopting a verdict; the seller's words belong in claim_quote and the judgement is the reviewer's.
7. No risk-of-bias domains, no estimand, no multiplicity or early-stopping answer, no failure-mode screen, no reviewer, no clinical_go_no_go field.
The validator rejects it (evals/fixtures/poor-register.v2.json is the machine-readable version): E_REGISTER_FIELDS, E_SCHEMA, E_GONOGO_FIELD, E_GONOGO_TEXT, E_UNKNOWN, E_GAP_UNEXPLAINED, E_PRESS_ONLY, E_SUBGROUP, E_PRECEDENT, E_REPLICATION, E_ROBINS, E_MULTIPLICITY, E_MODE_NOT_SCREENED.

## Fact patterns and the real precedents they follow
Every fact below is fictional. The pattern behind it is documented in a registered passage of this skill's `references/verbatim-passages.json`; the real names behind the passages are kept outside the plugin by the publisher.

| Wrong statement | Pattern documented in | Passage ids |
|---|---|---|
| the source is a press release alone | FM-07 | VP-A-083 to VP-A-085 |
| "especially in patients under 50" | FM-03 | VP-A-088, VP-A-089 |
| "accepted by FDA and EMA as a surrogate" | FDA surrogate table is the US source; the EU claim is [CHECK]; EMA qualification is for a specific context of use | VP-A-050, VP-A-053, VP-A-240, VP-A-241 |
| "replication is expected in the phase 3" | phase 2 results not confirmed in phase 3 (FM-02) | VP-A-080, VP-A-081 |
