---
name: evaluate-market-opportunity-and-competitive-position
description: "Use when a buyer (pharma business development or life-sciences investor) needs the market picture of a drug asset, or of each pipeline asset of a company, in the US and EU: patient population (incidence or prevalence with source, year and geography), diagnosed and treated shares where sourced, unmet need, current standard of care, competing marketed products and pipeline with dated sources, and the asset's differentiation against its target product profile, each claim tied to the clinical evidence register and the mechanism register. Produces a market register. States no peak-sales, price, coverage or access figure (the viability skill builds a sales range from analogs; price, coverage and access come from the Market Access pack and are a gap until it is Released). Not for valuation, not for revenue and price ranges (use forecast-revenue-and-price-ranges), not for markets other than the US, the EU, DE, FR, IT, ES and UK. Inputs the engines require by name: reference_date, asset, markets[].market.name."
metadata:
  level: CF04
  register_code: CF-01.02.06.2.1
  register_id: 53b7ff7c-ff72-4f67-82d1-af0dffc3eacc
  version: "0.3.1"
  verb: evaluate
  capability: CF-01.02.06 Target Evaluation & Due Diligence
  mission: CF-01.02.06.2 Commercial & Market Assessment
  agent: bd-due-diligence-lead
  atoms: [extract-requirements-from-source, compare-against-criteria, compose-draft]
  feeds: [determine-commercial-viability]
  tools: [scripts/market_check.py, scripts/validate_register.py]
  tier: "Full (owner ruling 7 November 2026): the Full proof is the chain F -> A -> B; this skill uses the Standard proof, its known-answer set. Known-answer tested in run v3: FAIL item 4"
  requires: [review-clinical-data-quality, assess-scientific-validity-and-moa]   # optional inputs: without their register rows every differentiation claim is "not counted"
  release_state: Draft
---

# Evaluate market opportunity and competitive position

## What competent output looks like
- A market register per asset and market (company unit: one per pipeline asset, then a side-by-side roll-up):
  1. patient population: incidence or prevalence, each figure with source, year and geography; diagnosed, treated, label-eligible, line-of-therapy and biomarker shares where sourced, each named by kind, with the steps not supplied listed; addressable patients as a low, central, high arithmetic result (population times each sourced share);
  2. unmet need and current standard of care, each statement sourced;
  3. competing marketed products, each with a dated source;
  4. competing pipeline: phase, mechanism and expected timing, each entry with a dated source and the basis of the timing (company statement, registry, regulator, analyst); registry-only entries flagged;
  5. differentiation of the asset against its target product profile: a claim counts only if it points to a row of the clinical evidence register (skill A) or the mechanism register (skill F) and rests on a head-to-head comparison against an active comparator or the standard of care, or on an indirect comparison that is not unanchored [G-R2]. Sponsor statements and cross-trial comparisons are listed as "not counted"; results against placebo are listed apart as "TPP attribute shown";
  6. every gap, with its consequence.
- No population figure from memory; a figure from another geography is a GAP, never a proxy.
- Orphan thresholds are shown as arithmetic on the supplied prevalence (US: less than 200,000 persons; EU: not more than 5 in 10,000). A designation is the regulator's act.
- Pricing, reimbursement and access assumptions come from the Market Access pack and are never built here. Until that pack is Released they are a GAP and the register says what that blocks.
- No peak-sales, revenue, price or market-share figure appears in the register.
- Absent evidence is a GAP with the consequence stated. Never "unknown".

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake: buyer mode, unit, markets, reference date, target product profile, documents [G-ENG1, G-ENG9] | none | agent asks; human supplies |
| 2 | Population and addressable patients (task 01) | extract-requirements-from-source; scripts/market_check.py | agent drafts; human reviews |
| 3 | Standard of care and unmet need (task 02) | extract-requirements-from-source | agent drafts; clinician reviews |
| 4 | Competing marketed products (task 03) | extract-requirements-from-source; connectors | agent drafts; human reviews |
| 5 | Competing pipeline with dated sources (task 04) | extract-requirements-from-source; scripts/market_check.py | agent drafts; human reviews registry-only entries |
| 6 | Differentiation against the target product profile (task 05) | compare-against-criteria (supported / not counted); scripts/market_check.py | agent drafts; human reviews every "supported" |
| 7 | Screen failure modes and write the questions (task 06) | compare-against-criteria (triggered / not triggered / cannot tell) | agent drafts; human reviews every "triggered" |
| 8 | Validate and write the register (task 07) | scripts/validate_register.py; compose-draft with templates/market-register.md | agent alone (script) |
| 9 | Which population definition and which market count for the decision [G-GOV1]; sign-off of the register [G-GOV6] | none | human only |

## Rules (general, apply to every case)
Each rule has a stable id. Cite it in brackets, for example [G-R1], wherever the output relies on it.

1. **[G-R1] Source, year, geography.** Every population or share figure carries all three; a figure whose geography is not the market's own makes that market a GAP (code E_GEO, with the consequence) and the other markets continue. The GAP also says that prevalence may vary by place: the EMA COMP points to consider say spatial variations should be considered and extrapolation assumptions justified (VP-G-011, by analogy [G-R6]); whether any extrapolation is acceptable is the reviewer's call. A figure with no source, year or geography is not used and not estimated: that market becomes a GAP (code E_SOURCE, E_YEAR or E_GEO, with the consequence) and the register continues with the other markets [G-ENG2].
2. **[G-R2] Differentiation points at the registers.** A claim is a statement someone put forward (the seller, the TPP's claim list or the buyer); a TPP attribute that nobody put forward as a claim is not a claim and is not counted either way. A claim with no A or F row behind it is "not counted", however it is worded. The two registers (review-clinical-data-quality, assess-scientific-validity-and-moa) are optional inputs: without them the skill still runs and every claim is "not counted". A cross-trial comparison is "not counted" (VP-G-040, VP-G-080 to VP-G-082). Differentiation means an advantage over a competitor or the standard of care: a result against placebo shows that the asset meets a TPP attribute and is listed as "TPP attribute shown", never as a supported differentiation (ENGINEERING RULE: a definition of this skill; no source defines differentiation for diligence). An unanchored indirect comparison is not counted (VP-G-070, VP-G-071); an indirect comparison whose anchoring is not stated counts with a question to the reviewer to confirm the common comparator; a MAIC or STC counts only when it is anchored and its effect modifiers are reported (VP-G-072, VP-G-073). market_check.py and validate_register.py apply the same rule. The totals line states supported and not counted, and says how many of the not counted are results against placebo listed as TPP attributes shown (script field not_counted_placebo).
3. **[G-R3] Pipeline carries dates.** Each entry has a source with a date on or before the reference date, its status as read (for example Recruiting, with the source it was read from, in its own column) and a stated timing basis: company statement, registry, regulator or analyst. A dated company statement is an accepted timing basis in this skill; the output labels it "dated company statement" with its date and never treats it as the regulatory record. This skill rule governs here; do not cite the agent's source hierarchy against it [AG-31]. A registry-only entry is flagged with the figure of its source: in one sample, 125 trials (31%) had an incorrect recruitment status or an update delay of more than one year (VP-G-052). A status read from one registry, or two registries that disagree, is flagged with the figure: 16.2% of dual-registered trials were discrepant on completion status (VP-G-050, VP-G-051); neither status is stated as fact.
4. **[G-R4] No sales, price, share or access figure.** The validator rejects text that states sales, revenue, a price, a cost of treatment or a market share in any currency ($, EUR, GBP, USD, euros, pounds) or as a percent share (E_FORECAST). Price, coverage and access inputs are a GAP naming the Market Access pack. Route, stated the same way every time: determine-commercial-viability builds the peak-sales range from analogs and reads the revenue register of forecast-revenue-and-price-ranges for price and revenue; price, coverage and access come from the Market Access pack.
5. **[G-R5] Rule status.** Only VERIFIED rules compute; the context figures are never applied as a band (references/rules/market-rules.json).
6. **[G-R6] No standard exists.** No published standard exists for market sizing or competitive positioning; the arithmetic and the checks are engineering rules of this skill (references/method-standards.md). Wherever the output applies the GATHER or EMA COMP reporting expectations, it says in the same place that they are used by analogy because no market-sizing standard exists, and it asks for the missing items (uncertainty interval, VP-G-002; limitations, VP-G-003; sensitivity of critical assumptions, VP-G-012) as questions, never as a pass or fail. The questions are asked for every population figure supplied, also one set aside under G-R1 or G-R13, because the answer decides whether a corrected figure can be used.
7. **[G-R7] Markets.** The markets covered are the US, the EU and the countries DE, FR, IT, ES and UK. The six revenue countries (US, DE, FR, IT, ES, UK) are read one by one: each country figure carries its own source, year and geography (a figure from another geography is a [GAP], not a proxy) and appears in a `country_patients` block (low / central / high) that the revenue skill reads as low / mid / high. A country with no sourced figure is a GAP with its consequence. Another market is a [GAP] cited as [G-R7]; never write that the skill covers "US and EU only" (validator E_SCOPE).
8. **[G-R8] Rule ids in outputs.** Every rule, period, clock, threshold, limit, convention, ownership or scope limit or number stated in an output carries its id in brackets: a rule id of this skill (G-R1 to G-R14, G-ENG1 to G-ENG11, G-GOV1 to G-GOV8 and G-GOV10, ORPHAN-US-200K, ORPHAN-EU-5PER10K, REG-CROSSCHECK, REG-STATUS-CONTEXT, PREVALENCE-REPORTING), an agent rule id (AG-n), a passage id (VP-G-...) or an input field. A table column that states a limit carries the id in its header or in each cell. A statement that cannot carry an id is left out. Cite the id, never a file name ("governance.md", "intake.md", "SKILL.md", "(governance)", "ENGINEERING RULE label"), and never "owner ruling" or "agent hierarchy" (validator E_RULE_ID, E_FILE_CITE, E_LIMIT_ID, E_BORROWED_ID [G-ENG11]).
9. **[G-R9] [CHECK] and [GAP] values never feed anything.** A value marked [CHECK] or [GAP], a value set aside (a pipeline entry dated after the reference date, a conflicting source [G-R13], a figure from another geography), an unadopted candidate value, or a disabled rule, is never used to compute, bound or describe another figure, date or window, even as context or labeled "not adopted". The answer first, the gaps and the questions name a set-aside entry and the reason it is set aside, and never restate its content (phase, timing, figure) as a fact. The market becomes a GAP (code E_CHECK) and the output says what is blocked (validator E_CHECK_FED).
10. **[G-R10] No invented values.** A sensitivity step, uplift, haircut or central value comes from the inputs or a cited rule. When a source gives only a range, the central value is not computed and no midpoint or average is taken; low and high stand and the missing central value is a GAP (code NO_CENTRAL; validator E_MIDPOINT).
11. **[G-R11] No general-knowledge statements and no inferred qualifiers.** A claim about a coding system (for example a diagnosis code and what it covers), a drug class, a regulator's habits or a market that has no registered passage or input is left out, even if marked [CHECK]. The same holds for a status or qualifier the inputs do not state (for example an approval status, or how a population was assessed): the output uses the inputs' own words. If it matters, it becomes a question for the named reviewer.
12. **[G-R12] Quote the figure behind a flag.** Where the passage a flag rests on carries a figure, the flag states the figure with the passage id (for example 16.2%, VP-G-050; 31%, VP-G-052), and quotes every clause that applies in full: VP-G-011 has two (extrapolation assumptions have to be justified; spatial variations should be considered), and an E_GEO GAP states both; VP-G-013 has two (a textbook statement is insufficient; a systematic review is often sufficient).
13. **[G-R13] Conflicting population figures.** A population figure that is older than the buyer's limit [G-ENG4], or whose case definition differs from the population the TPP claims (for example another age band, or a code-based definition where the TPP names a confirmed diagnosis), is not used as the TPP population: it is never averaged with, substituted for or offered as an equal candidate to a figure that meets both. It is listed under conflicting sources with each reason and its id. The case-definition gate [G-GOV1] presents only figures that meet both; when none does, the market's population is a GAP and the gate asks for a figure that does. A conflicting source is never named as what would change the picture.
14. **[G-R14] Every gap has a question and an option.** Each gap that an input could close gets a question that names what to supply and what makes it usable: a figure with its source, year and geography [G-R1]; the Market Access pack state and the name of the price, coverage and access owner [G-GOV4]; the reviewer's name [G-GOV6]. The options table has at least one row for every gap row (effort, risk, who decides with its G-GOV id, none recommended).

## Engineering rules (ids)
Rules of this skill with no external source; each states its reason. Cite the id.
- **[G-ENG1] One intake message.** Every missing intake item is asked for in one message; no work starts on an assumption; an item that cannot be supplied is a [GAP] with its consequence. Reason: a run on assumed inputs cannot be checked.
- **[G-ENG2] Continue on what was supplied.** One market's GAP (E_GEO, E_SOURCE, E_YEAR, E_UNIT, E_CHECK) does not stop the other markets; exit 1 is kept for malformed input. Reason: a partial register is still usable for the markets that are sourced.
- **[G-ENG3] One register per asset.** The company unit runs one register per pipeline asset; the roll-up lists assets side by side and never merges populations across assets or indications. Reason: populations of different indications are not additive.
- **[G-ENG4] Buyer age limits.** The age of a population figure (reference year minus the figure's year, in years) is checked against the input field max_figure_age_years; the age of a pipeline source (reference date minus the source date, in days) against the input field pipeline_max_age_days. The buyer sets both (intake item 8); with no limit supplied no age limit is applied and none is assumed. Every age and limit stated carries [G-ENG4] and its input field, in the cell or the column header. Reason: no source sets an age limit for a market figure.
- **[G-ENG5] Addressable arithmetic.** Addressable patients = population figure (a rate times its sourced denominator of the same geography) times each sourced share, low / central / high where supplied. Reason: house arithmetic; no market-sizing standard exists [G-R6].
- **[G-ENG6] Country rate per 10,000.** For a country market (DE, FR, IT, ES, UK) whose figure is a count of persons and whose denominator is supplied with source, year and the same geography, the register also shows count / denominator x 10,000 per 10,000, for comparison only. No orphan threshold is applied to one country: the statutory definitions apply to the US and the EU as a whole (ORPHAN-US-200K, ORPHAN-EU-5PER10K). Reason: makes a country count comparable with EU rates without making a designation-like check.
- **[G-ENG7] Decision-ready register.** The register follows templates/market-register.md and its schema, with schema_version "3": answer in three lines, register, conflicting sources, gaps, questions, options per gap, decisions and who decides, open items. Reason: house format of the plugin.
- **[G-ENG8] Inputs are not edited.** The scripts run on the inputs as supplied. Where a source contradicts its input field (for example the source names another geography than the field), the run records a GAP with its code and a question to the reviewer, and does not rerun a script on an input it changed. Reason: an edited input hides the contradiction from the reviewer.
- **[G-ENG9] Reference date.** The reference date comes from intake item 1. It is never invented and never taken from the run date; if it is not supplied it is a [GAP], and the source-date and age checks that need it are not computed (market_check.py stops with E_DATE). Reason: every age and on-or-before check depends on it.
- **[G-ENG10] Patient burden needs a passage id.** A statement about patient burden is a sourced statement with a passage id (VP-G-...), or it is left out. Reason: burden wording is general knowledge unless a registered passage carries it (validator E_BURDEN).
- **[G-ENG11] Borrowed rules carry the owner's id.** A limit, age, window, clock or counting convention that another skill, a shared atom or a script owns is stated only with its owner's id or input field in the same sentence: a source age and its limit with [G-ENG4] and the input field (max_figure_age_years or pipeline_max_age_days); a statutory window, period or clock with the id of the passage or rule that sets it (VP-..., or the owning skill's rule id); how months or days are counted with the owning skill's or script's id (for example B-ENG4 for days divided by 30.4375, C-ENG1 for calendar months). This skill sets none of these itself beyond [G-ENG4] and [G-ENG9]. A statement that cannot carry the owner's id is left out. Reason: run v3 graded outputs stated "within the 5-year limit", "(3 years old; limit 6)", "within 365" and "the 60-day windows" with no id (validator E_LIMIT_ID for limits and ages, E_BORROWED_ID for windows, clocks and conventions).

## Governance gates (ids)
Ownership is stated only as written here, with its id; never name another owner.
- **[G-GOV1]** Which case definition and which population count for the decision: the named reviewer with market and clinical knowledge decides, from the figures that meet G-R13.
- **[G-GOV2]** Whether a registry-only competitor timing is accepted or the sponsor is asked: the named reviewer with market and clinical knowledge.
- **[G-GOV3]** Whether a "not counted" differentiation claim is worth a study or a request to the seller, and what weight a TPP attribute shown against placebo carries: the deal lead (BD head in bd mode, investment lead in investor mode) [AG-11].
- **[G-GOV4]** Price, coverage and access assumptions: owned by the Market Access pack and its reviewer; a GAP until that pack is Released; the pack state and the owner's name are asked at intake item 9.
- **[G-GOV5]** Release of the register outside the buyer team: the deal lead (BD head or investment lead) [AG-16].
- **[G-GOV6]** Sign-off: a named reviewer with market and clinical knowledge signs with name and date. Until then the register is UNSIGNED and does not go to determine-commercial-viability.
- **[G-GOV7]** Conflicts of interest: the seller's or a competitor's market statements are claims to check, not sources; a cited analysis with industry-affiliated authors is labeled so.
- **[G-GOV8]** Confidentiality: data-room material and the buyer's views stay in the buyer's environment; live lookups use only the asset and indication.
- **[G-GOV10]** A script stop is final. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited.

Agent rules: where a rule of the agent (bd-due-diligence-lead) differs from a rule above, the rule above governs inside this skill [AG-31].

## Method anchoring
Name the rule id (for example ORPHAN-US-200K or G-R3) and the source id from references/method-standards.md beside every flag, and the figure of the passage where it carries one [G-R12]. Where each input may come from, and its limit, is in references/source-register.md. For judgements no listed standard covers (population definition, competitive positioning), say so and mark [CHECK]; the skill anchors on the sourced failure modes in references/failure-modes.md and on the statutory definitions it quotes.

## Connectors
- Literature (literature_search_literature, literature_grade_evidence): locate named epidemiology and standard-of-care publications. A lead for a person to check, not a population figure on its own.
- ClinicalTrials.gov (search_trials, get_trial_details): competing pipeline leads, with the record's last-update date as the source date. Live use only; in the back-test only arm C may use connectors, and only those that pass the leakage guard, as designed (evals/backtest/README.md). Registry status is never the only basis for a timing.
- Market Access pack (vital-pharma-market-access, read-only; draft 0.1.0): competitor-pipeline-and-launch-signals, competitor-access-tracking and market-pathway-mapping can supply dated competitor signals; price, coverage and access are not taken from it until it is Released.
- VITAL Verify (qualify_source, check_claim, build_citation): admit a source and check a claim against a quoted passage.
- Navigator (catalogue_get): the competency row and its siblings.

## Quality bar
- The register follows the decision-ready order: answer in three lines (with what would change the picture), the register, options to close each gap with effort and risk (none recommended), decisions needed and who decides, open items; it matches templates/market-register.schema.json; failure-mode references read CF-01.02.06.2.1:<path>.
- 100% of population, share, competitor and pipeline rows: source (with date where required) or [CHECK]; absent fields GAP with consequence.
- market_check exit 0 and validate_register exit 0; disabled rules listed.
- All four failure modes (MG-01 to MG-04) screened and resolved.
- At least one question for the named reviewer; a question and an option for every gap [G-R14]; status UNSIGNED until a named reviewer signs [G-GOV6].
- Open [CHECK] and [GAP] items, decisions (with decider) and the hand-off (determine-commercial-viability) listed at the end.

## Not covered (open method items)
- A blind graded run of 0.3.1 against the sealed held-outs (archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin), sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199).
- Reviewer review (practitioner).
- No published market-sizing or competitive-positioning standard for diligence [GAP]; the arithmetic and checks are engineering rules.
- National epidemiology sources for DE, FR, IT, ES and UK, and EU-wide figures, are not registered [GAP]; the team supplies them per country.
- Incidence-based patient flow, treatment duration and epidemiology trend are not computed here [GAP]; the revenue skill takes a sourced growth range.
- Order of entry and its effect on share is not judged here; the revenue skill links pipeline rows to its share path with the team's sourced share loss.
- Competitive-intelligence practice for pipeline tracking: no open professional source found [CHECK].
- NICE DSU TSD 18 recommendations 2 and 4 were read as verbatim fragments (VP-G-072, VP-G-073); the full sentences, and the STC wording of recommendation 4, need a full read of the PDF before they are quoted further [CHECK].
- Whether a TPP attribute shown against placebo should carry any weight in the competitive picture is a judgement for the deal lead [G-GOV3]; this skill lists it apart and does not count it [G-R2].


A script stop is final [G-GOV10]. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from. A patient-burden statement is a sourced statement with a passage id, or it is left out [G-ENG10]. This skill states no sales figure.

## Known limits
Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

Known-answer run v3 did not meet every pass-bar item (see evals/known-answer/RESULTS_v3_2026-11-10.md at the plugin root). Failed items:
- Item 4, unsourced statements: some outputs cite a file name in place of a rule id, or state a source age limit without an id. Example of the pattern: "the BD head decides (governance)" or "within the 365-day limit" with no [G-Rn] id. Check that each limit and role statement carries a rule id.
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

