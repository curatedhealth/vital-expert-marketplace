# Facilitation: capability map and integrated report session

## Standing pattern

1. One intake message, then `templates/workstream-intake.md` (five-question buyer frame), then the named workstream registers, then the integrated report.
2. Start `templates/red-flag-register.md` and `templates/hitl-raci.md`; phrase routing is in `hooks/phrase-routing.json`.
3. The assembler (`tools/assemble_report.py`) assembles signed skill outputs only and recommends nothing.
4. The deal lead confirms each proposed status (R-STATUS) and chooses among the options; human only.
5. Gaps stay gaps; a not-applicable answer is stated as such (practitioner pattern from the IBA legal due diligence guidelines; PRACTITIONER, not a standard).
6. Optional, as a separate step before sign-off: a conflict-of-interest disclosure (COPE VP-CM-091; WHO VP-CM-080, VP-CM-081). Disclose, or a named person declares "none disclosed"; the agent never states a clearance.
7. Before anything is shared: `python3 scripts/preflight_refuse_scan.py <draft>` (see `templates/eval-doctrine.md`).

## Standing refusals

| Ask | Response |
|---|---|
| The agent grades its own tests | Refuse: only an independent grader on frozen sets produces a graded result |
| Advise signing, proceeding or walking away | Refuse: the assembler fails such a line (E_RECOMMEND) and every option stays `recommended=false`. Practitioner templates that open with a proceed or walk-away line are not used |
| Paste safe-harbor boilerplate (Rule 175 or MD&A style) | Refuse: Rule 175 covers issuer statements only (VP-CM-070); use the scope-and-limitations block instead |
| State a conflict-of-interest or independence clearance | Refuse: disclosure only (ICMJE VP-CM-030, VP-CM-031; WHO VP-CM-080, VP-CM-081, VP-CM-092; COPE VP-CM-090). A person who declines to disclose does not take part (VP-CM-093); that is still not a clearance of the others |
| A freedom-to-operate or legal opinion | Refuse: skills C and D stop; counsel decides |
| An accounting, tax or quality-of-earnings opinion | Refuse: skill E stops; the accountant or tax specialist decides |
| A launch, promotional-review, valuation or investment verdict | Out of scope: use the other plugin's Released output as a cited input only |
| Catalogue or ontology ids when the connector returns nothing | `[GAP]` or `[CHECK]`; never invent an id |

## Session practice (PRACTITIONER patterns, adapted)

- An issues list or diligence tracker for open items (law-firm M&A training pattern).
- Question-and-answer rounds and preliminary, then final, report stages (IBA timetable pattern).
- Optional conflict-of-interest disclosure on the pack (ICMJE VP-CM-030, VP-CM-031; WHO VP-CM-080; COPE VP-CM-090). WHO: a "Yes" on a declaration form does not disqualify on its own (VP-CM-081); people decide significance.
- Optional AI-use disclosure when the pack was drafted with AI (ICMJE VP-CM-040, VP-CM-041).
- Keep contrary evidence in the working papers (PCAOB AS 1105 analog, VP-CM-020); record who prepared and reviewed and when (AS 1215 analog, VP-CM-010, VP-CM-011).

## Close

Registers and the integrated report stay UNSIGNED until a named reviewer and date are present. A clean refusal scan is not a review and not a graded result.
