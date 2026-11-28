---
name: estimate-development-risk-and-timeline
description: "Use when a signed-off clinical evidence register exists for a drug asset and the buyer (pharma business development or life-sciences investor) needs the probability of technical and regulatory success as a range, a timeline range, the three to five drivers that move them most, and the implications for the buyer's decision. US and EU only. Needs the register from review-clinical-data-quality. Not for revenue, price or deal value, and not for setting the final number (a person owns it). Inputs the engines require by name: start_phase, benchmark_key, range_method, duration_choice, benchmark_basis, duration_choice.key.chosen_by, duration_choice.reason, start_date, start_date_source, bounds_source."
metadata:
  level: CF04
  register_code: CF-01.02.06.1.3
  register_id: eddd38ad-fc9b-469f-8ace-d8d9e16e28b4
  version: "0.3.1"
  verb: estimate
  capability: CF-01.02.06 Target Evaluation & Due Diligence
  mission: CF-01.02.06.1 Scientific & Clinical Due Diligence
  agent: bd-due-diligence-lead
  atoms: [compare-against-criteria, rank-by-consequence, compose-draft]
  requires: [review-clinical-data-quality]
  feeds: [evaluate-regulatory-pathway-and-legal-risk, determine-commercial-viability]
  tools: [scripts/pos_chain.py, scripts/timeline_range.py, scripts/tornado_inputs.py, scripts/validate_estimate.py, scripts/bio_pinned_rows.json]
  tier: "Full (owner ruling 7 November 2026): the Full proof is the chain F -> A -> B; back-test designed; not frozen; not run. Known-answer tested in run v3: FAIL item 4"
  release_state: Draft
---

# Estimate development risk and timeline

## What competent output looks like
- The probability of technical success and of regulatory success as ranges, with the benchmark stated
  first and each adjustment tied to a stated reason and to a register row or failure mode.
- A timeline range whose headline is the cross-area spread (per phase the smallest and largest disease-area average, summed, plus the stated month adjustments), with the chosen stratum's own row shown inside it as the central reference, never as a single point and never as the headline [B-R9]. When the stratum reports no durations, the central reference is blocked until the owner chooses a duration row [B-R9].
- Sourced context for any stated FDA designation (effect on development or review time, with its 95% interval) beside the timeline, never applied by the script; a Wilson 95% interval beside each benchmark rate, never in the range.
- The assumed regulatory route and review months per market (US, EU) as a labelled deal-team assumption, and the approval years early, mid and late from the start date; these are the launch inputs read by the revenue and price skill (forecast-revenue-and-price-ranges). The review months sit inside the benchmark's last phase and are never added to the total.
- The three to five drivers that move probability and timing most, from the sensitivity result.
- Decision implications by buyer mode (BD: fit and deal-term implications such as milestones and
  contingent-value terms; investor: the next value inflection and the capital needed to reach it).
- The final number is marked UNSIGNED until a named person records it. No point estimate stands alone.
- EU approval probability is a stated [GAP]: the references hold no EU approval benchmark.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (one message, B-ENG9); confirm the register is signed off | none | agent asks; human supplies |
| 2 | Choose ONE benchmark stratum (phase, indication, modality, biomarker selection as patient preselection) (task 01) | references/benchmarks/ | agent drafts; human confirms the stratum |
| 3 | Chain the benchmark (task 02) | scripts/pos_chain.py | agent alone (script) |
| 4 | Propose adjustments, each with reason and reference; bounds only from the inputs or a cited rule, otherwise an open item (task 03; B-R19) | compare-against-criteria (criteria = register findings and failure modes) | agent drafts candidates; the team supplies bounds; human reviews every adjustment |
| 5 | Run ranges and sensitivity; build the timeline (task 04) | scripts/pos_chain.py, scripts/timeline_range.py, scripts/tornado_inputs.py; Navigator methods_risk_tornado cross-check | agent alone (script) |
| 6 | Rank drivers and state decision implications by buyer mode (task 05) | rank-by-consequence; compose-draft | agent drafts; human reviews |
| 7 | Write the estimate and validate it (task 06) | compose-draft (templates/estimate.md); scripts/validate_estimate.py | agent alone |
| 8 | Final number | none | human only |

## Rules (general, apply to every case; cite as [B-Rn])
Each rule has a stable id. Every rule, period, clock, threshold, scope limit or number stated in an output carries its id in brackets: a rule id below, a passage id (VP-B-...), an agent rule id (AG-n) or an input field with its locator. A statement that cannot carry an id is left out [B-R23]. Cite the id, never a file name: "governance.md", "intake.md", "the grounding register", "the benchmark file" or a bare "ENGINEERING RULE" label is not a citation; an engineering rule is cited by its B-ENGn id and a governance gate by its B-GOVn id (lists below) [B-R23]. Where a rule here differs from an agent rule, the rule here governs inside this skill [AG-31]; the differences that matter are named in the rule (B-R19 limits AG-4, AG-19 and AG-34 on who sets bounds; B-R9 on the timeline headline and the duration row).

1. **B-R1. Benchmark first.** The estimate starts from one published stratum (B1 tables, VP-B-010 to VP-B-014). Strata are not combinable (the
   source has no cross-cells), so every other asset attribute is an adjustment with a reason.
2. **B-R2. No adjustment without a reason and a reference.** Reason of a stated length; ref is a register row id
   or a failure-mode id. The script rejects anything else.
3. **B-R3. Direction.** A multiplier above 1 needs an upward basis tied to a register finding. A result above
   the benchmark needs a stated reason (failure mode FM-01).
4. **B-R4. Sensitivity on every adjustment; drivers come from it.** The output lists the overall mid without each adjustment. The three to five drivers are the adjustments (probability and month) in the sensitivity rows of this run, ranked by effect; nothing else is a driver. The choice of stratum is a decision [B-GOV1], not a driver, and another stratum's rate is never set against the chosen one as a "spread" [B-R1, B-R16]. A candidate that is an open item [B-R19] is not ranked. With fewer than three sourced adjustments the output lists those there are, or says "no driver: no adjustment has a sourced bound [B-R4, B-R19]".
5. **B-R5. Ranges, not points.** The probability's low, mid and high come from one benchmark row plus the adjustment bounds. They are not a confidence interval. With no probability adjustment low equals high: the output is flagged NO_RANGE [B-ENG7] and the estimate carries a gap naming the missing range. The timeline range follows B-R9.
6. **B-R6. Human owns the number.** `final_number` needs value, owner and date. Options are never recommended; the decider is named.
7. **B-R7. Scope and routes.** US benchmark only; EU probability [GAP]; other markets [GAP]. The reason to give for the EU [GAP]: the registered EU sources count opinions among applications, with withdrawals before and after a first opinion, a different denominator from the FDA approval-after-submission figure (VP-B-002, VP-B-032 to VP-B-034); adopting any EU basis would be a decision for the owner of the number [B-GOV5]. No peak sales, revenue, price or deal value in this skill. Route each request to its owner by name: a peak-sales range from analogs to determine-commercial-viability [AG-10]; revenue and price ranges, including peak-year revenue, to forecast-revenue-and-price-ranges [AG-9]; risk adjustment, discounting and deal value to the deal valuation capability, which is outside this plugin and not yet built ([GAP]).
8. **B-R8. Designations are context.** Designation effects (B13, VP-B-120 to VP-B-127) and the benchmark uncertainty band (B14, VP-B-130 to VP-B-133) are shown, never applied; a person may turn a designation row into a timeline adjustment with a reason. No registered population source gives a designation's effect on probability: [GAP] (VP-B-110, VP-B-111 are one program).
9. **B-R9. Timeline headline: the cross-area spread; the stratum row is the central reference.** The headline timeline is the wider range across the therapeutic areas: per remaining phase, the smallest and largest disease-area average duration (B1 Fig 17b, VP-B-014; the rows are fixed by B-ENG5), summed, plus the stated low and high month adjustments. The chosen stratum's own phase averages (averages over successful transitions, VP-B-003) plus the stated mid month adjustments are the central reference shown inside that range, never as a single point and never as the headline. range_method is area_spread; "stratum" is refused (owner decision recorded under this id). The spread's phases may come from different areas; each end's row and its duration n are shown, and an end that rests only on rows with duration n below the B-ENG1 threshold is flagged LOW_N_DURATION [B-ENG1]. When the rate stratum reports no durations, no duration is interpolated [B-R12] and no other row is used silently: the central reference and the mid approval year are BLOCKED until the owner chooses a duration row (`duration_choice` with the owner's name and reason) [B-GOV2]; the headline spread does not depend on that row and stays. Until then another row's total may appear only under "context_fallback", labelled context, and the choice of duration row is in the decisions table.
10. **B-R10. Route and review months are an assumption.** The assumed route and review months per market are the deal team's, labelled assumption, part of the benchmark's last phase and never added to the total; the context is the FDA review goals (VP-B-030) and the EMA assessment days (VP-B-031). Approval years are the start date plus the low, central-reference and high months [B-ENG4]; the start date comes from the inputs with its locator [B-ENG11].
11. **B-R11. Lead indication.** Recorded only: lead status affects approval (VP-B-112) but B1 does not split lead and non-lead programs (VP-B-113); it sets no number.
12. **B-R12. No interpolation.** A market, modality or indication cell (rates or durations) the source does not report is [GAP], never interpolated. A row the source reports but the benchmark file of this skill does not carry (for example a modality row of VP-B-012 outside the 23 strata) is stated as "reported by B1 (VP-B-012) but not carried in this skill's benchmark set [B-ENG12]"; it is not read from memory and not cited as B-R12.
13. **B-R13. Biomarker stratum and thin data.** The biomarker stratum is for patient preselection only, not for a program that evaluates a new biomarker (VP-B-061, VP-B-065). Outside oncology the biomarker and orphan strata rest on few data points (VP-B-064, VP-B-066): say so, and say that the caution sets no number and changes no range. The BIO rare-disease and chronic high-prevalence rows exclude oncology (VP-B-016, VP-B-017). Phase I rates may benefit from omission bias (VP-B-006): cite the passage when stating it.
14. **B-R14. US and EU timing apart.** FDA figures are goals, percentages and medians (VP-B-030, VP-B-080 to VP-B-082); EMA figures are averages in days (VP-B-090 to VP-B-095). Never add, average, subtract or compare them.
15. **B-R15. No combination method.** No registered source gives a method for combining factors (for example oncology and biomarker); B1 names the top contributing factors only (VP-B-068). Any combination is an adjustment with a reason and a reference. Cite this rule, not VP-B-068, for the statement that no combination method exists.
16. **B-R16. Other benchmarks are cross-checks.** Wong 2019 (B2) and the company-level benchmark (B3, VP-B-070 to VP-B-072) are shown beside B1, never mixed or averaged with it and never the asset's stratum.
17. **B-R17. SPIRIT is narrative only.** An incomplete pivotal protocol (B12, VP-B-100 to VP-B-102) is timeline-risk narrative for a person; never a stratum, discount or formula.
18. **B-R18. [CHECK] and [GAP] never feed.** A value marked [CHECK] or [GAP], or a disabled rule, is never used to compute, bound or describe another date, figure or window, even as context. Say what is blocked instead (for example "approval years blocked: no duration row chosen [B-R9]").
19. **B-R19. Bounds come from inputs or a cited rule.** Each adjustment's low, mid and high come from the inputs (the team's bound, cited as `bounds_source: "input:<locator>"`) or from a cited rule or passage (`B-Rn`, `VP-B-nnn`). The agent may draft a candidate adjustment (reason and reference) from a register finding or a triggered failure mode, but it does not invent the bounds: a candidate without sourced bounds is listed as an open item (what it would adjust, why, the bound the team must supply) and enters no chain, range or sensitivity row. A team bound whose own stated source is "no source", "unsourced" or similar is not a sourced bound: it is a candidate open item too. A candidate is never run through the scripts, even as a what-if, and no effect of it is stated; the open item names the bound and who supplies it [B-GOV4]. The scripts refuse a bounds_source that is missing, [CHECK], [GAP], the agent's judgement or self-declared unsourced (E_BOUNDS_SOURCE). This limits AG-4, AG-19 and AG-34 inside this skill.
20. **B-R20. No general knowledge.** A statement about a drug class, a regulator's habits, a market, or what the benchmark population includes (routes, designations, sponsors) is made only from a registered passage or an input; otherwise it is left out or written as a question for the named reviewer. Example: B1 registers no split by regulatory route, so the output says "the benchmark does not report rates by route [B-R20]", not what route the rates assume.
21. **B-R21. Passage ids.** Cite only passage ids in this skill's register (references/verbatim-passages.json) or skill A passages that this skill's references name (failure-modes.md). For any other upstream finding, cite the signed register row id (for example a liver signal in row R4) and name the skill that owns the reading; do not quote another skill's passages.
22. **B-R22. Where the benchmark loses programs.** A statement about which transition loses the most programs reads from `attrition_rank` in the pos_chain output (1 - rate for the chosen stratum's remaining transitions) and names the top transitions in that order.
23. **B-R23. Rule ids in outputs.** As stated at the top of this section. A scope limit is cited by its rule id (for example [B-R7]), never as an owner ruling; the validator rejects "owner ruling" as a basis, a file name used as a citation, a bare "ENGINEERING RULE" label and a threshold with no id in the same sentence. An owner or deciding role is named only as a B-GOVn gate states it.
24. **B-R24. Output shape.** estimate.json carries failure_mode_screen (every id in references/failure-modes.md), gaps (missing, why it matters), reviewer (null = UNSIGNED), options with recommended false, decisions_needed with the deciding role, and pointers CF-01.02.06.1.3:<path>; validate_estimate.py checks it against templates/estimate.schema.json.

## Engineering rules (no external source; cite as [B-ENGn])
Each is the plugin's own design choice, with its reason and gap in the grounding register row of the same id. State the id with the number, for example "LOW_N [B-ENG1]".
1. **B-ENG1. LOW_N = 100.** A benchmark transition with n below 100, or a timeline spread end that rests only on rows with duration n below 100, is flagged; the flag never changes a number. B1 says n should be taken into account (VP-B-005) but sets no threshold.
2. **B-ENG2. MIN_REASON = 15 characters** for an adjustment reason or an owner's duration-row reason.
3. **B-ENG3. Multiplier bounds.** 0 < low <= mid <= high <= 1.5; an adjusted rate is clipped at 1.0.
4. **B-ENG4. DAYS_PER_MONTH = 30.4375** (365.25 / 12), used only to turn range months into an approval year and source days into months for display.
5. **B-ENG5. Disease-area rows of the spread.** The B-R9 spread reads the Fig 17b disease-area rows only; all indications, rare and chronic, biomarker and modality rows are left out.
6. **B-ENG6. 95% level** of the Wilson interval beside each benchmark rate (z computed from VP-B-132).
7. **B-ENG7. NO_RANGE.** When low equals high the output is flagged and the estimate carries a gap naming the missing range.
8. **B-ENG8. Output format.** Decision-ready order (templates/estimate.md) and the estimate.json register checked against its schema [B-R24].
9. **B-ENG9. Intake.** All missing inputs are asked in one message; each missing input has a stated consequence; the estimate continues on what was supplied; a stratum, phase or market is never assumed; strata and populations are never merged.
10. **B-ENG10. Failure-mode ids** have the form FM-nn and are read from the failure-mode table of this skill, never hard-coded.
11. **B-ENG11. Dates.** A date the inputs do not give (a start date, an as-of date, a reference date) is [GAP], never invented and never taken from the run date. A start date carries its input locator (`start_date_source: "input:<locator>"`); without it no approval year is computed.
12. **B-ENG12. Benchmark set.** The benchmark file carries 23 strata pinned to the B1 tables (VP-B-010 to VP-B-014); a B1 row outside them is named as not carried, never filled.
13. **B-ENG13. Validator patterns.** The banned-form phrase lists of validate_estimate.py are house patterns, tested with the phrasings found in review and with near misses that must pass.
14. **B-ENG14. Borrowed rules carry the owner's id.** A limit, age, window, period, counting convention or decider that another skill, a shared atom or a script owns is stated only with its owner's id in the same sentence: how months or days are counted with B-ENG4, E-ENG2 or C-ENG1; a review window or clock with its VP-B passage or D-ENG2; a sample threshold with B-ENG1; who decides with its B-GOV id. A statement that cannot carry the owner's id is left out. Reason: run v3 B-HO-04 and B-KA-02 stated "n of 100 or more on every transition" and "LOW_N is an ENGINEERING RULE" with no rule id (results_v3 B.md) (validator E_BORROWED_ID, B-R23).

## Governance gates (cite as [B-GOVn]; the deciding role is named only as written here)
1. **B-GOV1. Benchmark stratum.** BD head or investment lead, advised by the development reviewer.
2. **B-GOV2. Duration row for the central reference** when the rate stratum reports no durations [B-R9]. BD head or investment lead, advised by the development reviewer.
3. **B-GOV3. A designation effect used as a timeline adjustment** [B-R8]. BD head or investment lead, advised by the regulatory reviewer.
4. **B-GOV4. Every adjustment and its bounds** [B-R19]. BD head or investment lead supplies or confirms the bounds.
5. **B-GOV5. The final probability and timeline number** [B-R6]. The named owner of the number (BD head or investment lead): value, owner and date recorded; UNSIGNED until then.
6. **B-GOV6. Bid, price, milestones or contingent terms.** BD head or investment lead; the skill gives options only.
7. **B-GOV7. Release outside the buyer team.** BD head or investment lead, after the reviewer signs.
8. **B-GOV8. Reviewer signature.** A named development or regulatory reviewer signs; the register reads UNSIGNED until reviewer name and date are present.
9. **B-GOV9. Conflicts of interest.** A cited benchmark with industry-affiliated authors is labeled as such.
10. **B-GOV10. Confidentiality.** Data-room material and the buyer's valuation stay inside the buyer's environment.

## Method anchoring
Benchmarks: BIO/Informa/QLS 2021 (B1). Designation context: Brown et al. 2022 (B13). Benchmark uncertainty: Wilson interval, NIST e-Handbook (B14). Name the benchmark figure and page in the output. Adjustments cite the signed register row (the RoB 2, estimand or
precedent finding behind them); skill A's passage ids are cited only where this skill's references name them [B-R21]. See references/method-standards.md. If no source covers a judgement, say so and mark [CHECK].

## Connectors
- Navigator methods_risk_tornado / methods_scenario: replay the product formula from scripts/tornado_inputs.py as a cross-check. They score only inputs a person supplied.
- Navigator value_range: store the signed low / mid / high range on a draft; a point estimate is refused.
- VITAL Verify (qualify_source, check_claim): any new benchmark source.
- Literature search: locate a publication the team cites for an adjustment.

## Quality bar
- Every adjustment: reason, reference, sourced bounds (B-R19), sensitivity.
- Every rule, period, threshold, scope limit or number in the output carries its id [B-R23]; ids, never file names; engineering rules as B-ENGn, gates as B-GOVn.
- Script exit 0 for chain, timeline and validate_estimate.py; tornado payload replays to the same number.
- Every failure mode in references/failure-modes.md screened; gaps and reviewer present; every option recommended false.
- UNSIGNED shown until the owner is named.
- Open [CHECK] and [GAP] items, decisions (with decider) and next skill listed at the end.
- Upstream: the class precedent and evidence-chain flags in a signed mechanism register (assess-scientific-validity-and-moa) are inputs a person weighs when reading an adjustment; they set no number.
- Hand-off: the ranges are a condition in determine-commercial-viability (expected launch timing).
- Hand-off: the ranges feed evaluate-regulatory-pathway-and-legal-risk (route options refine the timeline assumption; they do not replace these numbers).


**B-GOV11.** A script stop is final. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from. The development timeline headline is the wider range across the therapeutic area; the single benchmark row is the central reference inside it [B-R9].

## Known limits
Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

Known-answer run v3 did not meet every pass-bar item (see evals/known-answer/RESULTS_v3_2026-11-10.md at the plugin root). Failed items:
- Item 4, unsourced statements: some outputs state a threshold or label a range without its rule id. Example of the pattern: the low-sample flag given as "n below 100", or a cross-area composite timeline range marked only as an engineering rule, with no [B-Rn] id beside it. Check that every threshold and range carries an id; treat any that does not as unverified.
- The timeline headline is the wider range across the therapeutic area, with the benchmark row as the central reference [B-R9]. Fixed; not yet re-tested on blind cases.
- The back-test on past deals: designed; not frozen; not run.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

## Not covered

- A blind graded run of 0.3.1 against the sealed held-outs (archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin), sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199).
- Reviewer review (practitioner).
