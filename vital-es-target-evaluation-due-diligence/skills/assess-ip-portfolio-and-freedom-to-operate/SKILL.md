---
name: assess-ip-portfolio-and-freedom-to-operate
description: "Use when a buyer (pharma business development or life-sciences investor) needs the patent and exclusivity picture of a drug asset, or of each pipeline asset of a company, in the US and EU: patent families and claim types, expiry with patent term extension or SPC, regulatory exclusivities, the later of patent or regulatory protection per market, the license and ownership chain with inherited licensor obligations, live disputes, and the questions counsel must answer. Produces an exclusivity register. Never states a freedom-to-operate conclusion (a legal opinion for counsel). Not for the regulatory route (use evaluate-regulatory-pathway-and-legal-risk), not for revenue or deal value, not for markets other than US and EU. Inputs the engines require by name: approval_date, as_of_date, jurisdiction, ind_effective_date, application_submitted_date."
metadata:
  level: CF04
  register_code: CF-01.02.06.3.2
  register_id: ac222c01-a7d7-425e-abd9-66adea5c6c66
  version: "0.3.1"
  verb: assess
  capability: CF-01.02.06 Target Evaluation & Due Diligence
  mission: CF-01.02.06.3 Financial & Legal Due Diligence
  agent: bd-due-diligence-lead
  atoms: [extract-requirements-from-source, classify-text-labels, compare-against-criteria, compose-draft]
  feeds: [evaluate-regulatory-pathway-and-legal-risk, determine-commercial-viability]
  tools: [scripts/exclusivity_dates.py, scripts/validate_register.py, scripts/check_register_md.py, scripts/exclusivity_clock_skeleton.py]
  tier: "Full (owner ruling 7 November 2026): the Full proof is the chain F -> A -> B; this skill uses the Standard proof, its known-answer set. Known-answer tested in run v3: FAIL item 4"
  requires: []
  release_state: Draft
---

# Assess IP portfolio and freedom to operate

## What competent output looks like
- An exclusivity register per asset (company unit: one per pipeline asset, then a side-by-side roll-up):
  patent families with claim types (composition, method of use, formulation, process), US and EU expiry
  including patent term extension and SPC, regulatory exclusivities, and the effective exclusivity date per
  market as the later of patent or regulatory protection.
- Both effective dates shown: all patents, and composition patents only. A person chooses which counts.
- Beside them, the same two dates with indication-limited periods (US orphan and three-year, EU orphan) left out, so a multi-indication asset is not overstated.
- Patent term extension checked against the 156(a) conditions (first permitted marketing, never extended, owner of record, term not expired); patent term adjustment and terminal disclaimers in the base expiry.
- Each expiry labeled supplied or computed (statutory term from the filing date, only when none is supplied); each period shown with its base end and its end after each addition; each US patent's 60-day extension window and, for patents not named for extension, the alternative extension, with the choice of patent left to counsel and the owner.
- The register calls itself a patent and exclusivity landscape, not a freedom-to-operate report, and every date in it carries its rule id.
- Paragraph IV notices and BPCIA exchange steps with their statutory windows, as facts.
- The third-party search scope counsel is asked to run, and the results counsel returns, with no conclusion.
- The license and ownership chain for each family, including obligations that pass to a buyer from an
  upstream licensor (royalty, milestone, change of control, assignment, sublicense, field).
- Live disputes and challenges listed with their source and status.
- The questions for counsel, written so counsel can answer them. The freedom-to-operate opinion stays
  human only; the register never says an asset is free to operate or does not infringe.
- Absent evidence is a GAP with the consequence stated (which period or date cannot be computed). Never "unknown".
- Every period and formula comes from references/rules/exclusivity-rules.json; a rule not verified against
  a primary text is disabled and shows [CHECK].
- EU pharma reform is not yet law: current rules are used and reform changes are flagged.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md): buyer mode, unit, markets, documents, counsel's name, the date the documents were read | none | agent asks; human supplies |
| 2 | Patent family table from the seller's list and registers (task 01) | extract-requirements-from-source; classify-text-labels for claim types | agent drafts; human reviews |
| 3 | Ownership and license chain, with inherited obligations (task 02) | extract-requirements-from-source | agent drafts; counsel reviews |
| 4 | Disputes and challenges (task 03); third-party search scope for counsel (task 03b) | connectors; supplied documents | agent drafts; counsel reviews |
| 5 | Compute exclusivity and term dates (task 04) | scripts/exclusivity_dates.py | agent alone (script); human confirms inputs |
| 6 | Screen failure modes and write the questions for counsel (task 05) | compare-against-criteria (state set: triggered / not triggered / cannot tell) | agent drafts; human reviews every "triggered" |
| 7 | Validate and write the register (task 06) | scripts/validate_register.py (JSON); compose-draft with templates/exclusivity-register.md; scripts/check_register_md.py on the markdown (C-ENG6) | agent alone (script) |
| 8 | Which patents count toward the effective date; sign-off of the register | none | human only |
| 9 | Freedom-to-operate opinion; validity, enforceability and infringement judgements | none | human only (counsel) |

## Rules (general, apply to every case)
Each rule has a stable id. Cite it in brackets in any output line that relies on it (for example [C-R4]).

- **C-R1 No FTO conclusion.** The script `validate_register.py` rejects text that says an asset is free to operate,
  does not infringe, or has no blocking patents. Write the question for counsel instead.
- **C-R2 Dates from inputs.** A date the documents do not give is a GAP. The calculator never estimates one, and a date is
  never read off another event (an acceptance notice date is not a submission date; a filing date is not a grant date).
  The one exception is the statutory term under C-R9.
- **C-R3 Rule status.** Only VERIFIED rules compute. Disabled rules print [CHECK] and are listed in the register.
- **C-R4 One patent extended.** Patent term extension (US) applies to one patent for the same regulatory review
  period (US-PTE-ONE-PATENT, VP-C-014); the SPC (EU) to the basic patent. Name the patent in the input. The register shows,
  for every other US patent, the extension it would get if it were the one extended (ALTERNATIVE only) and its 60-day
  window (US-PTE-DEADLINE-60D) with both counting readings and whether it has closed as of the date read. Which patent is
  extended is listed under decisions needed, for patent counsel and the owner.
- **C-R5 Both effective dates.** Show all-patents and composition-only; do not pick one.
- **C-R6 Markets.** US and EU only. Another market is a [GAP], never a guess. Cite this rule, not an owner ruling.
- **C-R7 Landscape is not an opinion.** The register describes itself, in its header and its answer-first lines, as a
  patent and exclusivity landscape and not a freedom-to-operate report. WIPO describes a freedom-to-operate report as a
  request for a legal opinion on infringement (VP-C-101) and notes there is no single definition of a landscape
  (VP-C-100); this skill prepares the landscape and the questions only (references/method-standards.md, S13).
- **C-R8 Scope and eligibility.** Indication-limited periods never count as asset-wide without a person's choice; a patent
  term extension is CONDITIONAL until every 156(a) condition is met and while pta_days is a [GAP].
- **C-R9 Expiry.** Use the expiry the register or seller supplies and label it "supplied". Only when none is supplied,
  compute the statutory term from the filing date (US-TERM-20Y and US-TERM-URAA, VP-C-213 to VP-C-216; EP-TERM-20Y,
  VP-C-217) and label it "computed". For a US patent this needs the inputs to say which earlier application, if any, it
  refers to under 35 U.S.C. 120, 121, 365(c) or 386(c); if they do not, the start of the term is a [GAP] and the expiry
  stays a [GAP] (C-R11). A supplied expiry that differs from the computed term is shown as [CHECK]. That [CHECK] marks the
  computed term and the difference only: the supplied expiry itself is used for every date (base, extension, effective
  dates), labeled supplied. A supplied expiry that equals the computed term plus pta_days already includes the
  adjustment, which is not added again (C-ENG5).
- **C-R10 Rule ids in outputs.** Every rule, period, clock, day count, threshold, statute section, scope limit, date or
  number in an output carries its id in brackets: a skill rule (C-Rn), an engineering rule (C-ENGn), a governance gate
  (C-GOVn), a rule id from the rules file (for example US-PTE-CAP-14Y), a passage id (VP-C-...), an agent rule (AG-n) or
  an input field ([input: field]). Each date carries its own rule, passage or input id (a bare skill rule such as [C-R5]
  shared by several dates is not enough). This applies to every table cell, heading and line, including the gap table,
  options, ranking stability, the BD or investor view, questions, company roll-ups and the answer-first lines; a table may
  carry the id in a rule-id column or in the column header. Cite the id, never a file name. A statement that cannot carry
  an id is left out. `check_register_md.py` checks the markdown (C-ENG6).
- **C-R11 [CHECK] and [GAP] never feed anything.** A value marked [CHECK] or [GAP], or a disabled rule, is never used to
  compute, bound or describe another date, figure or window, even as context. For example: while US-NCE1-4Y is disabled,
  no output states the four-year date or a window that starts or ends on it; while pta_days is a [GAP], no extended date is
  called a ceiling, outer limit or "no later than" date. No arithmetic is done on a [GAP], [CHECK] or "not adopted" value,
  even labeled as such. Say what is blocked instead. `validate_register.py` (E_CHECK_FED, E_GAP_BOUND) and
  `check_register_md.py` (M_GAP_ARITH) check this. A [GAP] input that a rule makes unnecessary is not a block: for example,
  issued_after_enactment is read off the issue date (US-PTE-ENACTMENT, VP-C-219), and "no due-diligence petition filed"
  makes the diligence reduction zero on the inputs (US-PTE-DILIGENCE, VP-C-011, VP-C-220).
- **C-R12 No invented sensitivities.** Ranking stability flips only the choices and inputs the register holds (patent
  set, indication-limited periods, CONDITIONAL extensions, GAP inputs). No uplift, haircut or step that is not in the
  inputs or a cited rule; a missing one is a named open item.
- **C-R13 No general-knowledge statements.** A legal consequence, a regulator's practice or a market claim with no
  registered passage or input is left out or written as a question for counsel. A passage is cited only for the source
  and section it comes from (the Orange Book listing passage VP-C-142 does not describe the Purple Book). A passage is
  quoted or paraphrased only as far as its registered text runs (VP-C-206 stops at "except that—"; what follows is not
  stated), and no year, number or name is added that the passage does not give (VP-C-091 gives no year for the SPC reform
  proposal). How a Member State applies an EU rule is a question for counsel unless a passage is registered. Before
  writing that a passage is not registered, check the passage register.
- **C-R14 Events from inputs only.** Whether something was requested, filed, paid, signed or sent is stated only when
  the inputs say so; otherwise it is a [GAP] (for example, the status of the request to counsel for an opinion).
- **C-R15 Additions name their period.** An addition or extension is applied to, and described for, only the periods
  its passage names. Nothing else is said to extend a period.
- **C-R16 Statutory consequences and parts shown.** Where a registered passage states a consequence (VP-C-205: with no
  action within 45 days the approval is made effective immediately), state it with the passage id. Show each period's
  base end and its end after each addition separately, and each PTE window's end and whether it has closed.
- **C-R17 Hand-offs.** Each next skill is named with the part of this register it needs as an input (for example,
  evaluate-regulatory-pathway-and-legal-risk needs the exclusivity register's effective dates, periods and disputes;
  determine-commercial-viability needs both effective-date views).
- **C-R18 Precedence.** Inside this skill these rules govern where they differ from an agent rule (AG-31).
- **C-R19 Status only against the as-of date.** Whether a period, window or deadline has ended, closed, passed or is
  running is stated only against the as_of_date in the inputs, with that input cited ([input: as_of_date]). Without it,
  state the end date with its rule id and write that its status is a [GAP]. A date the inputs do not give (an as-of date,
  a reference date, a repayment or filing date) is never invented and never taken from the run date (C-ENG4).
- **C-R20 Incomplete views.** A patent with a [GAP] expiry is left out of every patent-based date; each view is then
  marked INCOMPLETE and names the patent left out, and the date shown rests on the dated patents and periods (C-ENG3).
  With no dated patent in a market, the effective dates rest on the regulatory periods alone; unless the inputs say the
  patent list is complete, that view is INCOMPLETE too. Nothing is computed for the missing patent (C-R11).
- **C-R21 Every phase and window shown.** Each phase of a regulatory review period (VP-C-016) and each statutory window
  whose dates are given is shown with its days and rule id, even when another input blocks the extension. For a patent
  with no extension application recorded, the PTE table states the consequence in the words of VP-C-015: an application
  may only be submitted within the sixty-day period, so with none inside it no extension is available for that patent
  on this approval. When the EU orphan period is reduced to six years, state the condition in the words of VP-C-081 (at
  the end of the fifth year the Article 3 criteria are established to be no longer met). An EP opposition is dated
  against the nine-month period from the mention of grant (EP-OPP-9M, VP-C-180).
- **C-R22 Ordering words from sorted dates.** "First", "then", "earliest" and "latest" are used only after sorting the dates
  they compare; each date keeps its id.

## Engineering rules (no external source; reason and gap in the grounding register)
- **C-ENG1 Conventions.** Whole days; calendar months (a day past month end moves to the last day); half of the testing
  phase rounded down; both counting readings of the 60-day window shown. Each output marks them CONVENTION; counsel
  confirms to the day.
- **C-ENG2 Input date order.** An input date that comes before the event it must follow (an issue date before the filing
  date) is not used for any date; it is a [CHECK] for the seller or counsel. State this with the id, not as a general fact.
- **C-ENG3 Incomplete views.** See C-R20: adding a missing patent to a later-of date can only keep it or move it later; no
  date is put on the missing patent.
- **C-ENG4 As-of date.** Status words (ended, closed, running, OPEN, CLOSED) only against the supplied as_of_date (C-R19).
- **C-ENG5 Supplied expiry with adjustment.** pta_days is added to a supplied expiry unless the input says the expiry
  includes it (expiry_includes_pta) or the supplied expiry equals the computed statutory term plus pta_days.
- **C-ENG6 Register checks.** `validate_register.py` checks the JSON register against the schema; `check_register_md.py`
  checks the markdown for dates, clocks and statute sections without an id, file names used as citations, "unknown",
  status words without an as-of date, a counting convention or decider without an id [C-ENG8], and arithmetic on a [GAP] value. Both must exit 0.
- **C-ENG7 House format.** The register follows the decision-ready order of the template (answer first, register, options
  with effort and risk, ranking stability, decisions, open items); no published reporting standard exists.
- **C-ENG8 Borrowed rules carry the owner's id.** A limit, age, window, period, counting convention or decider that another skill, a shared atom or a script owns is stated only with its owner's id in the same sentence: how days and months are counted with C-ENG1; a clock, period or statute section with the rule or passage id; a source-age limit with G-ENG4; who decides with its C-GOV id. A statement that cannot carry the owner's id is left out. Reason: run v3 C-KA-14, C-KA-13 and C-KA-16 stated "after the 20-day period", "whether D2's 45 days passed" and "whether the 60-day windows closed" with no id (results_v3 C.md) (validator M_BORROWED_ID, C-R10).

## Governance gates (who decides; never invent an owner)
- **C-GOV1** The freedom-to-operate opinion: patent counsel (named). HUMAN ONLY.
- **C-GOV2** Which patents and periods count toward the effective date: the named IP reviewer with the BD head or investment lead.
- **C-GOV3** Eligibility of a patent for term extension (156(a)) and the effect of a terminal disclaimer: patent counsel (named).
- **C-GOV4** Which US patent is extended for the regulatory review period: patent counsel (named) with the owner.
- **C-GOV5** Third-party search scope and its results: patent counsel (named), with the BD head or investment lead.
- **C-GOV6** Validity, enforceability and infringement of any patent: patent counsel (named).
- **C-GOV7** Materiality of an ownership gap or inherited licensor obligation in a deal term: BD head or investment lead, with counsel.
- **C-GOV8** Release of the register outside the buyer team: BD head or investment lead.
- **C-GOV9** Sign-off: a named patent counsel or named IP reviewer signs; until then the register and every script date are UNSIGNED.
An owner or decider is stated only as written in these gates, with the gate id.

## Method anchoring
Name the rule id (for example US-PTE-CAP-14Y) beside every date, and its passage id (C-R10). For judgements no listed standard covers (freedom-to-operate method), say so
and mark [CHECK]; the skill anchors on the sourced failure modes in references/failure-modes.md and on documented practice (S13).

## Connectors
- FDA Orange Book and Purple Book (public databases): patent and exclusivity listings for a US approved product. Listings are the buyer's lead, not proof of validity.
- USPTO PTAB, EPO register, Unified Patent Court: challenge and opposition status. Read-only; the status is as of the date read.
- Literature (literature_search_literature): locate a named publication. Never for finding third-party patents.
- VITAL Verify (qualify_source, check_claim, build_citation): admit a source and check a claim against a quoted passage.
- Navigator (catalogue_get): the competency row and its siblings.

## Quality bar
- 100% of families and ownership rows: source or [CHECK]; absent fields GAP with consequence.
- Script exit 0 for dates, for the JSON register and for the markdown check (C-ENG6); disabled rules listed.
- All nine failure modes (IP-01 to IP-09, read from references/failure-modes.md) screened and resolved; validate_register.py checks the register against templates/exclusivity-register.schema.json.
- At least one question for counsel; a search scope for counsel; options with recommended false; decisions with the deciding role; fto_opinion shows HUMAN ONLY; status UNSIGNED until a named reviewer signs.
- Open [CHECK] and [GAP] items, decisions (with decider) and the next skill (evaluate-regulatory-pathway-and-legal-risk, with what it needs from this register, C-R17) listed at the end. The effective exclusivity dates (both views) are a condition in determine-commercial-viability. Cross-check: licensor obligations found by analyze-financial-statements-and-tax are matched against the ownership and license chain.


A script stop is final [C-GOV10]. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from.

## Known limits
Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

Known-answer run v3 did not meet every pass-bar item (see evals/known-answer/RESULTS_v3_2026-11-10.md at the plugin root). Failed items:
- Item 4, unsourced statements: some outputs state a statutory clock or a date conclusion without a rule or passage id. Example of the pattern: "whether the 60-day windows closed" or "after the 20-day period" written in the gap table with no id. Check each clock and date against the cited rule or passage before relying on it.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- A blind graded run of 0.3.1 against the sealed held-outs (archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin), sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199).
- Reviewer review (practitioner).
