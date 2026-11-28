# Connectors (live tools)

| Connector | Use for | Never for | Without it |
|---|---|---|---|
| Ontology Navigator (`vont_` on `vital-ontology-navigator`): catalogue_*, bridge_*, chain_trace, methods_*, decide_* and job tools | ontology context (PH03, CF03, JT, VD); calculations on numbers people entered; building and verifying the draft record; preparing two-signer sign-off | scoring on a person's behalf; releasing scores; signing; choosing | bundled scripts compute on user-entered data; the record is a markdown file |
| Ontology Curator (`vcur_` on `vital-ontology-curator`): curator_evidence_get, curator_evidence_for_driver, curator_find_figures, curator_quote_check | evidence figures with record id, version and grade | inventing a figure when the store is empty; writing or overwriting a catalogue field | [GAP] |
| Decision Companion skills (premortem, bias, daii, widen-options, tradeoff, make-decision, record-dissent, learning-loop) | process steps: framing, decision rights, options, pre-mortem, bias check, dissent, learning loop | naming a winner (it has no sign-off) | the skills carry question lists for the same steps |
| VITAL Verify: qualify_source, check_claim | admitting sources; checking a cited statement against its quoted passage | filling an empty figure; calling a statement true | claims are marked [CHECK] |
| Function connectors (Market Access, Regulatory, Evidence, Commercial suites; due diligence) | data the function owns: reimbursement status, authorisation status, price corridors | producing the function's analysis for it | the function owner hands over a table or file |

Rule: anything needing live data is a connector call; anything offline is a script.
Verified state at build time: the Decision Companion and Ontology Navigator servers returned HTTP 401 and no tool was run; tool fit was read from code only (`readiness_check` stores named factors scored 1 to 10 and computes no index; `sequence_check` needs `{id, depends_on, capacity}` per step and never ranks).
