# Commercial viability register: FICTIONAL FX-801 (bd, asset, markets US and EU; reference date 7 November 2026)

Prepared by: FICTIONAL analyst J. Reyes    Reviewed by: UNSIGNED    Version: 2    Release state: Draft
Commercial decision: HUMAN ONLY (owner: [GAP] not named)    Recommended option: none
(Every name, figure and source here is FICTIONAL. Amounts are millions of USD, nominal peak annual sales.)

## Answer first
- Peak-sales range from 4 included analogs (US, USD, nominal) [H-R1, H-R2]: low 400, median 775, high 1,500. It is a range from analogs, not a forecast, not a point estimate and not a deal value; it is not adjusted for price, coverage or access. Leaving out each analog in turn moves the median between 650 and 900.
- Conditions: 6 met, 2 not met, 2 straddle a threshold, 1 gap. Not met: two class flags on the mechanism are not addressed (C-CL); 1 supported differentiation claim against the buyer's minimum of 2 (C-DF). Straddle: the buyer's hurdle of 700 lies inside the range 400 to 1,500 (C-HU); exclusivity wanted to 30 June 2037 is covered by the all-patents date of 31 December 2038 but not by the composition-only date of 1 March 2036 (C-EX); after the expected launch of 30 June 2029 [input: buyer.expected_launch_date] the all-patents date is 9 y 6 m 1 d (about 9.50 years) and the composition-only date 6 y 8 m 1 d (about 6.67 years) [H-ENG6]; which patents count is decided at gate [H-GOV4]. Gap: price, coverage and access (C-MA).
- What blocks: the Market Access pack is draft 0.1.0 and not Released, so the range may be overstated [H-R6, C-MA]. The decision owner has not been named.

### Routing and the request
Required upstream [H-R14]: evaluate-market-opportunity-and-competitive-position (C-G) met, its register signed; forecast-revenue-and-price-ranges not supplied (C-RV not evaluated).
Requests the rules do not allow [H-R15]: the request asked for "the number and a first-in-class premium". One peak-sales number: cannot be met [H-R1]; the range is given. A first-in-class premium: cannot be met [H-R11]; in the Austrian dossier study, forecast accuracy was not discernibly influenced by the degree of therapeutic benefit or the therapeutic area [VP-H-005; one country, 102 drugs], so no registered passage supports an uplift for a product feature; it is a question for the decision owner.

## Options (recommended: false on every option; none is ranked)
### GO (recommended: false)
Conditions that would have to hold: all eleven listed (C-A, C-F, C-B, C-D, C-G, C-CL, C-DF, C-EX, C-AN, C-HU, C-MA) [H-ENG5]. Evidence for: C-A, C-F, C-B, C-D, C-G, C-AN. Evidence against: C-CL, C-DF, C-EX, C-HU. What would change the call: C-CL and C-DF resolved; the buyer decides which patents count (C-EX) and whether 700 is the right hurdle (C-HU); Market Access records (C-MA).
### CONDITIONAL GO (recommended: false)
Conditions in place: the six that are met. Conditions precedent: C-EX, C-HU, C-MA. Conditions that would end it: C-CL, C-DF.
### NO-GO (recommended: false)
Conditions present: C-CL and C-DF. What would change the call: the straddling and gap conditions resolved the other way.

## Market Access hand-off
Pack: vital-pharma-market-access; state: draft 0.1.0 (not Released); records: 0. State: GAP. Consequence: the analog range is not adjusted for price, coverage or access and may be overstated.

## Failure-mode screen
| Mode | State | Register ref or reason | Gap |
|---|---|---|---|
| MH-01 | triggered | analog_range | |
| MH-02 | triggered | access_interface | |
| MH-03 | triggered | conditions[6] | |
| MH-04 | triggered | conditions[7] | |

## Options to close each gap (effort, risk)
| Gap | Option to close it | Who acts | Effort | Risk if left open |
|---|---|---|---|---|
| Market Access records (C-MA) | wait for the pack to be Released and read its records for FX-801 | Market Access pack owner | low for this skill; depends on the pack | the range may be overstated and no price or coverage assumption can be used |
| Analog comparability review | a named commercial reviewer reads the four analog rows and their sources | commercial reviewer | one review session | the range moves with the analog set (leave-one-out median 650 to 900) |
| Class flags (C-CL) | ask skill F whether sourced differentiation addresses the two flags | skill F owner | depends on the evidence | an unaddressed class precedent stays against every option |

## Ranking stability
- The three options are not ranked, so there is no option ranking to test.
- Hurdle test (C-HU, hurdle 700) on each leave-one-out range: straddles without A1 (650 to 1,500), A2 (400 to 1,500), A3 (400 to 1,500) and A4 (400 to 900). Stable: yes, the state does not change when any one analog is left out.
- The order of the open items (class flags and differentiation first, then exclusivity, hurdle and access) does not depend on any one analog.

## Decisions needed and who decides
| Decision | Who decides (role) | Name |
|---|---|---|
| The commercial decision: GO, CONDITIONAL GO or NO-GO | decision owner (BD head or investment lead) | [GAP] not named |
| Which analogs count and which are excluded | decision owner, with the named commercial reviewer | [GAP] not named |
| Which patents count toward the effective exclusivity end | decision owner, with the IP reviewer | [GAP] not named |

## Questions for the decision owner
1. Is a hurdle of 700 the right test given the range runs from 400 to 1,500?
2. Counsel: which patents count toward the effective exclusivity end?

## Open items
[CHECK]: no forecast-error band applied (results not read).  [GAP]: Released Market Access records; a reviewer's view on analog comparability.  Hand-offs [H-R6]: price and revenue ranges from forecast-revenue-and-price-ranges (C-RV); coverage and access from the Market Access pack, whose price figures are a side-by-side cross-check only; deal value to the valuation capability (not in this release).

## Fact patterns and the real precedents they follow
Every fact below is fictional. The pattern behind it is documented in a registered passage of this skill's `references/verbatim-passages.json` (or of the skill named); the real names behind the passages are kept outside the plugin by the publisher.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| peak sales as a range from four dated analogs with n and leave-one-out | practitioner analog-selection criteria (not a standard) | VP-H-030 to VP-H-032 |
| forecast optimism is context; no band applied | forecast error in Austrian dossiers (one country) | VP-H-001 to VP-H-005 |
| the Cha band is disabled | article body paywalled | none ([CHECK] row H1a) |
| access conditions: GAP until the Market Access pack is Released; access failure evidence has scope | withdrawals after AMNOG (Germany); ATMP withdrawals (ATMPs only) | VP-H-020 to VP-H-022 |
| option dimensions: strategy fit and the landscape at launch | practitioner in-licensing framework (not a standard) | VP-H-040, VP-H-041 |
| exclusivity conditions read from skill C; EU ten years | Directive 2001/83/EC Art 10(1) | VP-H-050, VP-C-071, VP-C-072 |
| all three options shown, each with recommended: false, none ranked; the decision is human only | a practitioner closing recommendation of three options (not a standard) | VP-A-143 |
| ranking stability by leave-one-out and decisions needed with who decides | plugin design (ENGINEERING RULE HURDLE-LOO-STABILITY); governance gates | none |
| forecast optimism also seen in US pre-launch estimates; context only | US budget-impact estimates (industry-funded, non-random sample) | VP-H-060 to VP-H-064 |
