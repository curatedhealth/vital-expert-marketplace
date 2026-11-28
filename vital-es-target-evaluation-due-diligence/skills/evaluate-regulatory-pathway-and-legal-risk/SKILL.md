---
name: evaluate-regulatory-pathway-and-legal-risk
description: "Use when the clinical evidence register is signed off, the probability and timeline ranges exist, and the exclusivity register exists, and the buyer (pharma business development or life-sciences investor) needs the US and EU regulatory routes open to a drug asset (standard, priority or accelerated assessment, accelerated approval or conditional authorisation, exceptional circumstances) with precedent and confirmatory obligations, plus a legal-and-regulatory risk register: gaps between public statements and the regulatory record, manufacturing and inspection history including contract manufacturers, data integrity and compliance exposure, litigation. US and EU only; EU pharma reform is not yet law. Never gives a legal opinion or chooses the route (humans do). Not for revenue or deal value, not for patents (use assess-ip-portfolio-and-freedom-to-operate). Inputs the engines require by name: ranges_ref, exclusivity register ref, buyer_mode, unit, markets."
metadata:
  level: CF04
  register_code: CF-01.02.06.3.3
  register_id: a45deb7a-48d3-4e8f-a942-f25bb8c0c605
  version: "0.3.1"
  verb: evaluate
  capability: CF-01.02.06 Target Evaluation & Due Diligence
  mission: CF-01.02.06.3 Financial & Legal Due Diligence
  agent: bd-due-diligence-lead
  atoms: [extract-requirements-from-source, compare-against-criteria, classify-text-labels, rank-by-consequence, compose-draft]
  feeds: [determine-commercial-viability]
  tools: [scripts/validate_pathway.py, references/rules/pathway-rules.json]
  tier: "Full (owner ruling 7 November 2026): the Full proof is the chain F -> A -> B; this skill uses the Standard proof, its known-answer set. Known-answer tested in run v3: FAIL item 4"
  requires: [review-clinical-data-quality, estimate-development-risk-and-timeline, assess-ip-portfolio-and-freedom-to-operate]
  release_state: Draft
---

# Evaluate regulatory pathway and legal risk

## What competent output looks like
- A pathway map for each market in scope (US, EU): each candidate route (standard; priority review, fast track,
  breakthrough or accelerated approval; accelerated assessment, PRIME, conditional authorisation or
  exceptional circumstances) with every criterion of the route assessed as met, not met or a gap, each "met"
  tied to a row of the clinical evidence register, plus precedent (sourced, or a stated gap) and the confirmatory
  or specific obligations the route carries.
- The route's review clock where the references verify one, with its basis: the US PDUFA VII goals by application
  type (10 or 6 months of the 60-day filing date for an NME NDA or original BLA; 10 or 6 months of receipt for a
  non-NME original NDA) for applications received inside the PDUFA VII window [D-R14], and the EU 150 or 210 days
  excluding clock stops. Elsewhere the clock is a [CHECK] [D-R17].
- A legal-and-regulatory risk register: where public statements and the regulatory record differ, manufacturing
  and inspection history including contract sites, data integrity and compliance exposure, litigation (carried
  from the exclusivity register). Each row has a source or [CHECK].
- An obligations screen for each market: manufacturing readiness (methods, facilities, controls, comparability
  after a process change), REMS, and pediatric assessments or the orphan exemption (US); the paediatric
  investigation plan and risk-minimisation measures are asked for in the EU and stay [CHECK].
- Options to close each gap with effort, risk and who decides (recommended false on every option), and a
  ranking-stability line: does the order of the top three risks change if any one open gap resolves either way.
- Absent evidence is a GAP with the consequence stated. Never "unknown".
- Draft guidances are marked DRAFT wherever used. EU pharma reform is not yet law: current rules are used and
  reform changes are flagged.
- The route choice and the legal opinion are marked HUMAN ONLY. The output states no regulatory outcome as certain.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md; the output cites [D-R31]): confirm the three upstream outputs; buyer mode, unit, markets, documents | none | agent asks; human supplies |
| 2 | List candidate routes per market with their criteria (task 01) | references/rules/pathway-rules.json; references/markets/ | agent drafts; human reviews |
| 3 | Match register findings to each criterion (task 02) | compare-against-criteria (state set: met / not met / gap) | agent drafts; human reviews every "met" |
| 4 | Precedent and confirmatory obligations per route (task 03) | extract-requirements-from-source; connectors | agent drafts; human reviews |
| 5 | Compare public statements with the regulatory record (task 04) | classify-text-labels (match / no match / contradicts); extract-requirements-from-source | agent drafts; human reviews |
| 6 | Manufacturing readiness, inspection, data integrity, REMS, pediatric and compliance exposure (task 05) | extract-requirements-from-source; connectors | agent drafts; counsel reviews |
| 7 | Litigation and legal risk, questions for counsel; rank by consequence (task 06) | rank-by-consequence | agent drafts; counsel reviews |
| 8 | Validate and write the map and register (task 07) | scripts/validate_pathway.py; compose-draft with templates/pathway-and-risk.md | agent alone (script) |
| 9 | Route choice; bid, price or term decisions; sign-off of the register | none | human only |
| 10 | Legal opinion on any exposure, compliance position or dispute | none | human only (counsel) |

## Rules (general, apply to every case)
Each rule has a stable id. Cite it in brackets, for example [D-R7]. Engineering rules (this skill's own conventions, with
no published source) are D-ENGn; governance gates (who decides) are D-GOVn. An output cites the id, never a file name and
never the bare words "ENGINEERING RULE" [D-R10]. Where a rule here differs from an agent rule (AG-n), this skill's rule
governs inside this skill [AG-31]; the output then cites the skill rule, not the agent rule.

1. **D-R1 Upstream first.** A signed clinical register (skill A), ranges (skill B) and an exclusivity register
   (skill C) must exist. The script rejects a map without them (E_UPSTREAM). The route list refines B's
   timeline assumption; it does not replace B's numbers.
2. **D-R2 Every criterion assessed.** A route is a candidate only with all its criteria assessed; "met" needs
   evidence from the register. A criterion you cannot assess is a gap, not a guess.
3. **D-R3 Press release is not the record.** A claim in a press release, deck or abstract is compared with the
   regulatory record (complete response letter, review document, minutes). No record supplied is a GAP that
   names the consequence.
4. **D-R4 Drafts are marked; the statute comes first.** The January 2025 and December 2024 accelerated approval
   guidances are drafts; a route that cites them sets draft_basis_acknowledged. The confirmatory-study rule rests on
   21 U.S.C. 356(c)(2)(D) (FDA may require the study underway before approval, VP-D-112); an accelerated-approval
   candidate notes the expedited-withdrawal risk of 356(c)(3) (VP-D-113).
5. **D-R5 Nothing certain.** No "will be approved", no "is compliant", no "unknown". The script rejects such text
   [D-ENG4].
6. **D-R6 Reform.** Every EU route carries a note that the EU pharma reform is not yet law and current rules are used.
7. **D-R7 Markets.** US and EU only. Another market is a [GAP]. Cite this scope as [D-R7].
8. **D-R8 US clocks name their basis.** Every US clock states the application type and the point it runs from (60-day
   filing date or receipt, VP-D-100 to VP-D-103); the script rejects a clock without them (E_CLOCK_TYPE).
9. **D-R9 Options, not choices.** Every option has recommended false; text that recommends a route or reads a
   designation as approval is rejected (E_RECOMMENDATION). The ranking-stability line is required (E_RANKING).
10. **D-R10 Ids in outputs, never file names.** Every rule, period, clock, threshold, counting convention, scope limit,
    governance gate or number stated in an output carries its id in brackets in the same sentence or in the table
    header: a rule id (D-Rn, D-ENGn, D-GOVn, RL-nn, AG-n), a passage id (VP-D-...) or an input field or document. A
    statement that cannot carry an id is left out. A file name (governance.md, intake.md, the rules file, the script)
    is not a citation; "ENGINEERING RULE" without its D-ENGn id is not a citation; a scope limit is never an "owner
    ruling" (E_RULE_ID, E_FILE_CITATION, E_UNCITED_CLOCK).
11. **D-R11 [CHECK] and [GAP] never feed anything.** A value marked [CHECK] or [GAP] is never used to compute, bound or
    describe another date, figure or window, even as context or labeled "not adopted". Say what it blocks instead.
    Example: when the agreement period of a US clock is [CHECK], no goal date is computed; the goal-date cell says
    "[CHECK] blocked: the agreement for this receipt date was not read" (E_CHECK_FEEDS). A date the inputs do not give
    (a receipt, reference or as-of date) is a [GAP]; it is never invented and never taken from the date of the run.
12. **D-R12 No estimates.** This skill states no delay, sensitivity, uplift, haircut, multiplier or probability as a
    number. A record deficiency that needs new work is carried as a gap; the delay belongs to
    estimate-development-risk-and-timeline (E_ESTIMATE).
13. **D-R13 No unsourced glosses or general knowledge.** A statement about how a route, designation, meeting view or
    agency act relates to a review clock, an approval or a final action (for example "does not shorten the clock",
    "is not a final agency action", "is not an approval route", "can change during review") carries a passage id, a
    rule id or [CHECK] in the same sentence, or is left out (E_UNSOURCED_GLOSS). A claim about a drug class, a
    regulator's habits or a market with no registered passage or input is left out or written as a question for the
    named regulatory reviewer [D-GOV8]. Registered support for common points: the sponsor requests a fast track or
    breakthrough designation and FDA determines within 60 calendar days of the request whether the criteria are met
    (VP-D-114, VP-D-115; EU designations: [CHECK]); an action letter that is not an approval sets out the deficiencies
    (VP-D-106); if FDA determines a REMS is necessary and informs the applicant, a proposed REMS is submitted with the
    application (VP-D-130, initial approval only). No passage says what a REMS does to uptake, sales, prescribing or
    access: such a point is [CHECK] or a question, even with VP-D-130 cited (E_REMS_EFFECT).
14. **D-R14 The PDUFA VII period is keyed to receipt.** The PDUFA VII goals apply to NME NDAs and original BLAs
    received from 1 October 2022 through 30 September 2027 (VP-D-105) and to submission cohorts of each fiscal
    year (VP-D-107, VP-D-108). The test is the date the application is received, never the goal date. An application
    received inside the window keeps the PDUFA VII goal even when its goal date falls after 30 September 2027. An
    application received after it has agreement [CHECK] and no goal date [D-R11]; no receipt date is a [GAP]. A
    non-NME NDA's cohort is read as its fiscal year of receipt [D-ENG1] (the letter does not define cohort further).
    A goal date, where computed, follows D-R24 (E_PDUFA_PERIOD).
15. **D-R15 A record deficiency is carried to every route that relies on the evidence.** When the regulatory record
    (complete response letter, refusal, minutes) names a deficiency in the evidence (for example a request for a new
    trial), the risk row sets evidence_deficiency true and every candidate or cannot_tell route lists it in
    open_record_deficiencies, including expedited and accelerated routes; whether the route's own criteria can still
    be met is a gap for the regulatory reviewer. No delay is estimated [D-R12] (E_DEFICIENCY_CARRY).
16. **D-R16 What a row must state for met, not met or gap.** Every state quotes or restates the row fact it rests on
    (evidence_states, W_MET_BASIS).
    - **Facts about the condition or the product's status** (serious condition; no available or authorised therapy;
      not yet authorised in the EU; confirmatory study underway): met when a row states the fact.
    - **Criteria that read the evidence** (potential to address an unmet medical need; significant or substantial
      improvement; comprehensive data likely after authorisation; fulfils an unmet medical need): met as a
      register-based reading when a row states the evidence the criterion reads. Potential to address an unmet
      medical need (FT2, PM3): a row stating the unmet need (no available therapy for a serious condition is an unmet
      need, VP-D-007) and a row with the drug's own nonclinical, mechanistic, pharmacologic or clinical activity data
      (VP-D-008). Improvement (PR2, BT2): a row comparing the drug with existing therapy or standard care; a single-arm
      result with no comparator is a gap. Comprehensive data likely after authorisation (CM2): a row stating a planned,
      funded or running study. Fulfils an unmet medical need (CM3, PM2): a row stating no authorised treatment for the
      condition; where an authorised therapy exists, a row comparing with it [D-ENG7]. The cell says "register-based
      reading; the agency decides; the regulatory reviewer confirms [D-GOV7]" and does not say what size of effect is
      significant, because no registered passage does.
    - **The agency's own decision** (AS1, the CHMP decides major interest): met only on the agency's document.
    - **Not met** when a row states a fact opposite to what the criterion requires: no confirmatory study registered or
      underway against AA3 (written with the statute's words: FDA may require it underway before approval or within a
      specified time after, VP-D-112); a funded or running study designed to give comprehensive evidence against the
      EX1 ground that comprehensive evidence cannot be provided (VP-D-030); an input stating that a non-clinical part of
      the dossier is the incomplete part against CM5 (VP-D-029).
    - **Gap** when no row speaks to the fact or a row is silent on part of it. The absence of a stated ground is a gap,
      never not met. A fact inferred from another fact (for example "not yet authorised" inferred from "Phase 3
      funded") is a gap.
17. **D-R17 Routes without a verified clock.** Where the rules file has no verified clock for a route (fast track,
    breakthrough, accelerated approval, PRIME, conditional authorisation, exceptional circumstances), the clock cell
    reads "[CHECK] (no verified clock in the references)" and nothing else about timing; no months or days are given
    (E_NO_CLOCK), and how the route relates to another clock is not described [D-R13].
18. **D-R18 Register completeness.** Every failure mode (RL-01 to RL-05) is screened; every gap has missing and
    why_it_matters; at least one question for counsel; the verified obligations-screen items for the markets in scope
    are answered; the register carries failure_mode_screen, gaps and reviewer and matches templates/pathway.schema.json.
19. **D-R19 Flags, not findings of violation.** A data-integrity or CGMP observation is flagged against the requirement
    quoted in the passage that matches the conduct (VP-D-070 quotes § 211.68 backup data, §§ 211.100 and 211.160
    documentation at the time of performance, § 211.180 retention as original records, true copies or accurate
    reproductions, §§ 211.188 and 211.194 complete data, §§ 211.22, 211.192 and 211.194(a) review; VP-D-071 ALCOA). The
    output says what the passages leave open (for example whether a re-keyed or transcribed record counts as a true copy) and never
    concludes a violation (E_LEGAL_CONCLUSION).
20. **D-R20 Context statistics are context.** Published frequencies of gaps between press releases and letters
    (VP-D-050, VP-D-080 to VP-D-082) are cited as context on how often such gaps occur; the output says they show
    nothing about this seller's intent or conduct. The finding for this seller rests only on its own statement and
    record.
21. **D-R21 Inspection database limits in words.** When a public inspection database is used, or the absence of an
    entry is noted, the output states in words that the database leaves out pre-approval inspections and inspections
    waiting for final enforcement action (VP-D-061) and cannot be used to count all inspections (VP-D-062), so an
    absent entry does not show that no inspection took place (E_INSPECTION_ABSENCE). A list of all inspections or of
    non-disclosed inspections can be requested under the Freedom of Information Act (VP-D-065).
22. **D-R22 Disposition follows the criteria.** not_eligible: a criterion is not met and the sponsor cannot close it
    before approval (EX1; the CM5 scope condition). candidate: no such criterion is not met; gaps are allowed, each with
    its consequence [D-R28]; a not-met criterion the sponsor can still close before approval (AA3, AS2; rules file
    closable_before_approval) is named in the row as an open condition. cannot_tell: the reading of a criterion or a
    scope condition is for the regulatory reviewer to settle, or every criterion is a gap. A route is never kept as a
    candidate because it is the seller's plan (E_DISPOSITION).
23. **D-R23 Passage content in words.** When the output relies on a passage's figures, limits or standard, it states
    them in words in the same row, not by id alone: of 30 conditional authorisations granted to 30 June 2016, 11 were
    converted, 2 withdrawn for commercial reasons and 17 still conditional, a historical count and not a forecast for
    this asset (VP-D-028); the surrogate endpoint table is not a replacement for discussion with the CBER or CDER
    review division (VP-D-040); a BLA is approved on a demonstration that the product is safe, pure and potent and that
    the facility meets standards designed to assure it continues to be safe, pure and potent (VP-D-121); comparability
    means highly similar with no adverse impact on safety or efficacy, not identical (VP-D-123); the database limits of
    D-R21.
24. **D-R24 Filing date and goal date arithmetic.** For an NME NDA or original BLA the review clock begins at the end of
    the 60-day filing review period that begins on the date of receipt (VP-D-109); the 60-day filing date is the date
    60 days after receipt (VP-D-140 for NDAs; the same count for an original BLA [D-ENG2]). The goal date is the start
    point (60-day filing date, or receipt for a non-NME original NDA) plus the goal months, same day number [D-ENG3].
    Compute it only from a receipt date (actual or planned) given in the inputs and inside the PDUFA VII window
    [D-R14, D-R11]. Write it as "arithmetic on a performance goal, not a guarantee, an action date or a forecast"
    [D-R30]. Add three months only when an input states that a major amendment was submitted (VP-D-104); otherwise say
    a major amendment may extend the goal date by three months. A seller's date that differs from the arithmetic is
    flagged against the passages. The filing date is arithmetic, not a statement that FDA has filed the application
    (E_GOAL_ARITHMETIC).
25. **D-R25 Probability requests.** When a request or a seller statement asks for a probability of approval,
    designation or conversion, the output gives none [D-R12] and says in words: "No registered source supports a
    probability for this asset; the judgement is left to the named regulatory reviewer [D-GOV8]; numeric probability
    and timeline ranges belong to estimate-development-risk-and-timeline [D-R1]."
26. **D-R26 Statement versus record: label and quotes.** Each statement-versus-record row carries a comparison label
    (matches, not_in_record, contradicts, record_not_supplied [D-ENG5]). A "contradicts" or "not_in_record" row quotes
    the public statement and the record word for word, with their locations (statement_quote, record_quote), and notes
    that the letter is redacted where it is (VP-D-053); a paraphrase is not enough (E_QUOTE).
27. **D-R27 Failure-mode states rest on supplied documents.** triggered: a supplied document shows the mode (RL-01: a
    supplied record differs from a public statement). cannot tell, with a gap: the document needed is not supplied
    (RL-01 when no regulator record is supplied) [D-R3]. not triggered: with a written reason (E_FM_STATE).
28. **D-R28 Every gap states its consequence.** Each criterion gap, gap row and obligations-screen gap says what stays
    open until it closes: which criterion or route cannot be relied on, and who closes it. No delay number [D-R12]
    (E_GAP_CONSEQUENCE, E_GAP_FIELDS).
29. **D-R29 Confirmatory study status beside the withdrawal risk.** For accelerated approval the confirmatory block
    states the supplied status facts of the study (protocol, sites, enrollment against target, funding) in the same
    cell as the expedited-withdrawal ground for a required study not conducted with due diligence (356(c)(3)(A)(i),
    VP-D-113) and the study conditions set not later than approval (VP-D-111). Whether the facts meet the due-diligence
    condition is for the regulatory reviewer and counsel [D-GOV1, D-GOV2]; the output does not decide it.
30. **D-R30 Clocks are goals.** Every clock cell says in words what the clock is: US, a performance goal FDA aims to meet
    for 90 percent of applications (VP-D-100 to VP-D-103), not a guarantee; EU, up to 210 days not counting clock stops
    (VP-D-022), or 150 days if the CHMP agrees to a justified request (VP-D-021).
31. **D-R31 Intake.** Missing items are asked for in one message [AG-1]. When no one can answer during the run, the
    output lists the questions and continues only on what was supplied; each missing item is a [GAP] with its
    consequence [D-R28] and no assumption fills it [D-R11]. Inputs are cited by document and field, not by file name.

## Engineering rules (this skill's conventions; no published source)
- **D-ENG1** A non-NME NDA's PDUFA VII submission cohort is the fiscal year of receipt (reading of VP-D-107, VP-D-108).
- **D-ENG2** The 60-day filing date of an original BLA is counted as for an NDA: the date 60 days after receipt
  (VP-D-140 is written for NDAs; VP-D-109 covers both).
- **D-ENG3** Adding months to a date: the same day number that many months later; if that month has no such day,
  its last day.
- **D-ENG4** The validator's phrase lists (certainty, recommendation, gloss, estimate, violation, context statistics,
  inspection absence, file citation, uncited clock, REMS effect) are forms found in test runs, with near misses that
  must pass; no published list exists.
- **D-ENG5** Closed sets: dispositions, criterion states, comparison labels, failure-mode states, risk categories and
  obligations-screen states.
- **D-ENG6** Output order and fields: answer first in three lines, register, options with effort, risk and who decides
  (recommended false), ranking stability, decisions needed, open items.
- **D-ENG7** "Unmet medical need" in the EU criteria (CM3, PM2) is read with the US definition (VP-D-007) until the EU
  definition (Regulation (EC) No 507/2006, Article 4(2)) is registered; the reviewer confirms [D-GOV7].
- **D-ENG9** Borrowed rules carry the owner's id: A limit, age, window, period, counting convention or decider that another skill, a shared atom or a script owns is stated only with its owner's id in the same sentence: how months are counted with B-ENG4 or E-ENG2; a source-age limit with G-ENG4; who decides with its D-GOV id. This skill's own clocks keep their ids (D-ENG2, D-ENG3; validator E_UNCITED_CLOCK). A statement that cannot carry the owner's id is left out. Reason: run v3 D-KA-15 stated "60-day filing date ... (receipt plus 60 calendar days)" with no passage or rule id; the same pattern applies to conventions borrowed from B, E and G (validator E_BORROWED_ID, D-R10).

## Governance gates (who decides; cite the id, never the file)
- **D-GOV1** Route choice in each market: the named regulatory reviewer with the BD head or investment lead.
- **D-GOV2** Any legal opinion (compliance position, exposure from a dispute, adequacy or enforceability of a
  representation, effect of a warning letter): the named counsel.
- **D-GOV3** Materiality of a gap or risk in a deal term: the BD head or investment lead, with counsel.
- **D-GOV4** Whether a draft guidance is treated as the working expectation: the named regulatory reviewer.
- **D-GOV5** Release of the map outside the buyer team: the BD head or investment lead.
- **D-GOV6** Sign-off: the named regulatory reviewer signs the pathway map and the named counsel signs the legal rows;
  the output is UNSIGNED until then.
- **D-GOV7** Whether a "met" drawn from a register-based reading stands: the named regulatory reviewer.
- **D-GOV8** Judgements no registered source covers (how a regulator will read a dataset; the likelihood of approval,
  designation or conversion): marked [CHECK] and left to the named regulatory reviewer.

## Method anchoring
Name the criterion id (for example CM3) and the passage id (VP-D-...) or source id (R1 to R30) beside every
assessment. Judgements no listed source covers (for example how a regulator will read a given dataset)
are marked [CHECK] and left to the named regulatory reviewer [D-GOV8].

## Connectors
- FDA Drugs@FDA, FDA Surrogate Endpoint Table, EMA EPAR and medicine pages: precedent and endpoint history (read-only; the date read is recorded).
- FDA Warning Letters page, FDA Data Dashboard, EMA EudraGMDP database: inspection and certificate history of named sites (leads; read the document before relying on it).
- ClinicalTrials.gov (search_trials, get_trial_details): confirmatory trials registered and their status.
- VITAL Verify (qualify_source, check_claim, build_citation): admit a source and check a claim against a quoted passage.
- Navigator (catalogue_get): the competency row and its siblings.

## Quality bar
- 100% of routes: every criterion assessed; candidates carry a sourced precedent or a gap; confirmatory or obligation block present where the route needs one.
- 100% of risk rows: source or [CHECK]; statement-versus-record rows carry both references.
- 100% of rules, periods, clocks, conventions, gates and numbers in the output carry an id, never a file name [D-R10];
  no unsourced gloss [D-R13]; no value computed from a [CHECK] or [GAP] [D-R11]; every record deficiency carried to
  every open route [D-R15]; every gap states its consequence [D-R28]; every computed date follows D-R24.
- All five failure modes (RL-01 to RL-05) screened; every verified obligations-screen item for the markets in scope
  answered; options and ranking stability present; script exit 0.
- legal_opinion and route_choice show HUMAN ONLY; status UNSIGNED until a named reviewer signs [D-GOV6].
- Open [CHECK] and [GAP] items, decisions (with decider) and the hand-off to the buyer's deal team listed at the end.


**D-GOV9.** A script stop is final. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from. **D-ENG8.** Each litigation row carries a source, a forum and a status, or [GAP] on the missing field.

## Known limits
Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

Known-answer run v3 did not meet every pass-bar item (see evals/known-answer/RESULTS_v3_2026-11-10.md at the plugin root). Failed items:
- Item 4, unsourced statements: some outputs state a counting convention or a general rule without a rule id. Example of the pattern: a filing date computed as receipt plus 60 calendar days, with the counting rule stated but no id. Check that each date computed from a convention names the rule behind it.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- A blind graded run of 0.3.1 against the sealed held-outs (archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin), sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199).
- Reviewer review (practitioner).
