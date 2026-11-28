# Revenue and price register: {asset} ({buyer_mode}, {unit}, countries {countries}; reference date {the date this request's inputs give, cited [input: reference_date]; or, when the inputs give none, "[GAP] not supplied; run date YYYY-MM-DD used as the as-of date for the price-date check" [R-R23, R-ENG9], exactly as the calculator's reference_date reads; never a date from another request, run or example}; horizon {horizon_years} years, set by {name} [FC-HORIZON-TEAM-SET])

Reviewer: {name, date or UNSIGNED} [R-GOV14]    Adopted forecast: HUMAN ONLY (owner: {name}) [FC-ADOPTION-HUMAN, R-GOV1]    Recommended forecast: none    Status: Draft
Basis: unrisked and undiscounted ranges [R-R2]; list and net kept separate [R-R5]; country by country in its own currency [R-R3, R-R4]; ranges only, never a point [R-R1].
Range construction: low and high combine every driver at its low-revenue or high-revenue value at once; the ranges are corner combinations, not probability intervals [FC-RANGE-CORNERS]. No likelihood is attached to any range, corner or combination [R-R21].

Writing rules for this register (they apply to every line below):
- Every rule, period, clock, threshold, scope limit or number carries its id in brackets: R-Rn, FC-..., VP-..., AG-n or the input field. A statement that cannot carry an id is left out [R-R14].
- A line, row, question, option or decision about a country, driver or input that is not in this run is left out (for example US statute lines without the US; the German negotiated amount without DE; a statement about what a net assumption reflects when none was supplied) [R-R19].
- Ranks, "applied", "swept" and gap consequences come from this run's calculator output and sensitivity table only; a country that is a GAP has no rank [R-R18]. Nothing from general knowledge [R-R17]. A value marked [CHECK] or [GAP] feeds nothing; say what is blocked [R-R15].
- Supplied values, public flags, sources and setters are not changed; an out-of-order range is sorted only with the label "sorted by the agent; {setter} to confirm" and a question [R-R22].
- Cite ids, never a file of this skill and never a bare "ENGINEERING RULE" label: a convention is cited by its R-ENGn id, a gate by its R-GOVn id [R-R29]. A decider is named only as the gate states it, with its R-GOVn id [R-R30].

## Answer first (three lines, machine field `answer_first`)
1. Peak-year revenue per country as a span (low to high, with mid), gross and net apart, each in its own currency; net is an ASSUMPTION set by {name} [FC-NET-ASSUMPTION]. Ranges, not a forecast and not a deal value.
2. The probability of success {low to high} is shown beside the ranges and is not applied [R-R2]; where a seller case or consensus is supplied, where it sits against the range (above high, within, below low), shown side by side and not reconciled [FC-COMPARISON-SIDE-BY-SIDE].
3. What would change the picture: the two drivers with the largest cumulative swing in this run's table (`what_would_change_the_picture`), the countries that are a GAP, and the decision the deal lead must take.

## Per-country inputs
| Country | Currency | Patients (source, year, geography) | Patient growth range (source) | Launch early / mid / late (basis as supplied; flag) | Exclusivity end | List price (source, date, public as supplied) | Price events (kind, from year, change, source, setter) | Net-to-list ASSUMPTION (setter; net elements listed) | Uptake analogs (path years; hold stated by) | Competitor entries (market register row, entry year, share loss, source) |
|---|---|---|---|---|---|---|---|---|---|---|

Launch years: a supplied year is used as given, also when the inputs call it the EU approval year or when DE, FR, IT and ES share it; the calculator flag is carried and the timeline owner is asked to confirm each country's own reimbursed availability year; no access delay is added ([CHECK]: no source on country access delays is registered) [R-R10].
Net price: net prices are not public: {keep only the clauses for countries in this run [R-R5, R-R19]: with any of DE, FR, IT, ES or UK: "discount and rebate arrangements are often confidential in Europe (VP-R-021, VP-R-022)"; with DE: "the German negotiations are confidential by statute (VP-R-040)"; with the US: "US net prices are list prices after the discounts and rebates manufacturers provide (VP-R-024)"} [FC-NET-NOT-PUBLIC]. Net is therefore the named setter's assumption [FC-NET-ASSUMPTION, R-GOV2].
US only (leave out without the US): approval date and modality used for the Medicare negotiation timing; the earliest year the statute allows (`us_ira`), never a prediction of selection [FC-US-IRA-TIMING]. Medicaid basic rebate: carry the calculator flag in full when a US net assumption exists [FC-US-MEDICAID-REBATE-ELEMENT, R-R20].
DE only (leave out without DE): negotiated amount as a ratio to the launch price, applied from month seven after first marketing [FC-DE-NEGOTIATED-AMOUNT-TIMING, VP-R-080].

## Revenue ranges
| Country | Peak year (low / mid / high) | Peak gross | Peak net | Cumulative gross | Cumulative net | Cumulative without erosion, gross / net (only when erosion is applied) | Cumulative to exclusivity end (gross / net) | Erosion applied |
|---|---|---|---|---|---|---|---|---|

When erosion is applied, the eroded cumulative and the cumulative without erosion are shown side by side, so the reader sees what erosion removes [R-R25, FC-LOE-RAMP].
When the exclusivity end is known and no erosion parameters are supplied: "revenue after {end year} is not eroded (shown as unadjusted), so revenue after {end year} may be overstated; the cumulative to the exclusivity end is the figure no erosion assumption touches" [R-R26, R-ENG7, FC-LOE-DEFAULT-CURVE]. No size is given for the overstatement.

## Year by year (every computed country, from the calculator's `years`) [R-R25]
| Country | Year | Gross low / mid / high | Net low / mid / high | Erosion applied (mid) |
|---|---|---|---|---|

## Sensitivity and ranking stability (every driver, low to high, others at mid) [R-R16]
Drivers: patients, patient_growth, uptake, competitor_entry, adherence, list_price, price_events, net_ratio, launch_year, loe_decline. A driver that cannot be swept is a row with state GAP or not applicable and the calculator's reason, and carries no figures [R-R15].
| Country | Driver | Peak at low / mid / high | Peak swing | Cumulative swing | Rank | State |
|---|---|---|---|---|---|---|

Ranking stability: name the drivers whose sweep moves a country's cumulative revenue more than the gap between that country and the next one in the same currency, and say whether the order of countries in that currency changes at either end of any driver. Countries in different currencies are not compared [R-R4].

## Probability of success beside the ranges (not applied)
{low, mid, high}, source reference, `applied: false` [R-R2].

## Side-by-side cases (never merged)
| Case (seller management case, consensus) | Country | Metric | Value as supplied (currency; "as supplied; not this skill's figure") | Source and date | Position against this range |
|---|---|---|---|---|---|
Print the supplied value itself from the calculator's `value_as_supplied`, never only a pointer to it [R-R28, FC-COMPARISON-SIDE-BY-SIDE].
Context: published forecasts have run high (VP-H-001, VP-H-010, VP-R-101) [FC-FORECAST-ERROR-CONTEXT]; the register does not say whether the asset's company is a large company unless the inputs say so [R-R8]. The difference is a question for the reviewer.

## Market Access cross-check (side by side, never merged)
| Country | Pack output supplied? | Pack state [R-ENG8] | Market Access peak net revenue | Counted? |
|---|---|---|---|---|
Every computed country has a row, also when no output was supplied: state that no output was supplied and the pack state (draft 0.1.0, not Released [R-ENG8]), from the calculator's `market_access_cross_check` [R-R7].

## Calculator flags and gaps (as the calculator wrote them) [R-R20]
| Country | Flag or gap field | Text as written by forecast_range.py, with its rule id | Consequence |
|---|---|---|---|

## Failure-mode screen
| Id | State | Register reference (CF-01.02.06.2.2:<path>), reason or gap |
|---|---|---|

## Questions for the named reviewer
1. ... (one per open doubt: a launch-year basis, an out-of-order range, a public flag or price basis, a missing net element)

## Options to close each gap (none is recommended)
Effort and risk say only what follows from this register or the inputs, with the id in brackets (for example "the uptake row moves {country} cumulative net by {swing} [sensitivity, R-R18]"); otherwise write "[GAP] not assessed". Never a bare low, medium, high or none, and never a speculative consequence [R-R17, R-R18, R-R27]. Who decides: the deciding role of the gate, with its id [R-R30].
| Gap | Option | Effort | Risk | Who decides (R-GOVn) |
|---|---|---|---|---|

## Decisions needed and who decides
| Decision | Who decides |
|---|---|
| which forecast, if any, the deal team adopts | deal lead (BD head or investment lead) [R-GOV1, FC-ADOPTION-HUMAN] |
| {each other decision the run raises} | {the deciding role exactly as its gate states it} [R-GOVn] |

## Open items
[CHECK]: disabled rules (FC-UPTAKE-DEFAULT, FC-NET-DEFAULT-RATIO, FC-LOE-DEFAULT-CURVE, FC-ENTRY-ORDER-DEFAULT) and any untraced item.  [GAP]: each gap with its consequence.  Next: determine-commercial-viability; risk adjustment and discounting belong to the deal valuation capability, a future capability that this plugin does not contain [R-R24].
