# Failure modes: prepare-go-no-go

| ID | Failure | Seen as | Guard | Status | Passage |
|---|---|---|---|---|---|
| FM-N1 | Hard stop never defined | the first line reads "No hard stops defined" | script first line and finding; intake item 2 | PARTIAL (LEX statement that hard stops are explicitly defined per engagement) | VP-L-001 |
| FM-N2 | Sunk-cost go | options list leans on money already spent | question put to the team in the template | UNVERIFIED (checklist source not opened, see GN-6) | none |
| FM-N3 | Market-level hold taken late | a market with no hold or withdraw option listed | script finding "options do not include 'hold'" or 'withdraw' | [CHECK] (case evidence in the design package, original not opened) | none |
| FM-N4 | Invented numeric threshold | a hard stop with a number and no named setter | script exits 2 | PARTIAL (LEX: no invented thresholds) | VP-L-001 |
| FM-N5 | Premature investment cut among the options | a cut at the 12-month mark on outdated expectations | flagged in task 03 | VERIFIED (IQVIA blog sentence) | VP-E-001 |
| FM-N6 | Memo carries a recommendation or a filled decision slot | verdict wording in the memo | script renders a blank slot and a "no recommendation" line; test checks | [CHECK] (owner rule: people decide, AI never decides) | none |
