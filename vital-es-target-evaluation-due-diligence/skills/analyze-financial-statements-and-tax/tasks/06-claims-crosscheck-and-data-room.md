Input:    the seller's financial claims; the filings; the data-room index (intake items 2 and 9)
Atom:     compare-against-criteria (state set: consistent / inconsistent / not found in filings)
Tool:     none
Template: templates/financial-register.md (section "Seller claims cross-checked")
Output:   claims_crosscheck rows: claim, filing reference, result, question for every inconsistency, source; a list of exhibits referenced in the filings but absent from the data room
Check:    "consistent" cites the passage; "inconsistent" names the filed figure, statement or runway row that contradicts the claim [E-R18]; "not found in filings" only when nothing in the filings speaks to the claim, with the sections searched; the company's filed sufficiency statements get rows too, compared by date with the named runway row [E-R27]. Rule: a seller statement is a claim, not a source; whether an inconsistency is a misstatement is a human judgement
Human:    the named accountant (tax specialist for tax flags, counsel for license obligations) reviews the output
Rule ids: E-R18 (a seller figure not found in filings is figure_status [CHECK] with a request for the filing, the period and the page, and is never used as a figure, basis or input), E-R22 (a reconciliation of a claim to a scenario names the scenario row), E-R27 (filed sufficiency statements cross-checked), E-ENG8 (result labels), E-GOV4 (the accountant decides whether an inconsistency is a misstatement)
