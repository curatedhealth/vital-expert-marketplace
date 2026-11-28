# Good example (fictional asset RX-640; not a real product)

Inputs: signed registers upstream (market, timeline, exclusivity); BD buyer; US and DE; reference date 2026-11-07 [input: reference_date] (when a request gives none, the header reads "reference date: [GAP] not supplied; run date YYYY-MM-DD used as the as-of date for the price-date check" [R-R23, R-ENG9]); horizon 13 years set by the deal team (evals/fixtures/good-forecast-input-v2.json and good-register-v4.json). Every name, figure and source is FICTIONAL.

Reviewer: UNSIGNED [R-GOV14]    Adopted forecast: HUMAN ONLY (owner: FICTIONAL deal lead) [R-GOV1]    Recommended forecast: none    Status: Draft
Basis: unrisked and undiscounted ranges; list and net kept separate; country by country in its own currency.
Range construction: low and high combine every driver at its low-revenue or high-revenue value at once; corner combinations, not probability intervals.

## Answer first
1. US peak-year net revenue ranges from 51.7 million to 762.2 million USD (low to high, mid 240.4 million); Germany from 6.9 million to 93.5 million EUR (mid 26.5 million). Net is an ASSUMPTION set by a named deal-team member. Ranges, not a forecast and not a deal value. [scripts/forecast_range.py]
2. The probability of success (7 to 15 percent) is shown beside the ranges and is not applied. The seller management case for the US sits above this skill's high end; it is shown side by side, not reconciled.
3. What would change the picture: uptake and patients have the largest cumulative swing in both countries (sensitivity table below) [R-R18]. German erosion parameters are a GAP. Which forecast to adopt is a decision for the deal lead.

## Per-country inputs
| Country | Currency | Patients (low / mid / high) | Growth range (source) | Launch early / mid / late | Exclusivity end | List price (source, date) | Price events | Net ASSUMPTION (setter; elements) | Uptake (years; hold) | Competitor entries |
|---|---|---|---|---|---|---|---|---|---|---|
| US | USD | 30,000 / 43,200 / 53,200 | 0 / 1 / 2 % a year (P-US-2) | 2029 / 2030 / 2031 | 2036-12-31 | 80,000 / 90,000 / 100,000 per patient-year (L-US-1, 2026-09-15) | US-IRA from 2039 / 2040 / 2041, price down 20 / 35 / 50 % (IRA-1, M. Teague); earliest year the statute allows: 2039 (approval 2029-10-15, drug) | 0.55 / 0.65 / 0.75 (M. Teague; Medicaid basic rebate and commercial rebates listed) | years 1 to 3; hold stated by M. Teague | C1 (CF-01.02.06.2.1:pipeline[0]) from 2031 / 2032 / 2033, share down 10 / 20 / 30 % (S-1) |
| DE | EUR | 4,000 / 6,000 / 8,000 | 0 / 0 / 1 % a year (P-DE-1) | 2029 / 2030 / 2031 | 2035-06-30 | 60,000 / 70,000 / 80,000 (L-DE-1, 2026-09-20) | negotiated amount 60 / 75 / 90 % of the launch price from month seven (N-DE-1, M. Teague) | 0.6 / 0.7 / 0.8 (M. Teague) | years 1 to 2; hold stated by M. Teague | none, stated by M. Teague |

## Revenue ranges
| Country | Peak year (low / mid / high) | Peak gross | Peak net | Cumulative gross | Cumulative net | Cumulative without erosion (gross / net) | Cumulative to exclusivity end (gross / net) | Erosion applied |
|---|---|---|---|---|---|---|---|---|
| US | 2033 / 2036 / 2032 | 94.1 to 1,016.2 million USD (mid 369.8) | 51.7 to 762.2 million USD (mid 240.4) | 553.4 to 9,773.9 million USD | 304.4 to 7,330.4 million USD | 787.9 to 11,864.8 / 433.4 to 8,898.6 million USD [R-R25] | 458.6 to 6,828.5 / 252.3 to 5,121.4 million USD | yes (E-1) |
| DE | 2032 / 2031 / 2041 | 11.5 to 116.8 million EUR (mid 37.8) | 6.9 to 93.5 million EUR (mid 26.5) | 121.0 to 1,376.7 million EUR | 72.6 to 1,101.4 million EUR | not applicable: no erosion applied | 51.8 to 692.9 / 31.1 to 554.3 million EUR | no: GAP, [CHECK] FC-LOE-DEFAULT-CURVE; revenue after 2035 is not eroded, so it may be overstated; read the cumulative to the exclusivity end [R-R26, R-ENG7] |

## Year by year (US, first years shown; the register shows every year of the horizon for every computed country) [R-R25]
| Country | Year | Gross low / mid / high (million USD) | Net low / mid / high (million USD) |
|---|---|---|---|
| US | 2030 | 0.0 / 124.4 / 683.7 | 0.0 / 80.9 / 512.8 |
| US | 2031 | 23.5 / 282.7 / 996.3 | 12.9 / 183.8 / 747.2 |
| US | 2032 | 58.8 / 355.4 / 1,016.2 | 32.3 / 231.0 / 762.2 |

Hand check, Germany mid, 2031 (second year): 6,000 patients x 12% share x 70,000 EUR x 0.75 negotiated ratio = 37,800,000 gross; x 0.7 net = 26,460,000.

## Sensitivity and ranking stability (net basis; cumulative swing, millions)
| Country | Driver | Cumulative swing | State |
|---|---|---|---|
| US | uptake | 1,635.6 | computed |
| US | patients | 1,001.1 | computed |
| US | launch year, net ratio, competitor entry, adherence, list price, erosion, patient growth, price events | 586.0 down to 81.2 | computed |
| DE | uptake | 255.4 | computed |
| DE | patients | 202.6 | computed |
| DE | price events, list price, net ratio, launch year, patient growth | 118.6 down to 18.1 | computed |
| DE | adherence | | GAP: not supplied |
| DE | erosion | | GAP: end date known, no parameters |
| DE | competitor entry | | not applicable: none enters, stated by M. Teague |

Ranking stability: the US and Germany are in different currencies and no dated rate was supplied, so they are not compared or ordered against each other [R-R4, FC-CURRENCY]. Within each country, uptake and patients stay the two largest drivers by cumulative swing.

## Side-by-side cases (never merged)
| Case | Country | Metric | Value as supplied | Source and date | Position |
|---|---|---|---|---|---|
| seller management case | US | peak net | USD 900,000,000 (point figure as supplied; not this skill's figure) [comparison_cases[0].value, R-R28] | DR-14, 2026-10-01 | above this skill's high (762.2 million USD) |
Published forecasts have run high (VP-H-001, VP-H-010, VP-R-101); the difference is a question for the reviewer.

## Market Access cross-check
| Country | Pack output supplied? | Pack state | Market Access peak net revenue | Counted? |
|---|---|---|---|---|
| US | no | draft 0.1.0, not Released [R-ENG8] | none | no [R-R7] |
| DE | no | draft 0.1.0, not Released [R-ENG8] | none | no [R-R7] |

## Failure-mode screen
| Id | State | Register reference, reason or gap |
|---|---|---|
| FR-01 | not triggered | ranges only; the seller case is side by side, not adopted |
| FR-02 | cannot tell | gap G1: no written comparability basis for the analogs |
| FR-03 | not triggered | list and net separate; net named and labelled; US elements listed |
| FR-04 | triggered | CF-01.02.06.2.2:countries[1].sensitivity (German erosion is a GAP) |
| FR-05 | not triggered | launch years from the timeline ranges; launch year swept |
| FR-06 | not triggered | each country has its own inputs and currency |

## Questions for the named reviewer
1. Which deal-team member adopts a forecast, and from which cases?
2. Why does the seller management case sit above the US high end: patients, share or price?

## Options to close each gap (none is recommended)
| Gap | Option | Effort | Risk | Who decides |
|---|---|---|---|---|
| G1 analog comparability | the commercial reviewer writes the basis for each analog | [GAP] not assessed | the uptake row moves US cumulative net revenue by 1,635.6 million USD between its low and high inputs [sensitivity, R-R18] | deal lead, with the commercial reviewer (named) [R-GOV3] |
| DE erosion parameters | the team supplies a sourced German erosion range | [GAP] not assessed | no erosion curve is registered for any modality; VP-R-001 to VP-R-004 (US generic prices) and VP-R-010 to VP-R-013 (European biosimilar prices) are context only, not erosion parameters, so the range is a team input [FC-LOE-DEFAULT-CURVE, R-R29] | deal lead, with the commercial reviewer [R-GOV4] |
| DE erosion parameters | leave the GAP and read only the cumulative to the exclusivity end | [GAP] not assessed | German revenue after 2035 stays not eroded and may be overstated [R-R26, R-ENG7] | deal lead, with the commercial reviewer [R-GOV4] |

## Decisions needed and who decides
| Decision | Who decides |
|---|---|
| which forecast, if any, the deal team adopts | deal lead (BD head or investment lead) [R-GOV1] |
| whether the seller case difference is accepted, questioned or rejected | deal lead [R-GOV10] |

## Open items
[CHECK]: FC-LOE-DEFAULT-CURVE, FC-ENTRY-ORDER-DEFAULT, FC-UPTAKE-DEFAULT, FC-NET-DEFAULT-RATIO.  [GAP]: G1 analog comparability; DE erosion parameters; DE adherence.  Next: determine-commercial-viability; risk adjustment and discounting belong to the deal valuation capability, a future capability that this plugin does not contain [R-R24].

## Fact patterns and the passages they follow
| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| revenue as spans with the note that forecasts run high; seller case beside it | published and consensus forecasts have run high | VP-H-001, VP-H-002, VP-H-010, VP-R-101 |
| net is an assumption range with a setter's name; Medicaid basic rebate listed | net prices are confidential or differ by payer; statutory Medicaid rebate | VP-R-021, VP-R-023, VP-R-090, VP-R-091 |
| US negotiation not before 2039 for a drug approved in October 2029 | 7 years after approval as of February 1 two years before | VP-R-070, VP-R-072, VP-R-073 |
| German negotiated amount from month seven | SGB V paragraph 130b(3a) | VP-R-080 |
| list price per country from a dated public page | CMS ASP files are dated by effective year | VP-R-030 |
| the funnel patients x share x adherence x price | eligible population by treatment mix | VP-R-050, VP-R-051 |
| sensitivity on every driver | alternative scenarios from the decision maker's view | VP-R-052 |
| no erosion applied without sourced parameters | generic prices fall with the number of competitors (context) | VP-R-001, VP-R-002 |
| competitor share loss is a team input | no order-of-entry source opened (FC-ENTRY-ORDER-DEFAULT [CHECK]) | none |
| the probability of success displayed, not applied | scope rule R-R2 (no passage) | none |
