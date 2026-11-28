# Intake

Ask for every missing item in one message. Do not start on assumptions [G-ENG1]. An output cites the rule ids below, never this file's name [G-R8].

| # | Input | If missing |
|---|---|---|
| 1 | Buyer mode (bd or investor), unit (asset, or company with the list of pipeline assets; one run per asset, then a roll-up), markets in scope (US, EU, or both, and the countries DE, FR, IT, ES, UK when the revenue skill will follow; another market is a [GAP]), and the `reference_date` for all sources (never invented, never the run date; if not supplied it is a [GAP] [G-ENG9]). | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |
| 2 | The asset and indication: active substance or code, modality, the specific patient population the target product profile claims, and the target product profile itself if the seller has one (route, schedule, efficacy, safety, convenience attributes). | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |
| 3 | Population sources the buyer already trusts: registry reports, epidemiology papers, claims studies, with the year and the geography of each figure and the case definition used. Any share diagnosed, treated, eligible by label, by line of therapy or by biomarker, each named by kind with source, year and geography. A figure from another geography is recorded as a GAP for that market, not used. | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |
| 4 | For the EU: the total population used as the denominator, with its source and year. | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |
| 5 | Standard of care and unmet need: guidelines, reviews and the seller's account, with sources. | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |
| 6 | Competing marketed products and competing pipeline the buyer knows of, with sources and dates. Any competitor signals from the Market Access pack. | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |
| 7 | The clinical evidence register (skill A) and mechanism register (skill F) for the asset, with their row ids, so that differentiation claims can point to them. If either is missing, say so: differentiation claims then stay "not counted". | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |
| 8 | The buyer's limits, if any: maximum age of a population figure in years, maximum age of a pipeline source in days (input fields max_figure_age_years and pipeline_max_age_days; no default limit is assumed [G-ENG4]). | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |
| 9 | The state of the Market Access pack and the name of the person who owns price, coverage and access assumptions [G-GOV4]. | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |
| 10 | The name of the reviewer who will sign the register [G-GOV6]. | ask in the one message; do not start on an assumption; record a [GAP] if it cannot be supplied |

Rules:
- If 1 and 2 are missing, ask [G-ENG1].
- A figure you were not given is a [GAP] with the consequence stated, never an estimate [G-R1, G-R9].
- One market's GAP does not stop the others; the register continues on what was supplied [G-ENG2].
- The company unit runs one register per asset; the roll-up lists assets side by side and never merges populations across assets or indications [G-ENG3].
- Inputs are used as supplied; a source that contradicts its field is a GAP and a question, never an edited input [G-ENG8].
- Every item still missing at the end gets a question and an option [G-R14].

## Engine field names (hard stops)

These names are what the scripts read. Ask for each missing item with its allowed values. A missing or invalid value stops the script with the listed code.

| Field | Code | Allowed values | Example |
|---|---|---|---|
| `reference_date` | E_DATE | YYYY-MM-DD from intake; never invented; never the run date | 2026-10-01 |
| `asset.name` | E_ASSET | non-empty asset name | Compound X |
| 11 | Engine keys for items 1 and 2, as the input spells them: `reference_date` (YYYY-MM-DD; never the run date), `asset.name` (text: active substance or code) and `markets[].market` (one of `US`, `EU`, `DE`, `FR`, `IT`, `ES`, `UK`). Example: `reference_date` `2026-06-30`, `asset.name` `drug-x`, `markets[].market` `US`. | market_check.py stops with E_DATE, E_ASSET or E_MARKET; ask, do not start |
| 12 | Population keys (items 3 and 4), per market: `population.unit` (`persons`, `per_100000` or `per_10000`), `population.year` and `shares[].year` (not after the year of `reference_date`), `shares[].kind` (`diagnosed`, `treated`, `eligible_by_label`, `line_of_therapy`, `biomarker` or `other`) and `shares[].fraction` (0 to 1; a range gives `low` and `high`, or a `central` value). Example: `population.unit` `persons`, `shares[].kind` `diagnosed`, `shares[].fraction` `0.62`. | market_check.py stops with E_UNIT, E_YEAR or E_SHARE on a value outside the list or range; a figure without source, year or geography is a [GAP] for that market, not a stop |
| 13 | Pipeline and differentiation keys (items 6 and 7): `pipeline[].source.ref` and `pipeline[].source.date` (YYYY-MM-DD, not after `reference_date`), `differentiation[].comparison_type` (`head_to_head`, `indirect`, `cross_trial` or `none`) and `differentiation[].basis[].kind` (`evidence_register`, `mechanism_register`, `sponsor_statement` or `publication`). Example: `pipeline[].source.date` `2026-05-01`, `differentiation[].comparison_type` `indirect`. | market_check.py stops with E_PIPELINE, E_COMPARISON or E_BASIS; an entry without a dated source is not used |

