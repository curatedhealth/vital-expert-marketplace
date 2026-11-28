# Method standards: define-signal-rules

Evidence class: E = external, opened in the original (see source-register.md); V = LEX page, class V, an example only; H = design proposal; R = owner ruling or platform rule.

| ID | Standard | Class | Passage | Status |
|---|---|---|---|---|
| SR-1 | Published run-rule forms: one point beyond three sigma; two of three beyond two sigma on one side; four of five beyond one sigma on one side; eight on one side of the center line. | E (NIST handbook) | VP-E-001, VP-E-002, VP-E-003, VP-E-004 | VERIFIED (the original is the NIST/SEMATECH handbook, replacing the Wikipedia summary used in the design package) |
| SR-2 | The standard single-point rule gives a false alarm about every 371 points on average; adding the four extra rules brings it to about once in 91.75 points. | E | VP-E-005, VP-E-006 | CORRECTED (the design package said about once in 370; the original says 371) |
| SR-3 | The user decides whether the extra false-alarm cost is worth paying. | E | VP-E-007 | VERIFIED |
| SR-4 | Change control limits only for a valid, compelling reason; limits from little data can behave differently from what is assumed. | E | VP-E-008, VP-E-009 | VERIFIED |
| SR-5 | Staged signal process: detection, validation, confirmation, analysis and prioritisation, assessment and recommendation for action. | E (EMA GVP IX) | VP-E-010, VP-E-011 | VERIFIED (the guideline describes pharmacovigilance; used here as an analogy only) |
| SR-6 | Safety signals belong to the pharmacovigilance signal management process, not to commercial rules. | E + R | VP-E-012, VP-L-005 | VERIFIED for the scope statement; the "no commercial severity" wording is a platform rule (owner ruling, 7 November 2026) |
| SR-7 | Root-cause attribution can change with full-history analysis (13% became almost 40% in one vendor data set). | E (vendor) | VP-E-013, VP-E-014 | VERIFIED (read in a Wayback copy of the original page; direct fetch returned 404) |
| SR-8 | Run rules applied to pharma launch indicators. | H | none | [CHECK] and a gap: no published launch source found; the design package's own suggestion; a source needed: a peer-reviewed or regulatory use of control charts on commercial series |
| SR-9 | Benchmark-based triggers from an IQVIA 360-degree review (PL-S5). | E | none | UNVERIFIED (not used as a rule source in this skill) |
| SR-10 | Pre-agreed responses reduce delay (KPMG "Course Correction Playbook"; ZS action per KPI). | E | none | [CHECK] the KPMG paper only names the playbook; no quote supports a rule |
| SR-11 | Rules have defined thresholds, severities and response owners. | V | VP-L-003 | [CHECK] LEX assertion, no external source |
| SR-12 | Event rules (competitor approval, legislation change) need no series. | V | VP-L-002 | [CHECK] LEX example |
| SR-13 | Limits, windows and severities are set by the team; no defaults. | R | none | UNVERIFIED (owner ruling Q-09, no external source) |
| SR-14 | Triage wording (watch, act, escalate) with team-set response times; LEX uses a 48-hour review as an example. | V | VP-L-004 | [CHECK] LEX example |
