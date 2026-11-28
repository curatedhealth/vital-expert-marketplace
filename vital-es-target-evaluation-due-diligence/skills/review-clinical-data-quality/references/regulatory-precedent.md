# Regulatory precedent for the endpoint (how to fill regulatory_precedent)

US: first record `endpoint_type` from the trial documents: "surrogate", "clinical" or GAP [A-R20]. The FDA
Table of Surrogate Endpoints (method-standards M5) lists surrogate endpoints (columns "Surrogate Endpoint",
"Type of Approval Appropriate for", VP-A-053). A clinical endpoint is recorded `surrogate_table_listed` false
with the note "clinical endpoint", whether or not the table was opened in this run. A surrogate endpoint is
looked up in the table that matches adult / pediatric and non-cancer / cancer: record true or false, the row's
"Type of Approval Appropriate for" value and the page date (VP-A-050); if the table was not opened in this
run, record GAP. With `endpoint_type` GAP, `surrogate_table_listed` is GAP too. Say in the row whether the
table was opened in this run [A-R20]; the script checks the clinical-endpoint case.

EU: the register carries the note "[CHECK] no EU surrogate endpoint table located (M12)". The [CHECK] stays
because a negative claim cannot be shown by reading a page. EMA's CHMP confirms whether a methodology is
acceptable "via qualification opinions" (VP-A-240); if a qualification opinion for the endpoint is found, cite
it in `qualification_opinion_ref`; if precedent comes from an individual assessment report, cite it in
`assessment_report_ref`. Either reference replaces the note.

Neither market: the precedent row names the indication and population, because a qualification opinion
assesses acceptability "for a specific context of use" (VP-A-241) and the FDA table is organized by
"Disease or Use" and "Patient Population" (VP-A-053). Reading an acceptance for one indication as acceptance
for another is barred by engineering rule A-ENG11, which follows from those two passages; no source states it in those words.
VP-A-241 is cited only for what a qualification opinion is, never as support for a particular endpoint or indication [A-R13].
