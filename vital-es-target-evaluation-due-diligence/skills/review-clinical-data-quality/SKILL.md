---
name: review-clinical-data-quality
description: "Use when a buyer (pharma business development or life-sciences investor) has clinical data on a drug asset, or on a company's pipeline assets, and needs an evidence register that shows what each trial or analysis actually measured, how biased it may be, whether it replicated, and what is missing. Produces a register, one row per trial or analysis, with gaps scored and failure modes carried. US and EU only. Not for judging the mechanism (the upstream skill assess-scientific-validity-and-moa does that), not for the clinical go/no-go (human only), not for probability or timing (use estimate-development-risk-and-timeline), not for revenue or deal value. Inputs the engines require by name: markets, buyer_mode, unit, as_of, as_of_source."
metadata:
  level: CF04
  register_code: CF-01.02.06.1.2
  register_id: 59ead1cd-61ed-4b54-aefd-179d65b38ed6
  version: "0.3.1"
  verb: review
  capability: CF-01.02.06 Target Evaluation & Due Diligence
  mission: CF-01.02.06.1 Scientific & Clinical Due Diligence
  agent: bd-due-diligence-lead
  atoms: [extract-requirements-from-source, compare-against-criteria, classify-text-labels, compose-draft]
  requires: []
  feeds: [estimate-development-risk-and-timeline, evaluate-regulatory-pathway-and-legal-risk, evaluate-market-opportunity-and-competitive-position, determine-commercial-viability]
  tools: [scripts/validate_register.py]
  tier: "Full (owner ruling 7 November 2026): the Full proof is the chain F -> A -> B; back-test designed; not frozen; not run. Known-answer tested in run v3: PASS"
  release_state: Draft
---

# Review clinical data quality

## What competent output looks like
- One register row per trial (all primary endpoints in that row) and one per distinct analysis [A-R12]: design, phase, size, control, primary endpoint, estimand (what
  was actually measured: the four E9(R1) attributes, with a strategy for each intercurrent event), risk of bias, replication status, safety signals, regulatory precedent for the
  endpoint, and gaps.
- Absent evidence is a GAP with what is missing and why it matters. Never "unknown".
- Every failure mode in references/failure-modes.md is screened; each triggered mode is a register row
  or is dismissed in writing.
- Subgroup claims and single-arm results are flagged. A press release or conference abstract is never
  treated as the regulatory record.
- US regulatory precedent for the endpoint is checked against the FDA surrogate table; for the EU the
  register carries "[CHECK] no EU surrogate endpoint table located (M12)" unless it cites an EMA qualification opinion
  (CHMP confirms acceptability for a specific context of use, VP-A-240, VP-A-241) or an assessment report.
- Each gap carries one to three options to close it (for example request the study report, an independent analysis, a seller call), each with effort and risk. Options only (recommended false); the team decides.
- Each row also answers: is type I error controlled across the claimed endpoints (FDA Multiple Endpoints guidance), was a randomized trial stopped early for benefit (Bassler 2010), and does a liver signal meet the Hy's Law questions (FDA DILI guidance). Non-randomized comparative rows are judged with ROBINS-I.
- Data integrity and trial conduct are screened as a failure mode (FM-09, ICH E6(R3)): the register asks for monitoring, audit and inspection records and never fills their absence.
- Whether the clinical evidence supports going ahead is human only (named clinical development reviewer). The register shows `clinical_go_no_go: HUMAN ONLY` and never calls data robust, approvable or clinically meaningful.
- Nothing from memory: [CHECK] for an unverified rule, [GAP] for a missing fact. No general-knowledge or evaluative statement without a passage or input [A-R16].
- Every rule, threshold, scope limit, convention, owner or number in the output carries its id ([A-Rn], [A-ENGn], [A-GOVn], VP-A-..., AG-n or an input locator), never a file name [A-R13].

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md): buyer mode, unit, markets, documents provided | none | agent asks; human supplies |
| 2 | Extract trial and analysis facts from the documents (task 01) | extract-requirements-from-source (rows of facts with passages) | agent alone |
| 3 | State the estimand per primary analysis (task 02) | references/method-standards.md (ICH E9(R1)) | agent drafts; human reviews |
| 4 | Judge risk of bias per result (task 03) | references/method-standards.md (RoB 2 for randomized trials; ROBINS-I for non-randomized comparative studies; single-arm rows use the EMA and FDA single-arm questions) | agent drafts; human reviews every judgement |
| 5 | Replication, multiplicity, early stopping, safety (Hy's Law screen), regulatory precedent (task 04) | classify-text-labels for status labels; connectors | agent, human review |
| 6 | Screen against failure modes (task 05) | compare-against-criteria (state set: triggered / not triggered / cannot tell) | agent; human reviews every "triggered" |
| 7 | Validate and write the register (task 06) | scripts/validate_register.py; compose-draft with templates/evidence-register.md | agent alone (script) |
| 8 | Sign-off of the register; whether the clinical evidence supports going ahead (clinical go/no-go) | none | human only |

## Rules (general, apply to every case; cite as [A-Rn])
Each rule has a stable id: A-Rn for the rules below, A-ENGn for engineering rules (house rules with no published source; reason in the grounding register under the same id) and A-GOVn for governance gates (who decides, sign-off, release). Every rule, period, threshold, scope limit, convention, owner or number stated in an output carries its id in brackets: a rule id, a passage id (VP-A-...), an agent rule id (AG-n) or an input field with its locator. Cite the id, never a file name. A statement that cannot carry an id is left out (A-R13). Where a rule here differs from an agent rule, the rule here governs inside this skill [AG-31]; in particular the answer-first lines name what each gap blocks, not what it "puts at risk" (A-R16 over AG-17).

1. **A-R1. Absence rule.** No evidence for a field gives the value GAP, with `missing` and `why_it_matters`
   in `gaps[]`. The value "unknown" is rejected by the script.
2. **A-R2. Failure-mode carry-through.** Each mode marked triggered names a register row (`register_ref`) or
   carries a written dismissal. The script run does not pass while one is unresolved.
3. **A-R3. Source tier.** A row whose only sources are a company press release or a conference abstract is
   flagged NOT_REGULATORY_RECORD and carries a regulatory_record gap [VP-A-085]. When the same result appears with different
   figures in a study report and in company material (deck, press release, abstract), the row takes the study report's figure for
   the assessment the protocol names as primary; the other figure stays in its own source entry with its document and is never
   substituted or averaged. Basis: "Primary sources over summaries. Clinical study reports are more credible than management
   presentations." [VP-A-151] (practitioner source, not a standard [AG-27]) and the source hierarchy [AG-28]. A missing
   reconciliation between the two (for example a concordance table listed but not provided) is a gap [A-ENG4].
4. **A-R4. Subgroup and single-arm.** A subgroup claim needs `prespecified` and `interaction_test`. A single-arm or externally
   controlled result needs four answers, each with its basis:
   - `external_control`: what comparison, from where (or GAP; "none" when there is no comparison).
   - `sat_prespecified`: was the statistical analysis plan fixed before the first patient was included? "All analyses should be
     prespecified in a detailed statistical analysis plan before the SAT starts, i.e. before inclusion of the first patient."
     [VP-A-114]. true when a document dates the final analysis plan before the first patient's inclusion; false when it is dated
     after; GAP when either date is missing. `sat_prespecified_basis` gives both dates with locators. This field answers only the
     analysis-plan question.
   - `control_source_prespecified` (required when the row names an external control): did a document fixed before the trial name
     the control data sources? FDA draft guidance (DRAFT, not for implementation): design elements to prespecify in the protocol
     before the trial "include suitable study data sources" [VP-A-101]. true when a pre-trial protocol or analysis plan names them;
     false when they were chosen or changed after the trial began (a change after a look at control data is recorded with
     [VP-A-104]); GAP when no pre-trial document names them (a control named only in the study report is GAP).
     `control_source_prespecified_basis` gives the document and locator.
   - `effect_isolation`: does the endpoint isolate the treatment effect on the individual level [VP-A-111, VP-A-113]:
     unambiguous / not unambiguous / GAP.
   The row carries the flag EXTERNAL_CONTROL_CAUTION, stated with the full ICH E10 text: "Inability to control bias is the major
   and well-recognized limitation of externally controlled trials and is sufficient in many cases to make the design unsuitable."
   [VP-A-120] and "the potential persuasiveness of findings from externally controlled trials depends on obtaining much more extreme
   levels of statistical significance and much larger estimated differences between treatments than would be considered necessary
   in concurrently controlled trials." [VP-A-121] and "The inability to control bias restricts use of the external control
   design to situations in which the effect of treatment is dramatic and the usual course of the disease highly predictable."
   [VP-A-122]. All three passages are quoted whole. No source gives a number, so no numeric discount is applied [A-R15]. A
   single-arm result cannot be marked replicated on its own [A-R4]. Date answers follow A-ENG8 (both dates with locators and the
   number of days between them).
5. **A-R5. Risk-of-bias consistency.** RoB 2 overall = the highest concern among the five domains; when "some concerns" sit in
   several domains the reviewer may judge "high" with a written `overall_raised_reason` (RoB 2 Table 3, VP-A-010); the script
   rejects anything else. A RoB 2 judgement names the result assessed [VP-A-176] and the effect of interest (assignment or adherence).
   A non-randomized comparative row uses ROBINS-I: seven domains, levels low / moderate / serious / critical / no information,
   overall by Table 2 (VP-A-230 to VP-A-235). ROBINS-I V2 is a draft (VP-A-236) and is not applied.
6. **A-R6. Markets.** This skill covers the US and EU only. Another market is a [GAP], never a guess. Cite this scope as [A-R6].
7. **A-R7. Multiplicity.** Every trial row states `multiplicity_controlled`. A secondary result is interpretable only after the primary
   family shows an effect (FDA Multiple Endpoints guidance, VP-A-202); the script flags MULTIPLICITY_NOT_CONTROLLED and
   SECONDARY_AFTER_FAILED_PRIMARY.
8. **A-R8. Early stopping.** Every randomized row states `stopped_early_for_benefit`. A trial stopped early is flagged
   STOPPED_EARLY_FOR_BENEFIT with the full source text: "Truncated RCTs were associated with greater effect sizes than RCTs not
   stopped early. This difference was independent of the presence of statistical stopping rules and was greatest in smaller
   studies." [VP-A-221]. No numeric correction is applied [A-R15].
9. **A-R9. Hy's Law.** A liver signal carries the three Hy's Law questions (aminotransferase above 3xULN more often than control;
   bilirubin above 2xULN without raised ALP; no other cause), each true / false / GAP (FDA DILI guidance, VP-A-210 to VP-A-212).
   A potential case is flagged POTENTIAL_HYS_LAW_CASE with the full text: "Finding one Hy's Law case in the clinical trial database
   is worrisome; finding two is considered highly predictive that the drug has the potential to cause severe DILI when given to a
   larger population." [VP-A-213]. Whether a case is drug-induced is the reviewer's judgement.
10. **A-R10. No clinical go/no-go.** The script rejects text that calls data robust, approvable or of registrational quality, calls an
    effect clinically meaningful, or recommends a deal step; the seller's words go in `claim_quote`.
11. **A-R11. Replication status.** One of: replicated, not replicated, single study, not applicable, GAP. "replicated" and
    "not replicated" need `replication_ref` naming another register row: a completed study whose results are in the documents.
    "single study": no other completed study with results is in the documents. A registered, ongoing or planned study has no result:
    it never sets "replicated" or "not replicated"; name it in the basis as not yet reported. GAP: the documents do not show whether
    other studies exist. The label is a draft for the reviewer. (ENGINEERING RULE: house definitions; no published standard defines
    replication labels for a diligence register.)
12. **A-R12. One row per trial.** A trial is one row. All of its primary endpoints (co-primary or multiple primary) sit in that row,
    each with its result, because multiplicity is judged across the endpoints evaluated in one study [VP-A-200, VP-A-201]. RoB 2 is
    judged per result [VP-A-176]: `rob2` for the first primary result, `rob2_other_results` for each further one. A separate row is
    opened only for a distinct analysis: a pooled or integrated analysis across trials, an extension or later data cut, or a
    different population.
13. **A-R13. Rule ids in outputs.** As stated at the top of this section. A scope limit is cited by its rule id (for example
    [A-R6]), never as an owner ruling; the script rejects "owner ruling" as a basis. A skill file name (for example the
    governance, intake, method or grounding file) is never a citation: cite the A-GOVn, A-ENGn or A-Rn id that holds the rule;
    the script rejects a file name, and the words "ENGINEERING RULE" without an A-ENGn id, in register text. A passage id is cited
    only for what its registered text says (for example VP-A-241 defines a qualification opinion; it says nothing about a
    particular endpoint or indication).
14. **A-R14. [CHECK] and [GAP] never feed.** A value marked [CHECK] or GAP, or a disabled rule, is never used to compute, bound or
    describe another date, figure, label or window, even as context. Say what is blocked instead (for example: "replication cannot
    be labeled: the second trial's result is GAP"). The script rejects a replication label that rests on a row whose primary result
    is GAP, [CHECK] or absent.
15. **A-R15. No invented adjustments.** No discount, haircut, uplift, multiplier, correction factor or sensitivity step is applied
    or stated unless it comes from the inputs or a registered passage; a missing one is a named open item, not a row. The script
    rejects such numbers outside `claim_quote`.
16. **A-R16. No general knowledge.** A statement about a drug class, a mechanism class, a regulator's habits or a market that has no
    registered passage or input is left out or written as a question for the named clinical development reviewer. The same holds
    for evaluative or causal statements ("this puts the safety profile at risk", "early stopping shortens safety exposure"): a
    consequence is stated only as what a gap blocks (the field, label, flag or decision that cannot be completed, with its id) or
    as the words of a passage or input. The script rejects "puts ... at risk", "undermines", "jeopardizes" or "weakens" in
    register text that carries no id in the same field.
17. **A-R17. Who drafts risk of bias.** When the inputs carry a reviewer's draft, record it as supplied (`judged_by`
    "reviewer draft"). When they do not, the agent drafts each domain only from a fact quoted from the documents with its locator
    and labels it `judged_by` "agent draft" [step 4]. An agent draft gives `domain_basis`: for every domain, the quoted fact and its
    locator; the script rejects an agent draft with a domain level that has no quote or locator behind it. RoB 2 has three levels
    and no "no information" level [VP-A-008]: if any of the five domains has no quotable fact, `rob2` is GAP and the gap names the
    domains without a basis. For ROBINS-I a domain without reported data is "no information" [VP-A-233]. An agent draft is never
    shown as the reviewer's.
18. **A-R18. Flag wording.** Each flag is written with its rule id and, where the script's `flag_basis` gives passages, their full
    text, not a shortened paraphrase. The Flags column holds only flags the script raises; other observations go under Review notes.
19. **A-R19. Estimand.** The four ICH E9(R1) attributes (treatment, population, variable, population-level summary) are stated or
    GAP, and each intercurrent event has a strategy [VP-A-020 to VP-A-029].
20. **A-R20. Regulatory precedent.** US: first record `endpoint_type` from the trial documents: "surrogate", "clinical" or GAP.
    The FDA table lists surrogate endpoints (its columns: "Surrogate Endpoint", "Type of Approval Appropriate for" [VP-A-053]).
    A clinical endpoint (the documents name it as the clinical outcome itself, not a measure standing in for one) is recorded
    `surrogate_table_listed` false with the note "clinical endpoint", whether or not the table was opened. A surrogate endpoint is
    true or false against the table when it was opened in this run (say so, with the page date [VP-A-050]) and GAP when it was
    not. When the documents do not say which kind the endpoint is, `endpoint_type` is GAP and so is `surrogate_table_listed`.
    EU: "[CHECK] no EU surrogate endpoint table located (M12)" unless a qualification opinion [VP-A-240, VP-A-241] or an
    assessment report is cited.
21. **A-R21. Register shape.** The register carries buyer mode, unit, markets, failure_mode_screen, gaps, reviewer (null =
    UNSIGNED), clinical_go_no_go HUMAN ONLY, options (gap, option, effort, risk, recommended false) and decisions needed with the
    deciding role; shape in templates/register.schema.json. (Engineering basis: house format, anatomy v1.2 [A-ENG10].)
22. **A-R22. Probability benchmark screen (FM-01).** When a supplied plan, deck or model states a probability of success or approval,
    the FM-01 line always sets it beside every registered benchmark, each written with its own scope as registered: "The overall
    likelihood of approval (LOA) from Phase I for all developmental candidates over 2011–2020 was 7.9%." [VP-A-072]; the oncology
    rate "3.4%" [VP-A-074] from the sample described in VP-A-073. It records whether the supplied figure gives a reason (quoted, or
    "no reason given" with the document). Phase match [A-ENG9]: the benchmark matches when the supplied figure starts at the same
    phase as the benchmark (a 1a or 1b figure starts in phase I); otherwise the line says "not phase-matched" and names both
    starting phases. State: triggered when a phase-matched supplied figure is above the benchmark with no reason given; not
    triggered when it is at or below the benchmark, or above it with a stated reason; cannot tell when no registered benchmark is
    phase-matched (the "why" names the missing phase-matched benchmark as a GAP and routes probability to
    estimate-development-risk-and-timeline). Setting the figures side by side is the screen; it is not a computation and does not
    breach A-R14. The supplied figure is never adopted, adjusted or replaced [A-R15].
23. **A-R23. Route passages in the failure-mode screen.** A triggered or cannot-tell mode cites the library passages for every
    market and route the screen names. FM-04: a US accelerated approval cites the OIG finding [VP-A-160 to VP-A-163]; an EU
    conditional marketing authorisation cites its registered wording: "on less comprehensive clinical data than normally
    required, where the benefit of immediate availability of the medicine outweighs the risk inherent in the fact that additional
    data are still required." [VP-A-062], and the annual renewal [VP-A-063] when renewal is in question. A passage describes the
    route; it is a published pattern, not a verdict on the asset.

## Engineering rules (house rules; cite as [A-ENGn])
No published standard sets these; each has its reason in the grounding register under the same id.
1. **A-ENG1. Intake in one message.** All missing intake items are asked in one message; each item's consequence when missing is
   fixed in the intake table (items 1 to 5: ask, do not start; items 6 to 11: record "not yet set" and carry the stated GAP).
2. **A-ENG2. Company unit.** Each pipeline asset gets its own register, then a roll-up.
3. **A-ENG3. No clinical data.** A preclinical asset gets one gap row and the register stops there.
4. **A-ENG4. Listed but missing.** An item listed in a data room index and not provided is a gap naming the item.
5. **A-ENG5. No assumptions.** Never assume the product, indication, phase or market; never choose an estimand strategy the
   documents do not state (GAP).
6. **A-ENG6. Closed answer sets.** Screen states (triggered / not triggered / cannot tell), replication labels, prespecification and
   effect-isolation labels, multiplicity and early-stopping values are closed sets so no answer ends as a free-text maybe.
7. **A-ENG7. Weak sources.** A conference abstract is treated like a press release for A-R3 (the study behind VP-A-085 covers press
   releases; abstracts are added by analogy).
8. **A-ENG8. Dates.** A date the inputs do not give (a reference date, an as-of date, a first-patient date, a data cutoff) is GAP;
   it is never invented and never taken from the run date. When an answer compares two input dates, it states both dates with
   their locators and the number of days between them, counted from those two dates only; a structured `date_facts` entry lets
   the script compute the count and check the order. With either date GAP, no count is stated.
9. **A-ENG9. Benchmark phase match.** A benchmark matches a supplied figure only when both start at the same phase (sub-phases
   such as 1a and 1b sit in phase I; a combined phase such as 1/2 or 2/3 matches neither alone); a different therapeutic area is
   stated as such.
10. **A-ENG10. Register format.** Decision-ready section order (answer first, register, flag basis, review notes, failure-mode
    screen, options, decisions, open items) and the report_ref form CF-01.02.06.1.2:<row id> (anatomy v1.2).
11. **A-ENG11. Precedent by indication.** An acceptance for one indication or population is never read as acceptance for another
    (follows from VP-A-053 and VP-A-241; no source states it in those words).
12. **A-ENG12. Liver trigger words.** Any of ALT, AST, aminotransferase, transaminase, liver enzyme, liver injury, hepatotoxicity,
    bilirubin or DILI in the safety signals opens the Hy's Law questions [A-R9].
13. **A-ENG13. Detection questions.** The failure-mode detection questions are written for this skill; the finding each screens
    for is the sourced part of the library row.
14. **A-ENG14. Conduct worksheet.** The FM-09 worksheet's column set is the plugin's; its questions follow ICH E6(R3)
    [VP-A-190 to VP-A-194].

## Governance gates (cite as [A-GOVn]; the deciding role is stated only as written here)
1. **A-GOV1. Register sign-off.** A named clinical development reviewer signs the register (name and date); until then it is
   UNSIGNED and does not go to estimate-development-risk-and-timeline.
2. **A-GOV2. Clinical go/no-go.** Whether the clinical evidence supports going ahead: the named clinical development reviewer, with
   the BD head or investment lead for the deal. The register states no view [A-R10].
3. **A-GOV3. Hy's Law causality.** Whether a possible Hy's Law case is drug-induced: the clinical development reviewer with a safety
   physician.
4. **A-GOV4. Conduct finding.** Whether a data-integrity or conduct finding (FM-09) is a deal issue: the clinical development reviewer
   with the quality (GCP) lead.
5. **A-GOV5. Triggered modes.** Every mode marked triggered is reviewed by the clinical development reviewer before it appears in a
   summary.
6. **A-GOV6. High risk of bias and deal terms.** A "high" risk-of-bias judgement that would change a deal term: the clinical
   development reviewer, with the BD or investment lead for the deal term.
7. **A-GOV7. Release.** Release outside the buyer team (seller, regulator, investor committee): a named BD head or investment lead.
8. **A-GOV8. Conflict of interest.** When a cited analysis has industry-affiliated authors or the trial sponsor is the seller, the row
   says so; when authorship or funding is not stated, it is a GAP.
9. **A-GOV9. Confidentiality.** Data-room material stays inside the buyer's environment; a non-disclosure agreement may bar a
   connector lookup on confidential names, so check before any lookup.
10. **A-GOV10. Agent drafts.** Every risk-of-bias judgement marked "agent draft" is confirmed or changed by the named clinical
    development reviewer [A-R17].

11. **A-GOV11. A script stop is final.** The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from.
## Method anchoring
Name the standard behind each judgement in the row (RoB 2 or ROBINS-I domain, ICH E9(R1) estimand attribute, single-arm credibility check from the EMA reflection paper or the FDA draft external-control guidance (draft status stated), FDA Multiple Endpoints guidance, FDA DILI guidance (Hy's Law), ICH E6(R3) data-integrity and noncompliance clauses, FDA
surrogate table row). See references/method-standards.md. If no listed standard covers a judgement, say so and mark [CHECK].

## Connectors
- Literature (literature_search_literature, literature_find_trial, literature_grade_evidence,
  literature_check_retraction): locate a named publication; check retraction; CEBM grade is a design
  label, not a risk-of-bias judgement.
- ClinicalTrials.gov (search_trials, get_trial_details): the registered design and prespecified endpoints.
- VITAL Verify (qualify_source, check_claim, build_citation): admit a source and check a claim against a quoted passage.
- Navigator (catalogue_get): the competency row and its siblings.

## Quality bar
- 100% of rows: source or [CHECK]; absent fields GAP with consequence.
- 100% of failure modes (FM-01 to FM-09) screened and resolved; each triggered mode points to a row as CF-01.02.06.1.2:<row id>; script exit 0 (shape: templates/register.schema.json).
- The register carries failure_mode_screen, gaps, reviewer (null = UNSIGNED), clinical_go_no_go HUMAN ONLY, options (effort, risk, recommended false) and decisions needed with the deciding role.
- Estimand attributes stated or GAP; risk-of-bias basis quoted.
- Reviewer name and date on the register before it goes to skill B.
- Upstream: a signed mechanism register from assess-scientific-validity-and-moa recovers any row whose mechanism rationale is a GAP.
- Hand-off: the signed register is also the evidence behind skill G's differentiation claims (rows are cited by id) and a condition in skill H.
- Hand-off: the signed register also feeds evaluate-regulatory-pathway-and-legal-risk, which matches register rows to the criteria of each regulatory route.


A script stop is final [A-GOV11]. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from.

## Known limits
Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

Known-answer run v3: all seven pass-bar items met (see evals/known-answer/RESULTS_v3_2026-11-10.md at the plugin root). This is a test on constructed cases, not a practitioner review; the named reviewer still checks every output.
- The back-test on past deals: designed; not frozen; not run.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- A blind graded run of 0.3.1 against the sealed held-outs (archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin), sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199).
- Reviewer review (practitioner).
