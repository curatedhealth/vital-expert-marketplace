---
name: forecast-revenue-and-price-ranges
description: "Use when a buyer (pharma business development or life-sciences investor) needs a deal-level estimate of revenue and price for a drug asset, as unrisked and undiscounted RANGES, country by country (US, DE, FR, IT, ES, UK), after the market register (patients), the development risk and timeline ranges (launch years, probability of success) and the exclusivity register (end dates) exist: patients x uptake x adherence x list price, with net price kept apart as a deal-team assumption, loss-of-exclusivity erosion when erosion parameters are supplied, a sensitivity table per driver and the probability of success shown beside the ranges. Never a single forecast, never risk-adjusted or discounted, never a recommendation on which forecast to adopt (a human decides). Not for local or regional reimbursement, coverage or access (the Market Access pack, shown only as a side-by-side cross-check). Inputs the engines require by name: asset, countries, run_date if reference_date is absent.name, reference_date, horizon_years."
metadata:
  level: CF04
  register_code: CF-01.02.06.2.2
  register_id: 791f804b-d543-4bbc-8165-ab3e4438e81a
  version: "0.3.1"
  verb: forecast
  capability: CF-01.02.06 Target Evaluation & Due Diligence
  mission: CF-01.02.06.2 Commercial & Market Assessment
  agent: bd-due-diligence-lead
  atoms: [extract-requirements-from-source, compare-against-criteria, compose-draft]
  feeds: [determine-commercial-viability, deal valuation capability (future; owns risk adjustment and discounting)]
  tools: [scripts/forecast_range.py, scripts/validate_register.py]
  tier: "Full (owner ruling 7 November 2026): the Full proof is the chain F -> A -> B; this skill uses the Standard proof, its known-answer set (owner ruling R6). Known-answer tested in run v3: FAIL item 6"
  requires: [evaluate-market-opportunity-and-competitive-position, estimate-development-risk-and-timeline, assess-ip-portfolio-and-freedom-to-operate]
  release_state: Draft
---

# Forecast revenue and price ranges

## What competent output looks like
- A revenue and price register for one asset (company unit: one per pipeline asset, then a side-by-side roll-up):
  1. **Per country, in its own currency** (US, DE, FR, IT, ES, UK; there is no "EU" price; another market is a [GAP]): addressable patients (from the market register) with a sourced growth range or a GAP, launch year as early, mid and late (each country's own availability year, from the timeline ranges; a supplied year that may be the EU approval year is used as given and flagged, R-R10), the uptake path from analogs with their sources to the end of the horizon (or a hold after the last analog year stated by a named person; otherwise a flagged extrapolation and a GAP), adherence where supplied, and **list price from a dated public source** where one exists.
  1a. **Competitor entries linked to the share path.** Each pipeline competitor the team links to a row of the market register (`CF-01.02.06.2.1:pipeline[n]`) reduces the asset's share from its entry year by the team's sourced share-loss range; there is no default loss by order of entry (FC-ENTRY-ORDER-DEFAULT is [CHECK]). No link is a GAP.
  1b. **Price events.** Statutory or negotiated price changes the team supplies, with source and setter. US: the earliest year the Medicare negotiation statute allows a negotiated price (7 years after approval for a drug, 11 for a biological, as of the publication date two years before; FC-US-IRA-TIMING); not addressed is a GAP. DE: the negotiated amount applies from the seventh month after first marketing (FC-DE-NEGOTIATED-AMOUNT-TIMING); without the team's range it is a GAP.
  2. **Net price kept separate from list.** Net is an assumption range set by a named deal-team member and labelled so, with the gross-to-net elements it reflects listed (US: whether the statutory Medicaid basic rebate is reflected, FC-US-MEDICAID-REBATE-ELEMENT); no default ratio is shipped (rule FC-NET-DEFAULT-RATIO is [CHECK]). List and net revenue are separate fields.
  3. **Revenue as low, mid and high ranges**, unrisked and undiscounted: peak-year revenue, cumulative revenue over the horizon the deal team sets (no default horizon) and, when the exclusivity end date is known, cumulative revenue up to that date; a year-by-year table, and with erosion the cumulative without erosion beside it (R-R25). The register states that low and high are corner combinations, not probability intervals.
  4. **Loss-of-exclusivity erosion** applied from the exclusivity end year only when erosion parameters with a source reference are supplied; otherwise revenue after the end year is shown unadjusted with a [CHECK] and a GAP (no default curve exists).
  5. **A sensitivity table for every driver** (patients, patient growth, uptake, competitor entry, adherence, list price, price events, net ratio, launch year, erosion), ranked by effect, with the top two named in the answer as what would change the picture.
  6. **The probability of success displayed beside the ranges, never applied**, and the statement that no risk adjustment and no discounting are done here.
  7. **Market Access outputs, when available, as side-by-side cross-check columns**, never merged and counted only when the pack is Released.
  8. **A seller management case or sell-side consensus, when supplied, side by side**: its source and date and where it sits against the range (above high, within, below low), never merged or reconciled, with the evidence that published forecasts have run high.
- Absent evidence is a GAP with the consequence stated. Never "unknown".
- No single forecast, no recommendation, no risk-adjusted or discounted figure. The forecast the deal team adopts is human only.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake: buyer mode, unit, countries, thresholds, who adopts the forecast | none | agent asks; human supplies |
| 2 | Read patients, launch years, probability of success and exclusivity end dates from the upstream registers (task 01) | extract-requirements-from-source | agent drafts; human reviews |
| 3 | Collect list prices per country from dated public sources (task 02) | extract-requirements-from-source; connectors | agent drafts; human reviews every price |
| 4 | Record the deal team's net price assumption ranges (task 03) | extract-requirements-from-source (the team's statement is the source) | agent drafts; deal team sets and confirms |
| 5 | Collect the uptake path from analogs, competitor entries, price events and the erosion parameters (task 04) | extract-requirements-from-source; connectors | agent drafts; human reviews every analog, entry and event |
| 6 | Compute ranges and the sensitivity table (task 05) | scripts/forecast_range.py | agent alone (script); human confirms the inputs |
| 7 | Screen failure modes and write the questions (task 06) | compare-against-criteria (triggered / not triggered / cannot tell) | agent drafts; human reviews every "triggered" |
| 8 | Validate and write the register (task 07) | scripts/validate_register.py; compose-draft with templates/revenue-register.md | agent alone (script) |
| 9 | Net price assumption ranges; which analogs count; competitor share loss; price events; erosion parameters; the horizon | none | human only (deal team) |
| 10 | Which forecast the deal team adopts | none | human only |

## Rules (general, apply to every case)
Each rule has a stable id `R-Rn` (R is this skill's letter). The calculator rules in references/rules/forecast-rules.json keep their `FC-...` ids; both kinds are valid ids in an output. Inside this skill these rules govern where they differ from an agent rule (AG-31); for example, R-R10 governs how a supplied launch year is used.

1. **R-R1 Ranges only.** Low, mid and high for every figure; never a single point.
2. **R-R2 Unrisked and undiscounted** (FC-NO-RISK-ADJUSTMENT, FC-NO-DISCOUNTING). The calculator rejects discount, risk-adjustment and NPV inputs (E_DISCOUNT, E_RISK_ADJUST). Probability of success is shown beside the ranges and never applied.
3. **R-R3 Scope: US, DE, FR, IT, ES and UK, country by country** (FC-COUNTRY-ONLY). There is no "EU" price; another market is a [GAP]. Cite the scope as [R-R3], never as an owner ruling.
4. **R-R4 Own currency** (FC-CURRENCY). A conversion needs a dated, sourced rate supplied by the team; mixed currencies are rejected for a total; nothing is converted or inflated, and no sentence compares amounts in two currencies (not even as a "magnitude note"). The no-conversion statement cites [R-R4, FC-CURRENCY].
5. **R-R5 List and net kept apart** (FC-LIST-DATED, FC-NET-ASSUMPTION). List is a dated public source or a labelled team assumption; net is an assumption set by a named person and never above list. Where the register says net is not public, it gives the reason in words, not only the id, keeping only the clauses for the countries in this run (R-R19): with any of DE, FR, IT, ES or UK, "discount and rebate arrangements are often confidential in Europe (VP-R-021, VP-R-022)"; with DE, "the German negotiations are confidential by statute (VP-R-040)"; with the US, "US net prices are list prices after the discounts and rebates manufacturers provide (VP-R-024)"; then [FC-NET-NOT-PUBLIC]. A clause for a country not in the run is left out (validator E_OUT_OF_SCOPE).
6. **R-R6 No default curves.** There is no default uptake curve, no default net ratio and no default erosion curve; each is a [CHECK] rule (FC-UPTAKE-DEFAULT, FC-NET-DEFAULT-RATIO, FC-LOE-DEFAULT-CURVE, FC-ENTRY-ORDER-DEFAULT). The team supplies them with sources.
7. **R-R7 Market Access is a cross-check** (FC-MA-CROSSCHECK). Outputs of the Market Access pack appear in separate columns and are not merged. The cross-check row always states two things, also when no output was supplied: whether an output was supplied, and the pack state as recorded in this skill's connector list (draft 0.1.0, not Released [R-ENG8]), so that the reader sees why nothing is counted. The calculator writes this row for every computed country.
8. **R-R8 No forecast error band** (FC-FORECAST-ERROR-CONTEXT). Forecasts of sales are known to run high (VP-H-001, VP-H-010); that is context, and no correction is applied. The finding on drugs outside the large companies (VP-R-101) is quoted as context only; the register does not say whether the asset's company is a large company unless the inputs say so.
9. **R-R9 Upstream gaps stay gaps.** A missing patient number, launch year or exclusivity date makes that country or that step a GAP with its consequence; it is never estimated. Never "unknown".
10. **R-R10 A supplied launch year is used as given.** A launch year the inputs supply is computed with, even when the team says it is the EU approval year or when the years are identical across DE, FR, IT and ES. The run labels the basis as supplied ("team-stated EU approval year, used as given"), carries the calculator flag, and asks the timeline owner to confirm each country's own reimbursed availability year. No access delay is added: no source on country access delays is registered [CHECK]. Only a launch year that is not supplied at all makes the country a GAP (R-R9). ENGINEERING RULE: the timeline skill owns launch years; this skill neither replaces nor discards them, and the flag keeps the doubt visible.
11. **R-R11 Nothing held flat silently** (FC-PATIENT-GROWTH, FC-SHARE-HOLD). Patient numbers without a sourced growth range and a share path that stops before the horizon are flagged and recorded per country as GAPs with their consequence; a single unsourced growth figure is refused (E_GROWTH).
12. **R-R12 Competitors and price events move the numbers only through team inputs** (FC-ENTRY-LINK, FC-PRICE-EVENTS). Entries need a market register row and a sourced share-loss range; price events need a source and a setter. Statute timing is applied as the statute says (FC-US-IRA-TIMING, FC-DE-NEGOTIATED-AMOUNT-TIMING), also when a request asks for another timing (for example keeping a launch price longer "as on a previous deal"); the size of any price change is the team's.
13. **R-R13 Register shape and validator bans.** The register follows templates/revenue-register.md and its schema. The validator refuses single peak or price figures, eNPV, expected value or PoS-weighted figures, "base case: X" or choosing a case, an EU-level price or revenue, a probability of success without `applied: false`, any merged or Market Access field outside the cross-check, an unscreened failure mode and a register without a question (scripts/validate_register.py).
14. **R-R14 Rule ids in outputs.** Every rule, period, clock, threshold, convention, gate, scope limit or number stated in an output carries its id in brackets: a rule id (R-Rn, R-ENGn, R-GOVn or FC-...), a passage id (VP-...), an agent rule id (AG-n) or an input field. A statement that cannot carry an id is left out. A quotation of skill text is copied word for word; otherwise it is paraphrased without quotation marks.
15. **R-R15 [CHECK] and [GAP] values feed nothing.** A value marked [CHECK] or [GAP], a candidate value that was not adopted, or a disabled rule, is never used to compute, bound or describe another date, figure or window, even as context or labelled "not adopted"; say what is blocked instead. A country that is a GAP carries no revenue figure and no sensitivity row with figures (validator E_GAP_FEEDS); a sentence that marks a value [GAP], [CHECK], not adopted or disabled carries no arithmetic (validator E_GAP_ARITHMETIC).
16. **R-R16 No invented sensitivities.** Every sensitivity row sweeps the team's own low and high inputs (the calculator); a step, uplift or haircut that is not an input or a cited rule is a named open item, not a row. All ten drivers have a row, computed, GAP or not applicable, with the reason.
17. **R-R17 No general-knowledge statements.** A claim about a drug class, a regulator's habits, a market, what a price list contains (for example margins or tax), a company's size, or how many analogs report data, with no registered passage or input, is left out or written as a question for the named reviewer.
18. **R-R18 Claims about this run come from this run.** A driver's rank, whether a driver was applied or swept, and the consequence of a gap are read from this register's sensitivity table and calculator output (gaps[].consequence), never from other runs or from the template. A country that was not computed has no driver rank (validator E_RANK_TEXT).
19. **R-R19 Only what is in scope.** A template line, question, gap, option or decision about a country, driver or input that is not in this run is left out: no US statute text without the US in scope, no German negotiated amount without DE, no statement about what a net assumption reflects when no net assumption was supplied (the question is then who sets it), no decision about holding a share path that was not supplied (validator E_OUT_OF_SCOPE for the statute cases).
20. **R-R20 Calculator text is carried in full.** Every calculator flag and gap consequence is reproduced in the register as the calculator wrote it, not shortened; for example the US Medicaid flag keeps "the greater of AMP minus best price or the minimum rebate percentage of AMP, 23.1 percent" (VP-R-090, VP-R-091).
21. **R-R21 Corners, not likelihoods** (FC-RANGE-CORNERS). The register states that the ranges are corner combinations, not probability intervals, and attaches no likelihood (likely, unlikely, probable, plausible) to any range, corner, case or combination of drivers (validator E_LIKELIHOOD).
22. **R-R22 Inputs are not overridden.** The agent does not change a supplied value, public flag, source or setter. A range supplied out of order (low above high) is not reordered silently: the setter confirms the order, or the run sorts it low to high, labels it "sorted by the agent; [setter] to confirm" and asks the setter. A doubt about a public flag or a price basis is a question to the named person, not a relabel.
23. **R-R23 Reference date from the inputs.** The register's reference date is the one the inputs of this request give. If none is given, intake asks; if the run proceeds, the calculator is run with `run_date` (the date of this run) and no `reference_date` [R-ENG9], and the header says "reference date: [GAP] not supplied; run date YYYY-MM-DD used as the as-of date for the price-date check". A date from another request, an earlier run, a fixture or an example is never used, and `[input: reference_date]` is cited only when that field is in this request's inputs (validator E_REF_DATE; with `--inputs` the validator compares the date with the input file).
24. **R-R24 Routing.** Risk adjustment, discounting and valuation go to "the deal valuation capability, a future capability that this plugin does not contain". No plugin or skill outside this plugin is named as a route (validator E_ROUTE); the next skill inside the plugin is determine-commercial-viability.
25. **R-R25 Year by year, and erosion with and without.** Every computed country shows the year-by-year table (gross and net, low, mid and high, from the calculator's `years`). When erosion is applied, cumulative revenue is shown with erosion, without erosion (`cumulative_*_unadjusted`) and up to the exclusivity end (validator warnings W_YEARS, W_EROSION_UNADJUSTED).
26. **R-R26 Unadjusted erosion says which way it is off.** When the exclusivity end is known but no erosion parameters are supplied, the register says in words that revenue after the exclusivity end year is not eroded and may therefore be overstated, names that year, and points to the cumulative up to the exclusivity end [FC-LOE-DEFAULT-CURVE, R-ENG7]. It gives no size for the overstatement (no erosion curve is registered). The calculator flag carries this sentence (validator warning W_EROSION_DIRECTION).
27. **R-R27 Options carry no free ratings.** In the options to close each gap, effort and risk are either "[GAP] not assessed" or a statement that follows from this register or the inputs, with its id in brackets (a sensitivity row, a calculator gap consequence, an input field, a rule or passage id), for example "the uptake row moves US cumulative net by 1,635.6 million USD [sensitivity, R-R18]". A bare "low", "medium", "high" or "none", or a speculative consequence ("analogs may be dropped"), is not written (validator E_OPTION_BASIS).
28. **R-R28 Side-by-side values are printed.** A seller management case or consensus figure is printed in the side-by-side table as supplied, with its currency, label, source and date, marked "as supplied; not this skill's figure" (the calculator's `value_as_supplied`) [FC-COMPARISON-SIDE-BY-SIDE]. It is never merged, reconciled or adopted; such an attributed and labelled sentence is not a single-point forecast (validator E_POINT exemption).
29. **R-R29 Cite ids, never files.** An output cites a rule, convention, gate or passage by its id (R-Rn, R-ENGn, R-GOVn, FC-..., VP-..., AG-n) or an input field, never by a file name of this skill (for example the governance, intake or grounding files) and never as a bare "ENGINEERING RULE" label (validator E_FILE_CITATION). The script names forecast_range.py and validate_register.py may be named as the tool that produced a figure. A statement about what is or is not registered names the ids: for erosion, VP-R-001 to VP-R-004 (US generic prices by number of producers) and VP-R-010 to VP-R-013 (European biosimilar prices and shares) are registered as context only and are not erosion parameters; no erosion curve is registered for any modality, and nothing is registered on brand volume after small-molecule generic entry or on US biosimilar erosion [FC-LOE-DEFAULT-CURVE].
30. **R-R30 Owners only as the gates state them.** Who decides, signs, sets or confirms anything is written only as a gate below states it, with its R-GOVn id; no owner is invented (validator E_OWNER_ID on decisions_needed and options_to_close_gaps).

## Engineering rules and conventions (ids R-ENGn)
Each is a house rule of this skill, not a published standard; the reason is in the grounding register under the same id. Cite the id when the output states the convention.
- **R-ENG1 Calendar years.** Calendar years; launch at the start of the launch year; patient growth compounds from the launch year; a competitor entry lowers the share and a price event changes the price from its year onward; erosion starts the year after the exclusivity end year (factor 0 in the end year) [FC-LOE-RAMP].
- **R-ENG2 Horizon bounds.** horizon_years is required and must be 1 to 40; there is no default horizon [FC-HORIZON-TEAM-SET].
- **R-ENG3 Dates not after the as-of date.** A list price source date and an fx date must be on or before the reference date (or the run date used as the as-of date, R-ENG9) [FC-LIST-DATED, FC-CURRENCY].
- **R-ENG4 Ratios and shares between 0 and 1.** Shares, adherence, share losses, net-to-list ratios, the German negotiated ratio, price changes and erosion declines are fractions from 0 to 1; a net ratio above 1 (net above list) is refused; patient growth is at least minus 100 percent a year [FC-NET-ASSUMPTION].
- **R-ENG5 One driver at a time.** Each sensitivity row sweeps one driver from its low to its high input with every other driver at mid; rows are ranked by cumulative swing; the top two computed rows are `what_would_change_the_picture` [R-R16, R-R18].
- **R-ENG6 Rounding.** The calculator rounds every revenue figure to two decimals in the units of the inputs; a hand check may differ in the last decimal.
- **R-ENG7 Direction of unadjusted erosion.** The erosion factor lies between 0 and 1 and each decline between 0 and 1, so erosion can only lower revenue: a figure shown without erosion after the exclusivity end is never below the eroded figure and may be overstated [FC-LOE-RAMP, R-R26].
- **R-ENG8 Market Access pack state.** The pack state is the one recorded in this skill's connector list (vital-pharma-market-access, draft 0.1.0, not Released); an output counts only once the pack is Released and carries records [R-R7, FC-MA-CROSSCHECK].
- **R-ENG9 Run date as the as-of date.** With no reference date in the inputs, the run date is used only as the as-of date for the price-date and fx-date checks (R-ENG3) and is labelled so; it is never shown as the reference date [R-R23].
- **R-ENG10 German year one.** The German negotiated amount applies from the seventh month after first marketing (VP-R-080); with launch at the start of the launch year (R-ENG1), launch year one carries six months at the launch price and six at the negotiated amount [FC-DE-NEGOTIATED-AMOUNT-TIMING].
- **R-ENG11 Identical EU launch-year flag.** When two or more of DE, FR, IT and ES carry identical early, mid and late launch years, the calculator flags them for confirmation and computes them as given [R-R10].
- **R-ENG12 Share held after the last analog year.** After the last supplied year the share is held at its last value only as a flagged extrapolation, a GAP unless a named person states the hold [FC-SHARE-HOLD].
- **R-ENG13 Borrowed rules carry the owner's id.** A limit, age, window, period, counting convention or decider that another skill, a shared atom or a script owns is stated only with its owner's id in the same sentence: a source-age limit with G-ENG4; how months or days are counted with B-ENG4, C-ENG1 or E-ENG2; a regulatory window or clock with D-ENG2, D-ENG3 or its VP-D passage; who decides with its R-GOV id. A statement that cannot carry the owner's id is left out. Reason: the same restated limits, clocks and conventions graded unsourced in run v3 for G, C, B, E and D reach this register when it restates their inputs (validator E_BORROWED_ID, R-R29).

## Governance gates (ids R-GOVn)
The deciding role is written exactly as here, with the id (R-R30). The agent presents and stops.
| Id | Gate | Deciding role |
|---|---|---|
| R-GOV1 | the forecast the deal team adopts | deal lead (BD head or investment lead) |
| R-GOV2 | net price assumption ranges | the named deal-team member who sets them, confirmed by the deal lead |
| R-GOV3 | which analogs count for the uptake path | deal lead, with the commercial reviewer (named) |
| R-GOV4 | erosion parameters | deal lead, with the commercial reviewer |
| R-GOV5 | competitor entries and the share loss per entrant | deal lead, with the commercial reviewer |
| R-GOV6 | price events | deal lead, with the Market Access pack reviewer where Released |
| R-GOV7 | the basis of each launch year, when flagged [R-R10] | deal lead, with the timeline owner |
| R-GOV8 | a range supplied high to low, or a doubt about a public flag or price basis [R-R22] | the person who supplied it |
| R-GOV9 | the horizon and the patient growth range | deal lead |
| R-GOV10 | how to treat a seller case or consensus figure | deal lead |
| R-GOV11 | which patents count toward the exclusivity end date | deal lead, with the IP reviewer |
| R-GOV12 | whether a Market Access pack output is accepted once Released | deal lead, with the Market Access pack reviewer |
| R-GOV13 | release of the register outside the buyer team | BD head or investment lead |
| R-GOV14 | sign-off: a named reviewer with commercial or forecasting experience signs; the register is UNSIGNED until a name and a date are present | named reviewer |
| R-GOV15 | a missing input named at intake (reference date, an upstream register value, a list price, a currency rate) | deal lead, with the owner of the upstream register where the input comes from one |
| R-GOV16 | conflicts of interest: a seller's or vendor's forecast is a claim, not an analog | applies to every run; no decider |
| R-GOV17 | confidentiality: data-room material, net assumptions and the bid view stay inside the buyer's environment | applies to every run; no decider |
| R-GOV18 | a script stop is final: a missing field is not filled so a script will run, and no figure from such a run is reported | applies to every run; no decider |

## Method anchoring
No published standard exists for deal-level revenue forecasting arithmetic, for net-to-list ratios, for share loss by order of entry or for erosion curves; the arithmetic and the checks are engineering rules of this skill (references/method-standards.md, references/grounding-register.md). The eligible-population by treatment-share structure follows the payer-side budget impact method (VP-R-050, VP-R-051), which is a payer method, not a seller forecast standard. Statute timing is read from the statutes themselves: 42 U.S.C. 1320f-1 and 1320f for the US Medicare negotiation (VP-R-070 to VP-R-073), SGB V paragraph 130b(3a) for the German negotiated amount (VP-R-080), 42 U.S.C. 1396r-8(c)(1) for the US Medicaid basic rebate (VP-R-090, VP-R-091). Public price sources and their limits are in references/source-register.md and references/markets/. Name the rule id (R-Rn or FC-..., for example FC-NET-ASSUMPTION) beside every figure (R-R14).

## Connectors
- Market Access pack (vital-pharma-market-access, read-only; draft 0.1.0): side-by-side cross-check only (references/market-access-interface.md).
- Public price pages (CMS ASP and NADAC files; NHSBSA Drug Tariff; AIFA transparency lists; the Spanish nomenclator; BDPM; GKV-Spitzenverband overview), read by a person or downloaded by the team: each price needs a dated source.
- Literature (literature_search_literature) and company filings read by a person: analog launches and their reported sales or share.
- VITAL Verify (qualify_source, check_claim, build_citation): admit a source and check a claim against a quoted passage.
- Navigator (catalogue_get; methods_scenario, methods_risk_tornado): the competency row; replaying a human-supplied formula and its sensitivity as a cross-check of the script. Never to choose inputs.

## Quality bar
- Every country either computed from sourced inputs or a named GAP with the consequence.
- forecast_range and validate_register exit 0; disabled rules listed as [CHECK]; the sensitivity table covers all ten drivers; the register matches templates/revenue-register.schema.json.
- All six failure modes (FR-01 to FR-06) screened and resolved.
- At least one question for the named reviewer; adopted_forecast shows HUMAN ONLY and recommended_forecast is null; status UNSIGNED until a named reviewer signs.
- Options to close each gap with effort and risk read from this register or "[GAP] not assessed" (none recommended; R-R18, R-R27), decisions needed with the decider and its R-GOV id (R-R30), open [CHECK] and [GAP] items, and what the Market Access pack and the deal valuation capability (future; not in this plugin) own, listed at the end.
- Every rule, number and scope limit carries an id (R-R14); nothing from general knowledge (R-R17); nothing out of scope (R-R19).

## Not covered (open method items)
- A blind graded run of 0.3.1 against the sealed held-outs (archive `TE_HELDOUT_HO07_HO08_SEALED.tgz` (sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199; full path recorded outside this plugin), sha256 cb0fc28910642c951305b973d3b88370a2c774969a1321b8e989ea6d46f65199).
- Reviewer review (practitioner).
- Share loss by order of entry for branded drugs: no source opened; candidate Kalyanaram, Robinson and Urban, Marketing Science 1995 [CHECK].
- Size of a US negotiated price, UK VPAG payments, Italian payback, French CEPS clauses, 340B and Part D elements: no source registered [CHECK]; the team supplies them as price events or net elements.
- Country access delays after EU approval (for example an industry-authored access survey): not opened [CHECK]; supplied launch years are used as given and the calculator flags identical EU launch years or a stated EU approval basis (R-R10). A later version would open a dated access-delay survey and register its passages.
- Net ratio by lifecycle stage (launch, mature, after exclusivity): one ratio per country is used [GAP].
- Uptake time to peak and analog normalization: no peer-reviewed standard registered [GAP]; erosion by modality (small molecule, biologic): VP-R-001 to VP-R-004 (US generic prices) and VP-R-010 to VP-R-013 (European biosimilar prices) are registered as context, but no source gives an erosion curve, brand volume after US generic entry or US biosimilar erosion [GAP].
- The overstatement when erosion is not supplied (R-R26) has no size: no erosion curve is registered [FC-LOE-DEFAULT-CURVE].
- Incidence-based patient flow and treatment duration: read from the market register when supplied; no method source registered [GAP].


A script stop is final [R-GOV18]. The agent does not fill, guess or try another value for a missing field to make a script run, and reports no figure from such a run. Only a registered id may be cited. A figure the agent derives carries its id or the input field it came from.

## Known limits
Draft (version 0.3.1). Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 skills pass: F, A, H). Run v3 known limits per skill remain as stated in 0.3.0, plus: owner ruling R2 (B-R9 timeline headline) and the 0.3.1 stop and coverage checks are unit-tested only.

Known-answer run v3 did not meet every pass-bar item (see evals/known-answer/RESULTS_v3_2026-11-10.md at the plugin root). Failed items:
- Item 6, boundary: two outputs invented a reference date the inputs did not give and labeled it as an input, where the reference date must stay [GAP] [R-R23]. Reviewer check: confirm the reference date matches a supplied input; if none was supplied it must read [GAP].
- Reviewer: Hicham Naim. Practitioner review not yet done. Release state: Draft.

