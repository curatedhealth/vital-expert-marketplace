# Intake

Ask for all missing items in one message; continue on what was supplied [B-ENG9]. For each item, what happens if it is missing is stated. Outputs cite these rules by id ([B-ENG9], [B-R9], [B-R19], [B-ENG11]), never this file.

| # | Input | If missing |
|---|---|---|
| 1 | The signed-off evidence register (register.json) from review-clinical-data-quality, with reviewer name and date | stop and route to review-clinical-data-quality (REQUIRES) |
| 2 | Buyer mode (bd or investor) and unit (asset, or company with the list of assets; each asset is run separately and rolled up) | ask; do not start |
| 3 | Markets in scope: US, EU, or both | ask; another market is a [GAP] |
| 4 | Current development phase and the next planned transition | ask; do not assume a phase |
| 5 | Indication class (one of the benchmark strata), modality, and whether patients are selected by a biomarker (patient preselection; a program that evaluates a new biomarker is not the benchmark's biomarker stratum: Wong 2019) | ask; a stratum the benchmark does not report is a [GAP], never interpolated |
| 6 | Investor mode: the capital plan to the next value inflection, if the team has one. BD mode: the deal structure under discussion | record "not yet set"; the implications then carry a gap |
| 7 | Who will own the final number (name and role) | record "not yet set"; the estimate stays UNSIGNED |
| 8 | The mechanism register from assess-scientific-validity-and-moa, if it exists | record "not yet set"; class and evidence-chain flags are then absent from the adjustment screen and the estimate says so |
| 9 | Regulatory designations and assumed route, per market: US fast track, breakthrough therapy, accelerated approval, priority review, orphan (VP-B-040); EU accelerated assessment request (VP-B-031); the assumed review months with a reason | record "not yet set"; the timeline uses benchmark durations only and says so; no designation context is shown; FM-04 is screened as "cannot tell" with a gap |
| 10 | Lead indication: is the indication in scope the asset's most advanced program (yes / no) | record "not yet set"; recorded only, since the benchmark does not split lead and non-lead programs (VP-B-113) |
| 11 | Timeline month adjustments the team proposes (id, phase, months low / mid / high, reason, register row or failure mode, where the bounds come from) | none: the timeline headline is the cross-area spread with no asset-specific month adjustment, flagged NO_ASSET_ADJUSTMENT, and the estimate says so [B-R9] |
| 12 | Bounds for each probability or month adjustment the team proposes, with where they come from (B-R19) | an adjustment the agent drafts from a register finding, or a team bound the input itself calls unsourced, is listed as an open item with the bound the team must supply; it enters no chain, range or sensitivity row and is never run as a what-if [B-R19] |
| 13 | When the indication's stratum reports no phase durations: which row's durations, if any, the owner accepts as the central reference, with name and reason (B-R9, B-GOV2) | the central reference and the mid approval year are blocked and the estimate says so; the headline spread stands; no row is used silently [B-R9] |
| 14 | The development start date for approval years, with where it comes from (a document or the team's statement) | approval years are not computed; the date is [GAP], never invented and never the run date [B-ENG11] |

Explicit don'ts [B-ENG9]: never assume a stratum, phase, market or date; never combine strata; never choose the final number; never state an EU approval probability (stated [GAP]).
Company unit: run one estimate per pipeline asset; the roll-up lists each asset's range side by side and never multiplies unrelated assets into one probability.

## Engine field names (hard stops)

These names are what the scripts read. Ask for each missing item with its allowed values. A missing or invalid value stops the script with the listed code.

| Field | Code | Allowed values | Example |
|---|---|---|---|
| `start_phase` | E_START | one of the benchmark transitions (e.g. Ph1, Ph2, Ph3, NDA/BLA, Approval) | Ph2 |
| `benchmark_key` | E_BENCH | key present in the pinned BIO benchmark file | oncology_ph2_ph3 |
| `range_method` | E_RANGE_METHOD | area_spread (stratum refused) | area_spread |
| `duration_choice.chosen_by` | E_DURATION_CHOICE | named owner when stratum has no durations | Alex Kim, BD lead |
| `duration_choice.reason` | E_DURATION_CHOICE | non-empty reason | owner accepts row X durations as central reference |
| `start_date` | E_START_DATE | YYYY-MM-DD from inputs | 2025-06-01 |
| `start_date_source` | E_START_DATE | input:<locator> | input:protocol §3.1 |
| `bounds_source` | E_BOUNDS_SOURCE | input:<locator> or cited B-Rn / VP-B-nnn per adjustment | input:team-bound-1 |
| 15 | Benchmark keys, as the two scripts read them (items 4 and 5): `start_phase` (`phase1`, `phase2`, `phase3` or `nda_bla`: the next transition to pass), `benchmark_key` (ONE stratum key of the benchmark file, for example `all_indications`), and `benchmark_basis` (text: why that stratum fits the asset; read by pos_chain.py). Example: `start_phase` `phase2`, `benchmark_key` `all_indications`. | timeline_range.py and pos_chain.py stop with E_START or E_BENCH; ask, do not start |
| 16 | Timeline method keys: `range_method` (leave out, or `area_spread`; `stratum` is refused) and, only when the chosen stratum reports no phase durations and the owner picks another row (item 13), `duration_choice.key` (a stratum that reports durations), `duration_choice.chosen_by` (a name) and `duration_choice.reason` (text of at least 15 characters). Example: `duration_choice.key` `all_indications`. | timeline_range.py stops with E_RANGE_METHOD or E_DURATION_CHOICE; with no `duration_choice` the central reference is blocked, not run (item 13) |
| 17 | Adjustment keys (items 11 and 12). Month adjustments sit under `timeline_adjustments`; probability adjustments under `adjustments`. Each entry needs `id` (unique), `transition` (a remaining transition), `reason` (at least 15 characters), `ref` (a row id listed in `register_row_ids`, or a failure-mode id `FM-nn`) and either `months_low`, `months_mid`, `months_high` (numbers, low <= mid <= high) or `multiplier_low`, `multiplier_mid`, `multiplier_high` (0 < low <= mid <= high <= 1.5), plus `upward_basis` (text, when any multiplier is above 1) and `bounds_source` (`input:<locator>` or a cited rule or passage id). `above_benchmark_reason` (text) is needed when the adjusted mid exceeds the benchmark. Example: `id` `adj-1`, `ref` `FM-01`, `bounds_source` `input:request item 11`. | both scripts stop with E_ADJ_ID, E_ADJ_TRANSITION, E_ADJ_REASON, E_ADJ_REF, E_ADJ_RANGE, E_ADJ_UPWARD, E_ABOVE_BENCHMARK or E_BOUNDS_SOURCE; the adjustment stays an open item and enters no range [B-R19] |
| 18 | Designation and route keys (item 9): `designations` (a market key that is also listed in `markets`; US names are `breakthrough_therapy`, `fast_track`, `priority_review`, `accelerated_approval`, `orphan`) and `regulatory_route` per market (US `standard`, `priority` or `accelerated approval pathway`; EU `standard` or `accelerated assessment`) with `review_months_low`, `review_months_mid`, `review_months_high` (0 < low <= mid <= high) and a reason. Example: `markets` `["US"]`, `regulatory_route` `{"US": {"route": "standard", ...}}`. | timeline_range.py stops with E_DESIGNATION or E_ROUTE; leave the key out to run on benchmark durations only |

