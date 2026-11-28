# Method standards: design-gate-framework

Evidence class: V = asserted by a document; H = design proposal; O = owner ruling. Status tokens: VERIFIED, CORRECTED, PARTIAL, UNVERIFIED, [CHECK], [GAP]. Passages are in verbatim-passages.json (VP-E = external primary source read by curl and extracted locally; VP-L = LEX note text, class V, never external method evidence). Checked 8 November 2026.

| ID | Standard | Class | Status | Passage |
|---|---|---|---|---|
| GF-1 | A gate is a decision point with one named decider, not a review meeting. The decision (go, conditional, hold, escalate) is stated in advance. | V (LEX service specification; design package 03 C0) | PARTIAL. The external support is an abstract only (Cooper 2008: "clearly defined gatekeepers") plus Bain's general single-point-of-accountability role (not gate-specific). The gate-specific wording "decision point with one named decider" is LEX text (class V). "Stated in advance" has no passage: [CHECK]. | VP-E-001, VP-E-003, VP-L-001, VP-L-002 |
| GF-2 | Exit criteria are written as observable outcomes, not activities ("the value tree has finance-agreed driver logic", not "value tree completed"). | H (design package 03 C0) | PARTIAL. LEX only (class V): the LEX framework page contrasts activity and outcome criteria and names the failure "false assurance". No external method source found. The example wording in this row is the project's own, not LEX's. | VP-L-004 |
| GF-3 | Every bar has a named setter. Bars are the team's, not a library's. | V (owner ruling Q-09, 7 November 2026) | UNVERIFIED (owner ruling, no external source) | none |
| GF-4 | Decision authority is explicit per gate; committees advise and one person decides. | V (owner ruling Q-03) | UNVERIFIED (owner ruling, no external source) | none (lineage: VP-E-003; LEX decision-authority mapping VP-L-003) |
| GF-5 | Calendar entries are set by the team against its own milestones; the skill adds none. | H (owner ruling: no dates) | UNVERIFIED (owner ruling, no external source) | none |
| GF-6 | Decision authority is mapped per gate with an escalation protocol. | V (LEX System Layer specification) | PARTIAL. LEX only (class V). | VP-L-003 |
| GF-7 | Gate governance includes scorecards and success criteria, not only a meeting. | V (research id RO-S13) | PARTIAL (abstract only). The Cooper abstract lists "scorecards, success criteria" and "gates with teeth". The full text was not reachable (publisher HTTP 403). | VP-E-001, VP-E-002 |

Gate verdict words (owner ruling Q-01): Pass, Conditional, Hold, Escalate. Other decisions use Proceed, Investigate first, Handle it internally. No external source is claimed for these words.

Not found in any source read: a primary-source statement that exit criteria must be outcomes (GF-2) or that a decision must be stated before the gate meets (GF-1). Needed: a stage-gate or decision-governance text (for example the full Cooper text or a gate-governance standard).
