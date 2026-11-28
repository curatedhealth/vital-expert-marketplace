# Market register: {asset} ({buyer_mode}, {unit}, markets {markets}; reference date {date})

Reviewer: {name, date or UNSIGNED [G-GOV6]}    Status: Draft    Access inputs (price, coverage, access): GAP until the Market Access pack is Released [G-R4, G-GOV4]
Reference date: {date from intake item 1, or [GAP]; never the run date [G-ENG9]}    Machine field schema_version: "3" [G-ENG7]
Scope: markets covered US, EU, DE, FR, IT, ES, UK; another market is a [GAP] [G-R7]. Standard: no published standard exists for market sizing or competitive positioning; the checks below are engineering rules, and the GATHER and EMA COMP reporting expectations are applied by analogy, as questions, not as pass or fail [G-R6].

Writing rules for every line below: every rule, period, clock, threshold, limit, convention, owner, scope limit or number carries its id in brackets (G-Rn, G-ENGn, G-GOVn, ORPHAN-US-200K, ORPHAN-EU-5PER10K, REG-CROSSCHECK, REG-STATUS-CONTEXT, AG-n, VP-G-..., or the input field); a statement that cannot carry an id is left out [G-R8]. Cite the id, never a file name: write [G-GOV7], not "(governance, conflicts of interest)"; [G-GOV6], not "governance.md"; [G-ENG2] or [G-ENG3], not "intake.md". Every age states its limit id in the same cell: "118 days [G-ENG4; input field pipeline_max_age_days 365]", "2023, 3 years [G-ENG4; input field max_figure_age_years 6]". Who decides is written only as a G-GOV gate states it. A [CHECK] or [GAP] value is never used to compute, bound or describe anything; say what it blocks [G-R9]. No midpoint, average, uplift or haircut that the inputs or a cited rule do not give [G-R10]. No statement from general knowledge (coding systems, drug classes, regulators' habits, markets), even marked [CHECK]; ask the reviewer instead [G-R11].

## Answer first (three lines, machine field `answer_first`)
1. Addressable patients, low / central / high, by market, and what they rest on (source, year, geography, case definition) [G-ENG5]; markets that are a GAP and why.
2. The competitors that matter most: marketed first, then pipeline with the earliest dated timing; entries that rest on a registry alone. An entry set aside (source after the reference date, conflicting source, other geography) is named with the reason only; its phase, timing or figure is not restated [G-R9].
3. Differentiation: how many claims are supported (A or F row; head-to-head against an active comparator, or indirect and not unanchored [G-R2]), how many are not counted and how many of those are results against placebo listed as TPP attributes shown; a TPP attribute nobody claimed is not a claim [G-R2]. What would change the picture: the factor that moves addressable patients most (the widest share range, or a missing share, or a missing in-limit figure on the TPP definition), never a conflicting source [G-R13] (`what_would_change_the_picture`).

## Population and addressable patients
| Market | Basis | Figure | Year and age [G-ENG4; input field max_figure_age_years] | Geography | Shares by kind (diagnosed, treated, label-eligible, line, biomarker; source, year) | Funnel steps not supplied | Addressable low / central / high [G-ENG5] | Orphan arithmetic (ORPHAN-US-200K, ORPHAN-EU-5PER10K; none for one country) | Country rate per 10,000 [G-ENG6] | Source |
|---|---|---|---|---|---|---|---|---|---|---|

### Conflicting sources (not used as the TPP population [G-R13])
| Market | Figure | Source | Why not used (each reason with its id: over the age limit [G-ENG4; input field max_figure_age_years]; case definition differs from the TPP population [G-R13]; other geography [G-R1]) |
|---|---|---|---|
A conflicting source is not averaged, substituted or offered as a candidate; the case-definition gate [G-GOV1] chooses only among figures that meet both limits [G-R13].

## Population reporting questions (by analogy; no market-sizing standard exists [G-R6])
| Market | Item not supplied | Passage | Asked of |
|---|---|---|---|
| {market} | uncertainty interval for the figure | VP-G-002 | source owner |
| {market} | limitations of the estimate (modelling assumptions, data limitations) | VP-G-003 | source owner |
| {market} | sensitivity analysis of the most critical assumptions | VP-G-012 | source owner |
Asked for every population figure supplied, also one set aside [G-R6]. Flags quote the passage clause and figure in full [G-R12]: an extrapolated figure (VP-G-011: extrapolation assumptions have to be justified; spatial variations should be considered); a textbook figure (VP-G-013: insufficient; a systematic review is often sufficient). A figure from another geography: GAP [G-R1] quoting both VP-G-011 clauses (extrapolation justified; spatial variations considered).

## Standard of care and unmet need
| Statement | Market | Source |
|---|---|---|
A statement by the seller or a competitor is a claim to check, not a source [G-GOV7]. Use the inputs' own words; no status or qualifier the inputs do not state [G-R11].

## Competing marketed products
| Product | Sponsor | Mechanism | Indication | Market | Source and date |
|---|---|---|---|---|---|

## Competing pipeline
| Agent | Sponsor | Mechanism | Phase | Status as read (source) [G-R3] | Expected timing | Timing basis | Source and date | Source age, days [G-ENG4; input field pipeline_max_age_days] | Flags (each with its id) |
|---|---|---|---|---|---|---|---|---|---|
An entry whose source is dated after the reference date is not a row: it is listed in the gaps by name with that reason [G-R3, G-R9]. Timing basis: company statement (labeled "dated company statement" with its date; accepted by this skill [G-R3]; not the regulatory record), registry, regulator or analyst. Registry flags carry their figures [G-R12]: registry-only, 31% (VP-G-052); one registry read or two registries that disagree, 16.2% (VP-G-050), neither status stated as fact (REG-CROSSCHECK).

## Differentiation against the target product profile
| Claim | TPP attribute | Comparison (and comparator: active, standard of care or placebo; anchored; adjustment) | Basis (A or F row) | State | Reason (rule id) |
|---|---|---|---|---|---|
Counts as supported only with an A or F row and a head-to-head comparison against an active comparator or standard of care, or an indirect comparison that is not unanchored (VP-G-070, VP-G-071; anchoring not stated: the reviewer confirms the common comparator); a MAIC or STC needs anchoring and its effect modifiers reported (VP-G-072, VP-G-073) [G-R2].

### TPP attributes shown against placebo (not differentiation [G-R2])
| Claim | TPP attribute | Basis (A row) |
|---|---|---|

## Access inputs
GAP: price, coverage and access assumptions come from the Market Access pack; state of the pack: {state}; what this blocks: {consequence} [G-R4].
Route: determine-commercial-viability builds the peak-sales range from analogs and reads the revenue register of forecast-revenue-and-price-ranges for price and revenue [G-R4].

## Failure-mode screen
| Mode | State | Register ref (CF-01.02.06.2.1:<path>) or reason | Gap |
|---|---|---|---|

## Gaps
| Gap | Code | What is blocked (consequence) | Rule id |
|---|---|---|---|
Every gap row has a question below and at least one option row [G-R14].

## Questions (at least one for the named reviewer; a general-knowledge point becomes a question here [G-R11])
One question per gap that an input could close [G-R14]: a missing figure is asked for with its source, year and geography [G-R1]; the access GAP asks for the Market Access pack state and the name of the price, coverage and access owner [G-GOV4]; a missing reviewer asks for the name [G-GOV6].
1. ...

## Options to close each gap (none is recommended; at least one row per gap row [G-R14])
| Gap | Option | Effort | Risk | Who decides (G-GOV id) |
|---|---|---|---|---|

## Decisions needed and who decides
| Decision | Who decides |
|---|---|
| which case definition and population count for the decision | the named reviewer with market and clinical knowledge [G-GOV1] |
| sign-off of the register | the named reviewer [G-GOV6] |
| (where it applies) whether a not-counted claim is worth a study or a request; weight of a TPP attribute shown against placebo | the deal lead (BD head or investment lead) [G-GOV3] |

## Open items
[CHECK]: ...  [GAP]: ...  No published market-sizing standard exists [G-R6].  Hand-off: determine-commercial-viability
