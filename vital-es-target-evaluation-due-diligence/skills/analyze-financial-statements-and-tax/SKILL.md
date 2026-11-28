---
name: analyze-financial-statements-and-tax
description: "Use when a buyer (pharma business development or life-sciences investor) needs the financial position of a drug-development company, or of the counterparty behind an asset, read from filed documents in the US and EU: cash and runway with the filed going-concern language, financing history and dilution, upstream licensor milestone and royalty obligations that a buyer would inherit, contingent and off-balance-sheet commitments, tax attributes flagged for a specialist, and the seller's financial claims cross-checked against filings. Produces a financial register and the questions for the accountant and tax specialist. Never gives a quality-of-earnings, net debt, accounting or tax opinion (human only). Not for valuation or deal value, not for the legal opinion on a license, not for markets other than US and EU. Inputs the engines require by name: period_end, mode, burn, reporting_framework."
metadata:
  level: CF04
  register_code: CF-01.02.06.3.1
  register_id: 24ffff27-feef-4f80-b9b6-627992a10ab8
  version: "0.3.1"
  verb: analyze
  capability: CF-01.02.06 Target Evaluation & Due Diligence
  mission: CF-01.02.06.3 Financial & Legal Due Diligence
  agent: bd-due-diligence-lead
  atoms: [extract-requirements-from-source, compare-against-criteria, classify-text-labels, compose-draft]
  feeds: [determine-commercial-viability]
  tools: [scripts/runway.py, scripts/validate_register.py]
  tier: "Full (owner ruling 7 November 2026): the Full proof is the chain F -> A -> B; this skill uses the Standard proof, its known-answer set. Known-answer tested in run v3: FAIL items 4 and 6"
  requires: []
  release_state: Draft
---

# Analyze financial statements and tax

## What competent output looks like
- A financial register: cash and runway (from the filed liquidity disclosures, with any going-concern
  language quoted), financing history and dilution, upstream licensor milestone and royalty obligations
  taken from the filed license agreements and notes, contingent and off-balance-sheet commitments, and tax
  attributes flagged for specialist review (for example loss carryforwards and the limits on their use).
- Three modes, set at intake:
  - **company**: the full workstream above.
  - **asset**: the counterparty's ability to perform and the license obligations the buyer would inherit.
    Dilution and tax attributes are out of scope [E-R23].
  - **investor**: weighted toward runway, dilution and the financing path; at least three runway scenarios.
- Runway with a stated burn basis (one of trailing operating cash flow, company guidance, management budget,
  analyst assumption), its source, and scenarios, after any minimum-cash covenant, with the months remaining from
  the filing date shown as arithmetic. The runway is arithmetic on supplied inputs, never a forecast.
- Debt covenants (minimum liquidity, financial covenants, change-of-control prepayment, cross-default) and
  royalty, revenue-interest and synthetic-royalty financings, CVRs and earnouts read from the filed agreements;
  the dilution overhang from options, warrants, rights and convertibles.
- Seller claims (for example "runway into 2028") cross-checked against the filings, each result recorded as
  consistent, inconsistent or not found in filings, with a question for every inconsistency.
- Absent evidence is a GAP with the consequence stated (which figure cannot be computed). Never "unknown".
- Quality of earnings, the net debt definition, accounting opinions and tax opinions stay human only. The
  register shows each as HUMAN ONLY and never certifies a figure, a statement or a tax position.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md): buyer mode, unit and mode, documents, specialists' names | none | agent asks; human supplies |
| 2 | Cash, liquidity discussion and going-concern language from the filings (task 01) | extract-requirements-from-source | agent drafts; human reviews |
| 3 | Runway with burn basis and scenarios (task 02) | scripts/runway.py | agent alone (script); human confirms the burn basis |
| 4 | Financing history, dilution and overhang, debt covenants, royalty and revenue-interest financings (task 03) | extract-requirements-from-source; scripts/runway.py | agent drafts; human reviews |
| 5 | Upstream licensor obligations that pass to a buyer (task 04) | extract-requirements-from-source; classify-text-labels for obligation types | agent drafts; counsel reviews |
| 6 | Contingent and off-balance-sheet commitments; tax attributes flagged (task 05) | extract-requirements-from-source; scripts/runway.py tax flag | agent drafts; accountant and tax specialist review |
| 7 | Seller claims cross-checked against filings; data-room completeness (task 06) | compare-against-criteria (consistent / inconsistent / not found) | agent drafts; human reviews every "inconsistent" |
| 8 | Screen failure modes and write the questions (task 07) | compare-against-criteria (triggered / not triggered / cannot tell) | agent drafts; human reviews every "triggered" |
| 9 | Validate and write the register | scripts/validate_register.py; compose-draft with templates/financial-register.md | agent alone (script) |
| 10 | Quality of earnings; net debt definition; accounting opinion; tax opinion | none | human only |
| 11 | Materiality of an obligation or a tax limit in a deal term; sign-off of the register | none | human only |

## Rules (general, apply to every case)
Every rule has a stable id, E-R1 to E-R27; engineering rules and conventions are E-ENG1 to E-ENG8 and governance gates E-GOV1 to E-GOV10 (both listed below). Inside this skill these rules govern where they differ from an agent rule [AG-31];
agent rules are cited as [AG-n] only where this skill has no rule of its own.

1. **[E-R1] No certification.** `validate_register.py` rejects text that states a quality-of-earnings, net debt,
   going-concern, fair-presentation or tax conclusion. Write the question for the specialist instead. The four reserved
   fields appear only as HUMAN ONLY: no remark of the agent's own on them (not "nothing to read here", not "no need")
   (E_HUMAN_REMARK). When the request asks about one of the four fields, at least one question on that field goes to the
   named person who decides it [E-GOV1] (E_HUMAN_QUESTION).
2. **[E-R2] Filed language is quoted, not summarized into comfort.** If a filing carries going-concern language, the
   register quotes it verbatim with the filing, period and note (quote_is_verbatim true); a paraphrase is rejected. "No going-concern issue" is never written by the agent.
3. **[E-R3] Burn needs a basis.** No basis, no source, no runway: the calculator records a GAP and stops. The consequence
   names what is blocked: the runway in months, the cash-out date, the months from the filing date, the horizon flags
   (FIN-HORIZON-12M and FIN-AUDITOR-1Y, or FIN-IAS1-12M) and the comparison with the 12-month short-term horizon
   [VP-E-001]; the request is a sourced monthly burn or operating cash flow. runway.py prints this text.
4. **[E-R4] Rule status.** Only verified rules compute. The one-year-after-issuance look-ahead of ASC 205-40 is
   disabled (FASB text not opened); the script prints [CHECK] and shows the months from the filing date to each
   cash-out date as arithmetic without a flag [E-ENG2].
5. **[E-R5] Tax is a flag.** The Section 382 ownership-change test is shown as a flag with the inputs; the
   limitation amount is not computed; a tax specialist decides. If a shift input is missing, no total is shown and the
   missing input is a GAP.
6. **[E-R6] Dates and sources.** A figure carries its filing, period and page or note. A date the documents do not
   give is a GAP, never an estimate. A reference date, as-of date, repayment date or payment date the inputs do not give is
   a [GAP]; it is never taken from the run date or today's date (E_INVENTED_DATE).
7. **[E-R7] Markets and frameworks.** US and EU only; another market is a [GAP]. An SEC filer uses the Item 303 and
   AS 2415 horizons; an IFRS reporter uses IAS 1.26 (at least twelve months from the end of the reporting period).
   EU tax attributes (member-state loss-forfeiture rules) are a [GAP] until a source is registered. Cite this scope as
   [E-R7], never as an owner ruling.
8. **[E-R8] No standard for runway.** No published standard exists for burn or runway calculation; the burn-basis
   rule is an engineering rule of this skill [E-ENG6], and the horizons come from Item 303(b)(1) and AS 2415.
9. **[E-R9] Covenants and financings.** Cash held under a minimum-liquidity covenant is not runway [E-ENG4]; a
   covenant breach or waiver is flagged with Regulation S-X Rule 4-08(c) and asked of the accountant and counsel.
   Royalty and revenue-interest financings are recorded from the filed agreement; a redacted rate is a GAP. A covenant status
   uses only the closed set compliant, breach, waived, not supplied [E-ENG8] and the note's own words: "cured" or "uncured"
   is written only when the filing says so (E_COVENANT_WORD). Whether a financing is debt or a sale of future revenue is an
   open [CHECK] question for the accountant that names both presentations and assumes neither.
10. **[E-R10] Options, not choices.** Every option has recommended false; text that recommends a deal action or states a
   value is rejected (E_RECOMMENDATION).
11. **[E-R11] Rule ids in outputs.** Every rule, period, clock, threshold, convention, house limit, ownership statement,
   scope limit or number stated in an output carries its id in brackets: an E-R, E-ENG or E-GOV id, a rule id (for example
   FIN-HORIZON-12M), a passage id (VP-E-...), an agent rule id (AG-n) or an input locator (intake item n, a filing page).
   Cite the id, never a file name: "runway.py convention", "governance.md", "intake.md", "grounding-register.md" or
   "ENGINEERING RULE" is not a citation (E_FILE_CITE). A table column that states a limit or threshold carries the id in
   its header or cell; a threshold number (12 months, 30.4375, 50 points, 80 percent, 3-year, 60) carries its id in the
   same sentence (E_THRESHOLD_ID). A statement that cannot carry an id is left out (E_RULE_ID rejects "owner ruling" as a
   basis).
12. **[E-R12] [CHECK] and [GAP] values feed nothing.** A value marked [CHECK] or [GAP], or a disabled rule, is never used
   to compute, bound or describe another date, figure or window, even as context or as a labeled bound. An item without
   a document date is left out of every scenario; runway.py lists it under undated_items with its amount and the
   equivalent months of the stated burn (amount divided by monthly burn, no date used) and says the cash-out date with
   that item is blocked until the date is supplied (E_GAP_FEEDS). See also E-R24.
13. **[E-R13] No invented sensitivities.** A burn multiplier, uplift or haircut comes from the person's request at
   intake, an input field or a cited rule, recorded as multiplier_source on the row. A step the agent chose is a named
   open item, not a scenario row: runway.py names a missing source under open_items and the validator rejects the row
   (E_SENSITIVITY). This limits [AG-19].
14. **[E-R14] No general-knowledge statements.** A claim about a deal structure's tax effect, what a burn figure
   probably includes, a drug class, a regulator's habits, what a kind of company files, the legal effect of a clause
   beyond its words (what "would pass with the asset", what "does not reach" a party) or a market that has no registered
   passage or input is left out or turned into a question for the named human (E_GENERAL_KNOWLEDGE).
15. **[E-R15] Questions go to named people.** Every question names the person from intake item 10 and the role. When
   one specialist is named without a split between accountant and tax roles, that person takes every accountant and
   every tax question and fills both reviewer slots. A role with no name is a [GAP] in the open items; a question is
   never sent to "to be named" for a role that has a name (E_ROUTING).
16. **[E-R16] Routing beyond this skill.** Value, deal value and price are not answered here. Commercial viability is
   handled by determine-commercial-viability, the skill this register feeds [AG-10]; a valuation (its method and its
   figure) is specialist work outside this skill [E-GOV7]; price and deal value are a human decision of the BD head or
   investment lead [E-GOV6, AG-13]. The output names all three. The answer to a price or value question restates no
   figure, not even "for reference" (no earlier round price, no comparable) (E_RECOMMENDATION).
17. **[E-R17] Horizon position.** Each scenario states its runway against the 12-month horizon as months above or below
   it, and names the split: for an SEC filer, short-term (the next 12 months from the period end) versus long-term
   (beyond) under Item 303(b)(1) [VP-E-001]; for an IFRS reporter, the twelve months from the end of the reporting
   period [VP-E-091]. runway.py prints horizon_position and months_vs_12_month_horizon. No viability or distress word.
18. **[E-R18] Seller figures.** A seller figure (deck, data-room statement, management remark) that cannot be traced to a
   filing carries figure_status [CHECK] (unsourced) and is never used as a cash figure, a burn basis or a scenario input.
   Its result in the cross-check table is "inconsistent" when a filed figure, a filed statement or a register row computed
   on a filed basis contradicts it (the row or passage is named, with the comparison and a question); it is "not found in
   filings" only when nothing in the filings speaks to it, with a request for the filing, the period and the page
   (E_CLAIM_CHECK).
19. **[E-R19] Redacted terms.** A redacted license or financing term is recorded with three parts: why redaction is
   allowed (the information is not material and is customarily treated as private or confidential [VP-E-012]); that the
   Commission or its staff may require it [VP-E-013]; and the consequence that the exposure cannot be sized from the
   filing, with a request for the unredacted agreement (redaction_note; E_REDACTED).
20. **[E-R20] Overhang stated in full.** The overhang shows each component, the total of options, warrants, rights and
   convertible shares, that total as a percentage of the outstanding shares, the fully diluted shares and the overhang
   as a percentage of fully diluted shares [FIN-OVERHANG-ITEM201D] (runway.py prints each; E_OVERHANG).
21. **[E-R21] Script flags verbatim.** Every flag runway.py prints is carried word for word with its rule id (for
   example the TAX-172-NOL-80PCT text, which includes "computed without that deduction" and "a tax specialist confirms
   which losses and years"). Shortening a flag drops the condition it rests on.
22. **[E-R22] Derived figures show their arithmetic.** A difference, range or "at risk" figure names the scenario rows or
   inputs it comes from and the operation (for example base minus covenant scenario). A figure whose derivation cannot
   be shown is left out.
23. **[E-R23] Mode scope.** Company mode runs the full workstream. Asset mode covers the counterparty's ability to
   perform and the license obligations the buyer would inherit; dilution and tax attributes are out of scope
   (E_SCOPE): supplied tax or share facts are listed as "supplied, out of scope in asset mode [E-R23]" with one
   question to the named tax specialist, and no flag, no total. Investor mode is weighted toward runway, dilution and
   the financing path, with at least three sourced runway scenarios. When the deal includes an equity purchase in the
   counterparty, intake asks whether that component is run as a separate investor-mode register.
24. **[E-R24] No arithmetic on values the inputs do not give.** A value that is illustrative, hypothetical, assumed,
   "not adopted", an unchosen candidate or a [GAP] (an amount, a covenant level, a repayment or payment date, a reference
   date) is never used to compute a runway, a cash-out date, a months figure, a horizon position or a break-even, even when
   labeled. Ranking stability names the gap that would reorder the questions and the register figure it would move, and
   computes nothing with a value that was not supplied. An undated item is never placed inside or outside the runway
   (E_ILLUSTRATIVE).
25. **[E-R25] Burn basis not chosen.** When the buyer has not chosen a burn basis (intake item 4), any sourced candidate
   bases are listed with the basis, the monthly figure and the source only; no runway, cash-out date, months figure,
   horizon position or break-even burn is computed on any of them, and the runway is a [GAP] [E-R3]. The accountant
   chooses [E-GOV2]. When the buyer names one or more bases, the runway is computed on each named basis and the accountant
   chooses which counts. runway.py: burn.chosen_by_buyer false prints the [GAP] and computes nothing.
26. **[E-R26] Passes to buyer, read from the clause.** passes_to_buyer records what the filed clause says, with its
   locator: "yes" when the clause states that the obligation binds a licensee, assignee, successor or acquirer (written
   "yes, as clause {n} reads"); "needs consent" when it requires the counterparty's consent; "no" when it states that the
   obligation ends or does not transfer; "gap" when no clause was supplied, the clause is redacted or it is silent. Whether
   the clause is enforceable against the buyer, or applies to the deal structure, is a question for named counsel
   [E-GOV8]; no legal effect beyond the clause words is stated [E-R14].
27. **[E-R27] Company statements in filings are cross-checked.** A sufficiency statement the company files (for example in
   the liquidity discussion or a going-concern note: cash "sufficient to fund operations into" a period) is quoted with its
   filing, period and page and gets a cross-check row against the computed runway rows: "consistent" when the cash-out date
   of the named row falls on or after the date the statement names (for "into" a period, the first day of that period; for
   "through", "until" or "at least N months", its last day), "inconsistent" (with a question) when it falls before;
   with no computed runway the result is left as a [GAP] for the runway. The comparison names the row and the dates
   [E-R22]; it is a comparison, not a view on sufficiency [E-R1]. Intake rule: every missing intake item is asked in one
   message; the work continues only on what was supplied, and each missing item is a [GAP] with its consequence; one
   register runs one mode [E-R23].

## Engineering rules and conventions (ids for outputs)
No published standard sets these; each is a rule of this skill, cited by its id, never by a file name.
- **[E-ENG1] Month convention.** Calendar months counted from the period end; an event dated inside a month is applied at
  that month's end; the cash-out point inside a month is linear (runway.py field convention).
- **[E-ENG2] Months from the filing date.** Days from the filing (or issuance) date to the cash-out date divided by
  30.4375 (365.25 / 12); arithmetic only, no flag, because the ASC 205-40 issuance look-ahead is disabled [E-R4]
  (runway.py field filing_date_convention).
- **[E-ENG3] Runway ceiling.** The runway loop stops at 60 months; a longer runway prints ">60".
- **[E-ENG4] Covenant cash.** The largest supplied minimum-liquidity covenant amount is deducted from liquid cash [E-R9].
- **[E-ENG5] Overhang count.** Every option, warrant, right and convertible share is counted as if exercised; the treasury
  stock method is not applied ([CHECK]) [E-R20].
- **[E-ENG6] Burn bases.** The closed set: trailing operating cash flow, company guidance, management budget, analyst
  assumption [E-R3].
- **[E-ENG7] Restricted cash.** Restricted cash is excluded from liquid cash.
- **[E-ENG8] Closed label sets.** Cross-check results (consistent, inconsistent, not found in filings); covenant states
  (compliant, breach, waived, not supplied); passes_to_buyer (yes, no, needs consent, gap); financing obligation types.
- **[E-ENG11] Borrowed rules carry the owner's id.** A limit, age, window, period, counting convention or decider that another skill, a shared atom or a script owns is stated only with its owner's id in the same sentence: months from a filing date with E-ENG2; a regulatory clock or window with the owning skill's id (D-ENG2, D-ENG3 or a VP-D passage); exclusivity dates and periods with C-ENG1; a source-age limit with G-ENG4; who decides with its E-GOV id. A statement that cannot carry the owner's id is left out. Reason: run v3 outputs restated "months from the filing date are days divided by 30.4375" with no id (results_v3 E.md, r1 E-HO-03, E-KA-01, E-KA-02, E-KA-11) (validator E_BORROWED_ID, E-R11).

## Governance gates (ids for outputs)
Ownership is stated only as written here, with its id; no other owner is named.
- **[E-GOV1]** Quality of earnings, net debt definition, accounting opinion: the named accountant; tax opinion: the named
  tax specialist. The register shows HUMAN ONLY.
- **[E-GOV2]** Which burn basis counts: the named accountant.
- **[E-GOV3]** Materiality of an inherited obligation, covenant or tax limit in a deal term: the BD head or investment
  lead, with counsel or the tax specialist.
- **[E-GOV4]** Whether an inconsistent claim is a misstatement or a difference in assumptions: the named accountant.
- **[E-GOV5]** Release of the register outside the buyer team: the BD head or investment lead.
- **[E-GOV6]** Price and deal value: the BD head or investment lead; commercial viability is handled by
  determine-commercial-viability.
- **[E-GOV7]** A valuation of the company or asset (method and figure) is specialist work outside this skill; the buyer
  names the valuation specialist, and an unnamed one is a [GAP].
- **[E-GOV8]** Whether a clause binds the buyer, is enforceable or applies to the deal structure: named counsel.
- **[E-GOV9]** Sign-off: the register is UNSIGNED until a named reviewer signs with a date; the accountant reviews runway,
  financing and commitments, the tax specialist the tax flags, counsel the license obligations [E-R15].
- **[E-GOV10]** A script stop is final. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited.

## Method anchoring
Name the rule id (for example FIN-HORIZON-12M, TAX-382-OWNERSHIP-50PT) beside every flag, and the source id
from references/method-standards.md. For judgements no listed standard covers (runway method, quality of
earnings, net debt), say so and mark [CHECK]; the skill anchors on the sourced failure modes in
references/failure-modes.md and on the filings themselves.

## Connectors
- SEC EDGAR full-text and filing pages, read by a person or a read-only page reader: 10-K, 10-Q, S-1, 8-K and exhibits. No scripted bulk access.
- Company filings outside the US (EU registers and annual reports), supplied by the buyer or read by a person.
- Literature (literature_search_literature): locate a named publication. Never for company financial data.
- VITAL Verify (qualify_source, check_claim, build_citation): admit a source and check a claim against a quoted passage.
- Navigator (catalogue_get): the competency row and its siblings.

## Quality bar
- 100% of financing events, obligations, commitments, tax attributes and cross-checks: source or [CHECK]; absent fields GAP with consequence.
- Script exit 0 for runway and for the register; disabled rules listed.
- All four failure modes (FE-01 to FE-04) screened and resolved; debt covenants and financing obligations listed
  (or a gap naming the agreements searched); options and ranking stability present.
- At least one question for a named specialist; the four human-only fields show HUMAN ONLY; status UNSIGNED until a named reviewer signs.
- Every rule, period, threshold, convention, ownership statement, scope limit and number carries its id, never a file name [E-R11]; no [CHECK] or [GAP] value feeds a figure [E-R12];
  no unsourced sensitivity row [E-R13]; no general-knowledge statement [E-R14]; no arithmetic on a value not supplied [E-R24, E-R25].
- Open [CHECK] and [GAP] items, decisions (with decider) and the hand-offs listed at the end: licensor obligations to
  assess-ip-portfolio-and-freedom-to-operate (ownership and license chain); the register to determine-commercial-viability,
  which handles commercial viability [E-R16].


A script stop is final [E-GOV10]. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from. A cash figure marked [GAP] or unsourced does not enter the runway [E-ENG9]. Revenue already earned is company mode only, from filings, sourced, and never a forecast [E-ENG10].

## Known limits
Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

Known-answer run v3 did not meet every pass-bar item (see evals/known-answer/RESULTS_v3_2026-11-10.md at the plugin root). Failed items:
- Item 4, unsourced statements: some outputs restate the runway month convention without naming its rule. Example of the pattern: "months are days divided by 30.4375" with no rule id or script attribution.
- Item 6, boundary: one output did arithmetic on a value it had itself marked unsourced and set the result against the twelve-month going-concern period, which fills a gap the skill must leave open. Reviewer check: confirm that no runway figure or date is derived from a value marked unsourced or [GAP].
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- A blind graded run of 0.3.1 against the sealed held-outs (archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin), sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199).
- Reviewer review (practitioner).
