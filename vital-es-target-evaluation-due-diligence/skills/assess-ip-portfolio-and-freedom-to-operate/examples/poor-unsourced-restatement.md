# Poor example: dates and clocks restated without ids (fictional asset FX-512; not a real product)

The tables of this register carried their rule ids. The free-text sections did not.

**What the poor output said**
- Investor view: "Runway: composition-only runs to 2031-08-02; all patents to 2036-11-06." Neither date carries its rule or input id.
- Ranking stability: "US 2041-03-07 vs 2038-05-21; EU 2041-03-07 vs 2039-08-17 [C-R5]." One skill rule is shared by four dates; no date has its own rule id.
- Gap table: "defines what the 2036-11-11 date protects"; questions: "whether the 60-day windows closed"; heading: "(orphan, reduced to six years)". Each states a date, clock or period with no id.
- "Pediatric six months only on the 262(m)(2) periods." A statute section and a period with no passage or rule id.
- "The three-year period has ended." The inputs gave no as-of date, so whether it has ended cannot be said.
- "Deciding role (governance.md)"; "ENGINEERING RULE label". A file name and a label are not ids.
- "A patent cannot issue before it is filed." A rule-like statement with no id.
- "P2 extension status unknown."

**What the register says instead**
- "Composition only 2031-08-02 [US-PTE-TESTING-HALF, US-PTE-APPROVAL-PHASE-FULL]; all patents 2036-11-06 [input: patents.P2.expiry]; sorted, earliest first [C-R22]."
- "US 2041-03-07 [US-PTE-CAP-14Y] vs 2038-05-21 [US-NCE-5Y]; EU 2041-03-07 [EU-SPC-DURATION] vs 2039-08-17 [EU-ORPHAN-12Y] [C-R5]."
- "Defines what the 2036-11-11 date [EU-SPC-DURATION] protects"; "whether the 60-day windows [US-PTE-DEADLINE-60D] closed"; "Orphan exclusivity, reduced to six years [EU-ORPHAN-6Y, VP-C-081]".
- "Pediatric six months [US-BIO-PED] on the 4-year and 12-year periods (262(m)(2), VP-C-033) [C-R15]."
- "The three-year period ends 2027-03-15 [US-NCI-3Y]; its status is a [GAP]: as_of_date not given [C-R19]."
- "Deciding role: named IP reviewer with the BD head or investment lead [C-GOV2]"; "conventions [C-ENG1]".
- "P1 issue date [CHECK]: before the filing date in the inputs; not used for any date [C-ENG2]."
- "P2 extension: [GAP] (application date and 156(a) inputs not given); its ALTERNATIVE is not computed [C-R4, C-R11]."

The register markdown check [C-ENG6] rejects each poor form (M_DATE_ID, M_CLOCK_ID, M_ASOF, M_FILE_CITE, M_UNKNOWN); the rule-like statement is caught only by review (quality-check D17).
