# Poor example: a [CHECK] or [GAP] value used to state a date (fictional asset FX-990; not a real product)

**What the poor output said**
- "The paragraph IV notice was received between the fourth and fifth anniversaries of approval (2023-06-02 to 2024-06-02)." The four-year date comes from rule US-NCE1-4Y, which is disabled ([CHECK]). Stating it, even as context, fills the [CHECK].
- "Statutory ceiling (not an estimate): no later than 2036-02-17." The ceiling was counted from an expiry whose patent term adjustment is a [GAP]; any adjustment moves the five-year cap later, so the date is not a ceiling. It also carries no rule id.
- "Orphan designation would add to the 12-year period." 42 U.S.C. 262(m)(2) adds six months to the 4-year and 12-year periods, and to the 7-year orphan period of a biological product designated for a rare disease or condition (VP-C-033); it says nothing that makes an orphan designation extend the 12-year period.
- "The FTO opinion has been requested from counsel." The inputs did not say so.

**What the register says instead**
- "US-NCE1-4Y is disabled ([CHECK]); the four-year window and any stay extension tied to it are not stated [C-R11]. Counsel confirms the timing of the notice against 355(j)(5)(F)(ii) (VP-C-189)."
- "P1 pta_days [GAP]: the extension is CONDITIONAL; no extended date, ceiling or outer limit is stated until the adjustment is known [C-R8, C-R11]."
- "Pediatric studies accepted would add six months to the 12-year and 4-year periods (US-BIO-PED, VP-C-033) [C-R15]."
- "FTO opinion: HUMAN ONLY; request status [GAP] [C-R14]."

`validate_register.py` rejects the first two forms (E_CHECK_FED, E_GAP_BOUND, E_BOUND_ID); evals/fixtures/poor-register-v3.json carries them.
