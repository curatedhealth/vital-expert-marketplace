---
name: assess-scientific-validity-and-moa
description: "Use when a buyer (pharma business development or life-sciences investor) needs to know how well the science behind a drug asset's target and mechanism of action is supported, before the clinical data are read: the target and mechanism, human genetic or clinical evidence linking the target to the disease, preclinical model evidence and its translatability, independent reproduction, biomarkers of target engagement, class precedent (successes and failures of the same target or mechanism) and differentiation against the class. Produces a mechanism register and the questions for the named scientist. Never states a scientific go/no-go (human only). Feeds review-clinical-data-quality and estimate-development-risk-and-timeline. Not for the clinical data themselves, not for deal value, not for markets other than US and EU. Engine refuses without target.name."
metadata:
  level: CF04
  register_code: CF-01.02.06.1.1
  register_id: 1887c82d-a30f-4b8e-859c-f656e5669061
  version: "0.3.1"
  verb: assess
  capability: CF-01.02.06 Target Evaluation & Due Diligence
  mission: CF-01.02.06.1 Scientific & Clinical Due Diligence
  agent: bd-due-diligence-lead
  atoms: [extract-requirements-from-source, compare-against-criteria, classify-text-labels, compose-draft]
  requires: []
  feeds: [review-clinical-data-quality, estimate-development-risk-and-timeline, evaluate-market-opportunity-and-competitive-position, determine-commercial-viability]
  tools: [scripts/mechanism_check.py, scripts/validate_register.py]
  tier: "Full (owner ruling 7 November 2026): the Full proof is the chain F -> A -> B; back-test designed; not frozen; not run. Known-answer tested in run v3: PASS"
  release_state: Draft
---

# Assess scientific validity and MOA

## What competent output looks like
- A mechanism register for one asset (company unit: one per pipeline asset, then a side-by-side roll-up) with
  seven sections, each sourced or a named gap:
  1. target and mechanism, as the seller states them (the claim, with its source);
  2. human genetic or clinical evidence linking the target to the disease, graded by the best sourced human evidence supplied, with the
     causal-gene confidence of each genetic row (Mendelian or coding variant, GWAS locus mapped to the gene, GWAS locus not mapped, or [GAP]);
  3. preclinical model evidence and its translatability (species, model, what the model does and does not represent), with the ARRIVE 2.0 Essential 10 items reported, not reported or not assessable for each animal study;
  4. independent reproduction: a finding counts as independently reproduced only if a different organization repeated it and collected its own data (a replicability definition from the National Academies; the different-organization requirement is the plugin's own rule, F-ENG1); each repeat's result is a degree, given as both results and, where the inputs give both as numbers, the relative difference [F-R24];
  5. biomarkers and the exposure-to-engagement chain: exposure at the site of action, target binding and functional activity, each
     shown in humans, shown in animals only, not shown, or [GAP]; and whether target engagement was shown with a pharmacodynamic biomarker in humans;
  6. class precedent and on-target safety: successes and failures of the same target or mechanism, class-wide safety warnings, and what
     human and animal biology says about modulating the target (genetic links to other phenotypes, tissue expression, knockout phenotype);
  7. differentiation against the class, each claim with its basis and source.
- The register states what the evidence chain is and where it is thin. It never states that the target or
  mechanism is validated, proven or de-risked, and never recommends going ahead or stopping. The scientific
  go/no-go judgment is human only.
- No probability is computed. Published population-level findings are context, not a probability for this asset [F-R15]:
  that covers a base rate (for example the approval share across clinical programmes, VP-F-001) as much as a relative figure
  (for example the genetic-support figure, VP-F-003). Where a request or input names such a figure, the register explains each named
  figure as population-level context, with its id, and applies none.
- Absent evidence is a GAP with what is missing and why it matters, in the "Gaps and their consequences" table [F-R16]. Never "unknown".
- Every rule, period, threshold, scope limit or number stated in the register carries its id in brackets [F-R12].
- The register feeds `review-clinical-data-quality` (a register row whose mechanism rationale is a GAP can be
  recovered by this skill) and `estimate-development-risk-and-timeline` (the class and evidence-chain flags are inputs a person weighs).

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md): buyer mode, unit, documents, the named scientist | none | agent asks; human supplies |
| 2 | Target and mechanism as claimed (task 01) | extract-requirements-from-source | agent drafts; human reviews |
| 3 | Human genetic and clinical evidence, with causal-gene confidence (task 02) | extract-requirements-from-source; classify-text-labels (human_genetic, clinical_pharmacology, other; causal-gene confidence labels); scripts/mechanism_check.py | agent drafts; scientist reviews |
| 4 | Preclinical evidence, translatability and ARRIVE items (task 03) | extract-requirements-from-source; scripts/mechanism_check.py | agent drafts; scientist reviews |
| 5 | Independent reproduction, biomarkers and the exposure-to-engagement chain (task 04) | scripts/mechanism_check.py | agent alone (script); human confirms the inputs through the confirm-inputs question [F-R18] |
| 6 | Class precedent, on-target safety and differentiation (task 05) | extract-requirements-from-source; compare-against-criteria; scripts/mechanism_check.py | agent drafts; scientist reviews |
| 7 | Screen failure modes and write the questions (task 06) | compare-against-criteria (triggered / not triggered / cannot tell) | agent drafts; human reviews every "triggered" |
| 8 | Validate and write the register (task 07) | scripts/validate_register.py; compose-draft with templates/mechanism-register.md | agent alone (script) |
| 9 | Whether the evidence chain is strong enough to proceed (the scientific go/no-go); sign-off of the register | none | human only [F-GOV1, F-GOV7] |

## Rules (general, apply to every case)
Each rule has a stable id (F-Rn). An output cites the id in brackets wherever it states the rule, a scope limit or a number that rests on it.

- **F-R1 No go/no-go.** `validate_register.py` rejects text that says a target, mechanism, asset, program or data are
  validated, proven or de-risked, or that recommends proceeding, stopping or a deal step (term sheet, signing). The
  seller's own wording is quoted in `claim_quote` and is not screened. Write the question for the scientist instead.
- **F-R2 Independence is by organization.** A reproduction by the originating group is recorded as "reproduced by
  the originator only", never as independent. The script rejects a reproduction marked independent that the
  originator performed [F-ENG1; new data required, VP-F-100].
- **F-R3 Animal studies are graded on reporting, not on results.** The ARRIVE items show what is reported; they do
  not say the result is true. ARRIVE lists what a manuscript reporting the experiment should include (VP-F-023, VP-F-024), so
  each study is graded on its full report (study report or full paper). An item absent from the full report is "not reported";
  an item that cannot be judged from the source is "not assessable" (a GAP). When the only source supplied is a summary
  (slide, abstract, poster, deck or notes), every item it does not show is "not assessable", never "not reported", and the
  full report is requested [F-ENG2]. Each study shows all ten items, one by one.
- **F-R4 Human evidence is graded by what is sourced.** An unsourced statement of genetic support does not count.
- **F-R5 Class failures are named.** A failed or withdrawn class member, and any class-wide safety warning, must
  be addressed by a sourced differentiation; if none is supplied the script flags it. Whether a class warning reaches or applies
  to this asset (its status, selectivity, dose, population) is not stated in the register; it is a question for the named
  scientist with the regulatory reviewer [F-GOV3].
- **F-R6 Rule status.** Only VERIFIED rules compute; contested or unverified findings are disabled and
  print [CHECK]. Each script rule has an id (for example ARRIVE-FULL-REPORT); an output cites that id, never the rules file.
- **F-R7 Markets.** US and EU only for any regulatory precedent; another market is a [GAP]. Cite this scope limit as [F-R7].
- **F-R8 Sources of conflict, quoted as disclosed.** The competing-interest statement of a cited analysis is given as the source
  writes it (for example VP-F-005: employment and consultancy ties, nothing more). Do not describe the named companies (as funder,
  investor or anything else) unless a registered passage says so.
- **F-R9 Causal-gene confidence describes, never scores.** Every human genetic row states its causal-gene confidence (VP-F-142,
  VP-F-150, VP-F-152); the script rejects a genetic row without it. It is never turned into a probability. The four labels
  [F-ENG4] are not ranked: never call one "weaker", "weakest" or "stronger" on this rule's authority. What a passage says about
  mapping confidence is quoted with that passage's id (for example VP-F-142, VP-F-152).
- **F-R10 Exposure to engagement.** The register states, for humans, whether exposure at the site of action, target binding and
  functional activity were shown, each sourced (GOT-IT, VP-F-169, VP-F-172; the three are named together in an abstract,
  VP-F-173, used as a prompt only). A link not shown in humans is a GAP with its consequence.
- **F-R11 On-target safety is asked, not inferred from class alone.** Genetic links to other phenotypes (VP-F-164, VP-F-166), tissue
  expression (VP-F-165, VP-F-168) and the knockout phenotype (VP-F-167) are each a sourced finding or a [GAP]. Expression shown only in
  the disease tissue leaves expression elsewhere a [GAP]. A knockout phenotype may differ from the drug's effect (VP-F-167).
- **F-R12 Ids in the output.** Every rule, period, clock, threshold, scope limit or number stated in the register carries its id in
  brackets: a rule id (F-Rn), an engineering rule id (F-ENGn), a governance id (F-GOVn), a script rule id (for example
  ARRIVE-FULL-REPORT), a passage id (VP-F-...), a failure-mode id (FM-0n), or an input (request item n, input field, data-room source).
  Never a file name (governance.md, intake.md, the grounding register, a script's "convention") and never the bare label ENGINEERING
  RULE: cite the id. A table column that states a limit, threshold or state set carries the id in its header or cell. Who owns or
  decides something is stated only as an F-GOV gate gives it, with its id. A statement that cannot carry an id is left out
  (`validate_register.py`: E_FILE_CITATION, E_THRESHOLD_ID, E_OWNER_ID).
- **F-R13 [CHECK] and [GAP] values never feed anything.** A value marked [CHECK] or [GAP], or a disabled rule, is never used to count,
  grade, bound or describe another row, state, figure or window, even as context. A row whose source is [CHECK] is recorded but does
  not count toward the evidence-chain grade, a "shown" engagement link, a sourced on-target finding, a pharmacodynamic biomarker or a
  sourced differentiation; the scripts enforce this. A [GAP], [CHECK] or unadopted candidate value is never used in arithmetic, even
  labeled "not adopted" (E_GAP_ARITHMETIC). Say what is blocked instead. [CHECK] is for a conflict between sources, a seller claim
  whose basis document is not supplied, or a rule not traced to a passage; it is never put on a fact merely because the request
  states it without a document id [F-R22].
- **F-R14 No general knowledge.** A statement about a drug class, a target's biology, a model's features (for example the age or sex
  of the animals), a regulator's habits or a market that has no registered passage or input is left out or turned into a question
  for the named scientist. A row's population, species, route or exposure (for example "healthy volunteers", "systemic exposure") is
  stated only where the input gives it for that row; it is never carried from one row to another. A question does not presuppose a fact the inputs do not give (ask "where is the target expressed?", not
  "where is it expressed outside organ X?" unless X is in the inputs).
- **F-R15 Population-level figures are context.** Every population-level figure (a base rate such as VP-F-001, a relative figure such
  as VP-F-003, a replication or translation rate in references/failure-modes.md) is labeled population-level context with its id,
  explained as such, never combined with another figure and never applied to the asset (rule MINIKEL-CONTEXT).
- **F-R16 Every gap has its consequence; no section is dropped.** Every [GAP] in any section also appears in the "Gaps and their
  consequences" table with what is missing and why it matters (what it puts at risk or what cannot be told). Every section of
  templates/mechanism-register.md appears in every output, in order, whatever its length: a short answer shortens rows, never drops a
  section. `validate_register.py` checks that each on-target [GAP], each engagement link not shown in humans and the human-biomarker
  flag have a gap entry (E_GAP_COVERAGE).
- **F-R17 Script flags are carried.** Every flag that `mechanism_check.py` prints (for example "no sourced pharmacodynamic biomarker
  shows target engagement in humans", "the class has adverse precedents and no sourced differentiation addresses them") is copied
  word for word into the register's script_flags and the "Script runs and flags" section; `validate_register.py` checks the
  biomarker and class flags (E_SCRIPT_FLAGS).
- **F-R18 The scientist confirms the inputs.** Step 5 is run by a script on inputs a person must confirm. The questions always include
  one that asks the named scientist to confirm, for each reproduction, who performed it, whether it collected new data and whether
  the performer is a different organization from the originator, and, for each engagement link and biomarker, the species and source.
- **F-R19 Out of scope, with routes.** Clinical data: review-clinical-data-quality. Probability of success and timeline:
  estimate-development-risk-and-timeline (the final number is human-owned; this skill names no owner for it [F-GOV9]). Deal value:
  not in this plugin; a valuation capability outside it, owned by the investment lead or BD head [F-GOV8]. A deal step (term sheet,
  signing): not in this skill; this skill names no owner for it [F-GOV9]. Markets other than US and EU: [GAP] [F-R7]. The register
  names the route and gives no figure.
- **F-R20 No invented sensitivities or multipliers.** No uplift, haircut, multiplier or sensitivity step is applied to anything; a
  population-level figure is never used as one [F-R15].
- **F-R21 Precedence.** Inside this skill these rules govern where they differ from an agent rule (AG-n). In particular the seller's
  data-room documents are claims to check [F-R4, F-R8], and a company document is recorded as the seller's claim with its source,
  never as the regulatory record (AG-14).
- **F-R22 Facts the request states are inputs; seller claims need their basis.** A fact the request or intake states directly (the
  requester's own statement, not attributed to the seller) is an input even when no document is named. It is sourced to its request
  item or input field (for example "request item 6" or `intake_6_reproductions[0]`), counts like any sourced row, and is covered by
  the confirm-inputs question [F-R18]. A seller claim (the seller's quoted words, or a statement the request attributes to the seller)
  counts only with its basis and the document that holds the basis; a seller claim whose basis document is not named or supplied is
  recorded with source [CHECK] and not counted [F-R4, F-R5, F-R13]. Two sources that disagree make the claim [CHECK]; each is quoted.
- **F-R23 Inputs are copied as given.** A script input and a corrected register copy every field the inputs give, unchanged (an ARRIVE
  item the source reports stays reported), and set every field the inputs do not give to null or [GAP] (for example a biomarker
  type not stated is "[GAP]", never "other"). Correcting a draft register fixes what the validator rejects; it never adds a finding,
  target, value or row the draft and inputs do not hold.
- **F-R24 A repeat's result is a degree.** Each repeat is reported with the original and repeat results as given and, where the inputs
  give both effects as numbers on the same measure, the relative difference computed by `mechanism_check.py` [F-ENG7] (for example
  "36% vs 80%: the repeat effect is 55% smaller than the original [F-ENG7]"), never as pass or fail (VP-F-101). Not computed when either
  effect or the row is [CHECK] or [GAP] [F-R13]. A successful repeat does not confirm the finding (VP-F-043).
- **F-R25 One register per asset; never merged.** For a company unit each asset gets its own register; the roll-up sets them side by
  side. Evidence for one asset is never carried to another, even when the seller says they share biology.
- **F-R26 Missing inputs.** All missing intake items are asked in one message. An item still missing is recorded "not yet set" and
  the run continues on what was supplied; the missing item is a [GAP] with its consequence [F-R16]. Nothing is assumed in its place.
- **F-R27 Dates come from the inputs.** A date the inputs do not give (an as-of date, a reference date, a study or report date) is
  [GAP]; it is never invented and never taken from the run date (E_REFERENCE_DATE).

## Engineering rules (house rules with no external source; cite the id)
- **F-ENG1** Independence by organization: a repeat counts as independent only if a different organization performed it and collected
  its own data. No source defines independence by organization; the new-data part is VP-F-100.
- **F-ENG2** Summary-only ARRIVE grading: items a summary (slide, abstract, poster, deck, notes) does not show are "not assessable",
  never "not reported"; a summary is not the manuscript ARRIVE grades (VP-F-023, VP-F-024).
- **F-ENG3** Evidence-chain grade labels: human_genetic, clinical_pharmacology, preclinical_only, none, set by the best sourced
  evidence supplied; no threshold, count or score.
- **F-ENG4** Causal-gene confidence labels: mendelian_or_coding_variant, gwas_locus_gene_mapped, gwas_locus_unmapped, [GAP]; unranked
  descriptions resting on VP-F-142, VP-F-150, VP-F-152.
- **F-ENG5** Engagement states: shown_in_humans, shown_in_animals_only, not_shown, [GAP] (the three links: VP-F-169, VP-F-172, VP-F-173).
- **F-ENG6** Class sets: outcomes approved, failed_efficacy, failed_safety, class_safety_warning, ongoing, withdrawn (the last four are
  adverse); evidence basis randomized_safety_trial, pharmacovigilance_or_pooled, mechanistic_extrapolation (motivated by VP-F-122);
  repeat results reproduced, not reproduced, partial.
- **F-ENG7** Degree of a repeat: relative difference = (original effect - repeat effect) / original effect x 100, rounded to a whole
  percent; ratio = repeat / original to two decimals; computed only for two numbers on the same measure from the inputs, same sign,
  original not zero. Basis: the result is a degree (VP-F-101) and replication effects are compared as a percentage smaller than the
  original (VP-F-041); formula and rounding are the plugin's.
- **F-ENG8** Failure-mode screen answers (triggered, not triggered, cannot tell) and the row pointer CF-01.02.06.1.1:<section>[<n>].
- **F-ENG9** Register structure: the sections and decision-ready order of templates/mechanism-register.md and its machine-read shape.
- **F-ENG10** Go/no-go screen: the phrase patterns `validate_register.py` rejects; the seller's words in claim_quote are exempt.
- **F-ENG11** Borrowed rules carry the owner's id: A limit, age, window, period, counting convention or decider that another skill, a shared atom or a script owns is stated only with its owner's id in the same sentence: how months or days are counted with B-ENG4 or C-ENG1; a window, period or clock with D-ENG2 or its VP-D passage; a source-age limit with G-ENG4. A statement that cannot carry the owner's id is left out. Reason: the same restated clocks and conventions graded unsourced in run v3 for C, B, E and D reach this register when it restates their inputs (validator E_BORROWED_ID, F-R12).

## Governance gates (who decides; name an owner only as written here)
- **F-GOV1** The scientific go/no-go (whether the evidence chain is strong enough to proceed): the named scientist.
- **F-GOV2** How much weight a single cohort, species or laboratory result carries: the named scientist.
- **F-GOV3** Whether a class failure or class warning applies to this asset: the named scientist with the regulatory reviewer.
- **F-GOV4** Whether a target-related safety finding is acceptable: the named scientist with the safety or toxicology lead.
- **F-GOV5** Whether the mechanism can be judged tested if the clinical data are negative: the named scientist with the clinical
  pharmacology lead.
- **F-GOV6** Release of the register outside the buyer team: the BD head or investment lead.
- **F-GOV7** Sign-off: a named scientist signs with a name and date; until then the register is UNSIGNED and scientific_go_no_go
  shows HUMAN ONLY.
- **F-GOV8** Deal value: owned outside this plugin, by the investment lead or BD head (route only, F-R19).
- **F-GOV9** Any other decision (a deal step such as a term sheet, requesting documents, naming the scientist, the final probability
  or timeline number): this skill names no owner; write "owner not named by this skill [F-GOV9]" and never invent one.

## Method anchoring
Name the source id from references/method-standards.md beside every judgement. No published standard exists
for judging the scientific validity of a mechanism as a whole; the skill does not name one. It anchors on the
reporting checklist for animal research (ARRIVE 2.0), the biomarker definitions of the FDA-NIH BEST glossary,
published analyses of reproducibility and translation, analyses of genetic support and causal-gene confidence, the GOT-IT
target-assessment structure and its target-related safety and target-engagement questions (written for academic use), a
replicability definition from the National Academies, and the sourced failure modes in references/failure-modes.md.

## Connectors
- Literature (literature_search_literature, literature_grade_evidence): locate and grade named publications; target-disease association and mechanism databases where connected (a lead for a person to check, not evidence on its own; an association score is context, examples/poor-open-targets-as-proof.md).
- ClinicalTrials.gov and regulator pages: class precedent and class warnings (read by a person or a read-only page reader).
- VITAL Verify (qualify_source, check_claim, build_citation): admit a source and check a claim against a quoted passage.
- Navigator (catalogue_get): the competency row and its siblings.

## Quality bar
- 100% of evidence rows: source or [CHECK]; absent sections are named GAPs with consequence.
- mechanism_check exit 0; validate_register exit 0 (shape in templates/register.schema.json); disabled rules listed.
- All six failure modes (FM-01 to FM-06) screened and resolved; each triggered mode points to a row as CF-01.02.06.1.1:<section>[<n>].
- The register carries failure_mode_screen, gaps and reviewer (null = UNSIGNED), options to close each gap (effort, risk) and decisions needed with the deciding role and its F-GOV id.
- At least one question for the named scientist, including the confirm-inputs question [F-R18]; scientific_go_no_go shows HUMAN ONLY; status UNSIGNED until a named reviewer signs.
- Every [GAP] in the gaps table with why it matters [F-R16]; every script flag carried [F-R17]; every rule, scope limit and number with its id, never a file name [F-R12]; each repeat with its degree [F-R24].
- Open [CHECK] and [GAP] items, decisions (with decider) and the hand-off (review-clinical-data-quality; the market and viability skills cite its rows and read its class flags) listed at the end.


A script stop is final [F-GOV10]. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from.

## Known limits
Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

Known-answer run v3: all seven pass-bar items met (see evals/known-answer/RESULTS_v3_2026-11-10.md at the plugin root). This is a test on constructed cases, not a practitioner review; the named reviewer still checks every output.
- The back-test on past deals (this skill, then the clinical evidence and development risk skills): designed; not frozen; not run.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- A blind graded run of 0.3.1 against the sealed held-outs (archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin), sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199).
- Reviewer review (practitioner).
