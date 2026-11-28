# Development risk and timeline estimate: {asset} ({buyer_mode}, {unit}, markets {markets})

Prepared by: {agent or person}    Reviewed by: {name, role, date or UNSIGNED}    Version: {n}    Release state: Draft
Register signed by: {name, date}    Final number owner: {name or UNSIGNED}    Status: Draft
Structure: decision-ready order [B-ENG8]. Machine-read twin: estimate.json, checked by scripts/validate_estimate.py against templates/estimate.schema.json.
Rule ids: every rule, period, clock, threshold, scope limit or number below carries its id in brackets ([B-Rn], [B-ENGn], [B-GOVn], VP-B-..., AG-n or an input field); a statement that cannot carry one is left out [B-R23]. Cite the id, never a file name, and never a bare "ENGINEERING RULE" label: write "LOW_N [B-ENG1]", "cross-area spread [B-R9]", "deciding role [B-GOV5]". A [CHECK] or [GAP] value never feeds another figure; say what is blocked [B-R18].

## Answer first (three lines)
1. Probability of technical success {low-high}; of regulatory success (US benchmark; EU [GAP]) {low-high}; overall {low / mid / high}; benchmark before adjustment {value}.
2. Timeline to an approval decision: {low} to {high} months, the cross-area spread plus the stated month adjustments [B-R9]; central reference inside it {mid} months from {the stratum's own row (VP-B-014) | OWNER CHOICE by {name}} [B-R9], not a forecast point; not a confidence interval [B-R5]. If the central reference is BLOCKED: "{low} to {high} months [B-R9]; central reference blocked: the {stratum} row reports no durations and the owner chooses a duration row [B-R9, B-GOV2]", with no mid months.
3. Drivers from the sensitivity rows [B-R4]: 1) ... 2) ... 3) ... (or "no driver: no adjustment has a sourced bound [B-R4, B-R19]"); final number UNSIGNED until {owner} records it [B-GOV5].

## Register
### Benchmark (before adjustment)
Stratum, basis, figures and pages (B1), n per transition, LOW_N flags [B-ENG1], Wilson 95% interval per transition (sampling of the benchmark only; not used in the range), lead-indication status ([GAP] in B1).

Attrition rank of the chosen stratum (pos_chain `attrition_rank`): any statement of where the benchmark loses most programs names these transitions in this order [B-R22].

### Adjustments
| Id | Transition | Multiplier low / mid / high | Bounds source (input:<locator> or B-Rn / VP-B-nnn) [B-R19] | Reason | Reference (register row or failure mode) | Effect on overall mid |
|---|---|---|---|---|---|---|

### Candidate adjustments without sourced bounds (open items, not in any range) [B-R19]
| Id | Would adjust | Reason and register row or failure mode | Bound the team must supply | Who supplies it [B-GOV4] |
|---|---|---|---|---|
A team bound that its own input calls "no source" or similar belongs here. A candidate is never run through the scripts, even as a what-if, and no effect of it is stated [B-R18, B-R19].

### Timeline
Headline [B-R9]: per phase, the smallest and largest disease-area average (rows per B-ENG5, VP-B-014) with the row and duration n at each end; LOW_N_DURATION flags [B-ENG1]; summed, plus the low and high month adjustments.
Central reference [B-R9]: the stratum's own row (VP-B-014) | OWNER CHOICE by {name} with reason [B-GOV2] | BLOCKED: the stratum reports no durations and none was chosen [B-R9, B-R12]. When BLOCKED, the context_fallback total is shown only in this section, labelled "context, not this asset's central reference", and the mid approval year reads "blocked" [B-R18].
Month adjustments with reasons and bounds source [B-R19]; assumed route and review months per market (assumption) [B-R10]; approval years early, mid, late from the start date with its input locator [B-ENG11]; EU assessment figures (150 / 210 days, VP-B-031; clock stops [GAP]).

### Designation context (when designations are stated)
| Designation | Measure | Effect (days, 95% CI) | Applied | Source |
|---|---|---|---|---|
Applied is always "no" unless a person entered a timeline adjustment that cites the row with a reason.

### Failure-mode screen
| Mode | State (triggered / not triggered / cannot tell) | Register ref, dismissal or gap |
|---|---|---|
Every failure mode of this skill [B-ENG10]: FM-01, FM-02, FM-03, FM-04, FM-06, FM-08 [B-R24].

### Gaps
| Id | Missing | What it blocks (the field, figure or decision that cannot be completed, with its id) | Who can supply it |
|---|---|---|---|
Always includes the EU approval probability when the EU is in scope, with its reason [B-R7], and the duration row when the central reference is blocked [B-R9]. A date the inputs do not give is a gap, never the run date [B-ENG11].

## Options with effort and risk (decision implications by buyer mode)
| Option | Driver | Effort | Risk | Recommended |
|---|---|---|---|---|
BD: fit, milestones, contingent terms. Investor: next value inflection and capital to reach it (team input). Recommended is always "no": the skill gives options only.

## Ranking stability
Drivers are the adjustments in the sensitivity rows only, ranked by effect on the overall mid [B-R4]; the stratum choice is a decision [B-GOV1], not a driver; the ranking with each adjustment removed in turn (sensitivity result), and whether the order changes.

## Decisions needed and who decides
| Decision | Deciding role, as the gate states it [B-GOVn] |
|---|---|
Always includes: the stratum [B-GOV1]; each adjustment and its bounds [B-GOV4]; the duration row when the stratum reports none [B-GOV2]; the final number [B-GOV5]. Name an owner only as the gate states it.

## Open items
[CHECK]: ...  [GAP]: ...  Questions for the named reviewer (claims with no registered passage or input, B-R20): ...
Out of scope here, routed [B-R7]: peak-sales range from analogs -> determine-commercial-viability; revenue and price ranges -> forecast-revenue-and-price-ranges; deal value -> deal valuation capability (outside this plugin, [GAP]).
Next skill: evaluate-regulatory-pathway-and-legal-risk; determine-commercial-viability.
