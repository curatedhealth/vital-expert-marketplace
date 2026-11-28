# Method standards: plan-launch-budget-and-capacity

Evidence class: V = asserted by a document; H = design proposal; O = owner ruling. External passages are in verbatim-passages.json (VP-E-NNN); LEX passages are class V (VP-L-NNN) and never verified as external method. Anything stated as a rule below without a registered passage is [CHECK].

| ID | Standard | Class | Status | Passage |
|---|---|---|---|---|
| BC-1 | Stage investment to milestones so spend does not run far in front of market readiness. | V (IQVIA blog, vendor) | VERIFIED (read in the original; vendor-authored blog, no outcome data) | VP-E-001 |
| BC-2 | Cutting funding at the 12-month mark on outdated performance expectations can be fatal. | V (IQVIA blog, vendor) | VERIFIED (read in the original; vendor-authored, no quantified evidence) | VP-E-002 |
| BC-3 | Only 13% rated launch team resourcing "Exceptional" in one survey. | V (PMLive column, vendor survey) | VERIFIED (read in the original; sample size not stated, so not a benchmark) | VP-E-003 |
| BC-4 | A launch team includes members with prior launch experience. | V (L.E.K. Executive Insights, 2019) | VERIFIED (read in the original PDF; the paper's title and its text name the five levers differently, noted) | VP-E-004 |
| BC-5 | Shift substantial resources from in-line brands to finance the launch. | V (McKinsey papers, research notes RO-S1, RO-S2) | UNVERIFIED (both McKinsey downloads failed on 8 November 2026; not read) | none |
| BC-6 | Resource benchmarks per function and a training figure per launch. | V (RO-S2) | UNVERIFIED (not read) | none |
| BC-7 | Capacity share 60/30/10 by opportunity band. | V (LEX, unsourced) | UNVERIFIED (LEX document, class V; not adopted) | VP-L-001 |
| BC-8 | Lead-time constraints (contracts, review cycles, second source, dossier preparation, hiring and training) are inventoried by function owners. | V (LEX examples) | UNVERIFIED (LEX document, class V; values are examples) | VP-L-002, VP-L-003 |
| BC-9 | A budget-variance signal feeds performance monitoring. | V (LEX example rule) | UNVERIFIED (LEX document, class V; rule definitions conflict across LEX pages) | VP-L-004 |
| BC-10 | A resource allocation model exists in LEX companion documentation. | V (LEX) | [CHECK] ([GAP]: the model is not in the notes; a source is needed from the LEX authors) | VP-L-005 |
| BC-11 | Agents draft and total only; no verified source supports AI budget allocation or capacity planning. | H (research gap, RO §3f) | [CHECK] | none |
| BC-12 | The team sets every amount, capacity and unit; the scripts refuse without them. | O (ruling Q-09) | UNVERIFIED (owner ruling, no external source) | none |
| BC-13 | Field force sizing, territory design and MSL deployment are excluded. | O (ruling 8e) | UNVERIFIED (owner ruling, no external source) | none |

Navigator tool facts (read from the tool code, not tested live): `sequence_check` needs `{id, depends_on, capacity}` per step, stores nothing if any capacity is missing, and never ranks. `delegation_place` accepts people_only, agent_with_review or agent, requires an oversight owner and a review question, and requires a reason and a named person for regulated work given to an agent.
