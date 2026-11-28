# Good example (fictional asset FX-101; not a real product)

Inputs: evals/fixtures/good-input.v3.json (phase 2; neurology; BD; US and EU; adjustments A1, A2; timeline adjustment T1; every bound with its input locator; a fictional start date with its locator). Output: evals/fixtures/good-estimate.v3.json, which passes scripts/validate_estimate.py. Every number below is printed by the scripts on that input.

## Answer first (three lines)
1. Overall probability from phase 2 to US approval: low 5.9%, mid 8.9%, high 11.7% [B-R5]; benchmark before adjustment 12.3% (technical 14.2%, regulatory 86.7%; VP-B-010) [B-R1]. EU approval probability [GAP] [B-R7].
2. Timeline from phase 2 start to an approval decision: 78 to 144 months, the cross-area spread plus T1 (0 / 12 months at the ends) [B-R9]; central reference inside it 114 months, the neurology row (3.7 + 3.7 + 1.6 years, VP-B-014) plus T1 mid 6 months [B-R9], not a forecast point; not a confidence interval [B-R5].
3. Drivers: A1 phase 2 reliability (register R1) moves the overall mid by -2.2 points; A2 manufacturing evidence (FM-08) by -1.0 point [B-R4]. Final number UNSIGNED [B-R6, B-GOV5].

## Register
**Benchmark first** (B1, Fig 2 p.7): phase 2 to 3 26.8% (n=504), phase 3 to NDA/BLA 53.1% (n=226), NDA/BLA to approval 86.7% (n=165). Wilson 95% intervals (sampling of the benchmark only; not used in the range): 23.1% to 30.8%, 46.6% to 59.5%, 80.7% to 91.1%. Lead indication: not split in B1 ([GAP], VP-B-113) [B-R11]. LOW_N [B-ENG1]: no transition flagged (smallest n 165, VP-B-010).

| Id | Transition | Multiplier low / mid / high | Bounds source [B-R19] | Reason | Reference | Effect on overall mid |
|---|---|---|---|---|---|---|
| A1 | phase 2 | 0.6 / 0.8 / 0.95 | input:good-input.v3.json adjustments A1 (team bound) | one phase 2 trial with 22% missing week-12 data, no sensitivity analysis | R1 (FM-02) | -2.2 points |
| A2 | NDA/BLA | 0.8 / 0.9 / 1.0 | input:good-input.v3.json adjustments A2 (team bound) | no manufacturing section supplied | FM-08 | -1.0 point |

Each bound carries its input locator; an adjustment without one would be refused (E_BOUNDS_SOURCE) and listed as an open item, never run as a what-if [B-R19]. Attrition rank for the neurology row from phase 2 (pos_chain `attrition_rank`): phase 2 to 3 (73.2% do not advance), then phase 3 to NDA/BLA (46.9%), then NDA/BLA to approval (13.3%) [B-R22].

**Timeline.** Headline [B-R9]: per phase the smallest and largest disease-area average (VP-B-014; rows per B-ENG5): phase 2 to 3 2.9 years (ophthalmology) to 5.0 years (urology), phase 3 to NDA/BLA 2.8 (psychiatry) to 4.2 (cardiovascular), NDA/BLA to approval 0.8 (oncology) to 1.8 (endocrine, others, psychiatry); summed and T1 added at its low and high, 78 to 144 months. LOW_N_DURATION [B-ENG1]: the phase 2 ends rest on ophthalmology (duration n 71) and urology (duration n 6), the phase 3 ends on psychiatry (40) and cardiovascular (58); shown, not changed. Central reference [B-R9]: the neurology row's own durations 3.7, 3.7 and 1.6 years plus T1 mid 6 months (larger phase 3 sample because of missing-data uncertainty, R1) = 114 months. Approval years from the fictional start date 2027-01-01 (input:good-input.v3.json start_date) [B-ENG11]: early 2033, mid 2036, late 2039 [B-ENG4]. EU assessment 150 or 210 days excluding clock stops (VP-B-031); clock stops [GAP] [B-R14]. Had the stratum reported no durations (for example a rare-disease row), the headline would stand and the central reference and mid approval year would read blocked until the owner chose a duration row [B-R9, B-GOV2, B-R18].

**Designation context.** None stated at intake; FM-04 not triggered. Had the team stated breakthrough therapy, the timeline output would show -479 days (95% CI -953 to -5) from B13 with applied: no.

**Failure-mode screen.** FM-01 not triggered (mid below benchmark); FM-02 triggered (R1); FM-03 not triggered (no upward adjustment); FM-04 not triggered (no expedited route assumed); FM-06 cannot tell (gap G2: no safety listing); FM-08 triggered (A2).

**Gaps.** G1 EU approval probability: the registered EU sources count opinions among applications, with withdrawals and a different denominator (VP-B-032, VP-B-033) [B-R7]; G2 safety data listing (blocks the FM-06 screen); G3 EU clock-stop days (blocks an EU total for this asset) [B-R14].

## Options with effort and risk (BD; recommended: no for each)
| Option | Driver | Effort | Risk |
|---|---|---|---|
| Tie a milestone to confirmation of the phase 2 effect with complete week-12 data; phase 2 to 3 is the transition the neurology row loses most programs at [B-R22] | A1 | low | seller may resist |
| Ask for the manufacturing section before signing | A2 | low | timetable slips if late |

## Ranking stability
Drivers are the sensitivity rows A1, A2 (probability) and T1 (months) [B-R4]. A1 stays first with A2 present or removed; the order does not change.

## Decisions needed and who decides
Stratum: BD head or investment lead, advised by the development reviewer [B-GOV1]; adjustments A1, A2, T1 and bounds: BD head or investment lead [B-GOV4]; final number: the named owner of the number [B-GOV5].

## Open items
[CHECK]: Navigator tornado cross-check not run in this example. [GAP]: G1 to G3. Routed, not answered here [B-R7]: peak-sales range (determine-commercial-viability); revenue and price ranges (forecast-revenue-and-price-ranges); deal value (deal valuation capability, outside this plugin). Next skill: evaluate-regulatory-pathway-and-legal-risk; determine-commercial-viability.

## Fact patterns and the precedents they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage of this skill's `references/verbatim-passages.json`; the real names behind the passages are kept outside the plugin by the publisher.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| the neurology stratum is the benchmark | the benchmark's disease-area table | VP-B-010 |
| the benchmark success is advanced divided by advanced plus suspended | the report's definition | VP-B-004 |
| phase durations are averages; the headline is the cross-area spread with the row as central reference [B-R9] | the report's duration statement and table | VP-B-003, VP-B-014 |
| Wilson interval per transition | NIST e-Handbook 7.2.4.1 | VP-B-130, VP-B-131 |
| lead indication not split | the report's methodology | VP-B-112, VP-B-113 |
| breakthrough designation context -479 days | Brown et al. 2022 | VP-B-124 |
| EU assessment 150 or 210 days excluding clock stops | EMA accelerated assessment page | VP-B-031 |
| the phase 2 adjustment sized to the register's replication status | phase 2 results not confirmed in phase 3 | VP-A-080, VP-A-081 (skill A register) |
| a manufacturing-evidence adjustment (A2) | trade-press report of complete response letters; a secondary source, so the pattern is PARTIAL in skill A; the bounds are the team's input, not the source's [B-R19] | none |
