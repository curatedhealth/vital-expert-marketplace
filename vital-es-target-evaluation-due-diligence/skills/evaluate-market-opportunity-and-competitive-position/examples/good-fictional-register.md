# Market register: FICTIONAL FX-801, chronic dermal fibrosis (bd, asset, markets US and EU; reference date 7 November 2026)

Reviewer: UNSIGNED [G-GOV6]    Status: Draft    Access inputs (price, coverage, access): GAP until the Market Access pack is Released [G-R4, G-GOV4]
(Every name, figure and source here is FICTIONAL.)

## Answer first
1. Addressable patients, US: 24,000 / 36,000 / 53,200 (low / central / high) = prevalence 120,000 / 150,000 / 190,000 (FICTIONAL registry report, 2021, United States) x diagnosed 0.5 / 0.6 / 0.7 x treated 0.4 (FICTIONAL claims study, 2022, United States). EU: 18,900 is the prevalent population (4.2 per 100,000 x a sourced 450 million denominator, 2020), not the addressable one: no EU shares were supplied.
   Orphan arithmetic: US prevalence of 150,000 persons is below the 200,000 line (ORPHAN-US-200K); EU 0.42 per 10,000 is not more than 5 (ORPHAN-EU-5PER10K). Designation is the regulator's act.
2. Competitors: one marketed infusion product; two pipeline entries. C1 (Phase 3, company statement of 4 August 2026) reads out in 2027. C2 (Phase 2, Recruiting as read on the registry record) rests on a registry record of 10 February 2025 alone (31% of a registry sample had a wrong or late-updated status, VP-G-052), 635 days old, over the buyer's limit of 365 days [G-ENG4; input field pipeline_max_age_days]: flagged.
3. Differentiation: 1 of 3 claims supported. Once-daily oral versus infusion points to row A-R2 on a head-to-head comparison. "Fewer infusion reactions than C1" is a cross-trial comparison: not counted. "Best-in-class efficacy" is a sponsor statement: not counted. What would change the picture: the EU diagnosed and treated shares (the EU figure is prevalent, not addressable); in the US the diagnosed share (0.5 to 0.7) drives the spread.

## Access inputs
GAP: price, coverage and access assumptions come from the Market Access pack (vital-pharma-market-access, draft 0.1.0, not Released); not used here; the viability skill cannot adjust for them.

## Failure-mode screen
| Mode | State | Register ref or reason | Gap |
|---|---|---|---|
| MG-01 | triggered | CF-01.02.06.2.1:population[0] | |
| MG-02 | triggered | CF-01.02.06.2.1:pipeline[1] | |
| MG-03 | triggered | CF-01.02.06.2.1:differentiation[1] | |
| MG-04 | not triggered | both populations carry source, year and the market's own geography; the EU figure is per 100,000 with a sourced denominator | |

## Questions
1. Seller: provide the head-to-head study report behind the dosing claim.
2. Reviewer: is a registry-only completion date for C2 enough, or should the sponsor be asked [G-GOV2]?
3. Seller: supply the EU diagnosed and treated shares, each with its source, year and geography [G-R1, G-R14].
4. Seller: supply the target product profile with its version and date [G-R14].
5. Buyer: what is the state of the Market Access pack, and who owns price, coverage and access assumptions [G-GOV4]?
6. Buyer: who will sign this register [G-GOV6]?

## Options to close each gap (none is recommended)
| Gap | Option | Effort | Risk | Who decides |
|---|---|---|---|---|
| EU diagnosed and treated shares | ask the seller for EU claims or registry shares with source, year and geography | low | the seller's figures are claims to check [G-GOV7]; source must be named | the named reviewer [G-GOV1] |
| EU diagnosed and treated shares | commission an EU claims or registry analysis | high | time and cost; country coverage may be partial | the deal lead (BD head) [G-GOV3] |
| C2 timing | ask the sponsor or check the other registry | low | the sponsor may not answer | the named reviewer [G-GOV2] |
| target product profile | ask the seller for its TPP with version and date | low | until supplied, claims are read against the seller's statements only [G-R2] | the deal lead (BD head) [G-GOV3] |
| access inputs | ask for the Market Access pack state and the owner's name | low | none beyond delay | the Market Access pack reviewer [G-GOV4] |

## Decisions needed and who decides
| Decision | Who decides |
|---|---|
| which case definition and population count for the decision | the named reviewer with market and clinical knowledge [G-GOV1] |
| sign-off of the register | the named reviewer [G-GOV6] |

## Open items
[GAP]: EU diagnosed and treated shares; the seller's target product profile.  Hand-off: determine-commercial-viability.

## Fact patterns and the passages they follow
Every fact below is fictional. The pattern behind it is documented in a registered passage of this skill's `references/verbatim-passages.json`; the real names behind the passages are kept outside the plugin by the publisher.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| population figures carry source, year, geography and measure; extrapolation justified | prevalence reporting points to consider; GATHER | VP-G-010, VP-G-011, VP-G-001 to VP-G-003 |
| orphan arithmetic uses each market's own threshold; designation is the regulator's act | statutory thresholds | VP-G-020, VP-G-021 |
| a competitor status from one registry is flagged and cross-checked | registry completion status is commonly inaccurate | VP-G-050, VP-G-051, VP-G-052 |
| a differentiation claim on two side-by-side trials is not counted | trial rates cannot be directly compared | VP-G-040 |
| the seller's TPP is read as supplied; the FDA guidance is a draft | FDA TPP notices | VP-G-030, VP-G-031 |
| overestimation context | consensus forecast outliers; systematic overestimation around launch | VP-G-060, VP-G-061, VP-G-062 |
| options carry effort and risk, none recommended, one or more per gap; decisions name the decider by gate id | house decision-ready format [G-ENG7, G-R14]; gates G-GOV1 to G-GOV6 | none |
