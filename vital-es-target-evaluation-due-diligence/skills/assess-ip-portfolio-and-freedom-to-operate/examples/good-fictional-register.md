# Good example (fictional asset FX-201; not a real product, company or license)

Inputs: the skill's fictional input and register fixtures (good-exclusivity-input, v2 and v3 registers); BD buyer; asset unit; US and EU.

Scope: a patent and exclusivity landscape, not a freedom-to-operate report [C-R7; VP-C-100, VP-C-101]. FTO opinion: HUMAN ONLY [C-GOV1]; request status [GAP] (the inputs do not say it was requested) [C-R14]. Reviewer: UNSIGNED [C-GOV9]. Documents read as of: 2026-11-06 [input: as_of_date].

**Answer first**
- Effective exclusivity date, US: composition patent only 2029-06-29 [US-PTE-TESTING-HALF, US-PTE-APPROVAL-PHASE-FULL]; all patents 2031-02-01 [input: patents.P2.expiry]. EU: both views 2031-06-30 [EU-SPC-DURATION]. The five-year new-chemical-entity period [US-NCE-5Y] ended on or before the as-of date (its end, 2022-03-01 [US-NCE-5Y], is before 2026-11-06 [input: as_of_date]) [C-ENG4].
- US patent term extension on P1 adds 1,095 days [US-PTE-PHASES] (the 1,461-day testing phase [US-PTE-PHASES, VP-C-016] halved to 730 [US-PTE-TESTING-HALF, VP-C-012], plus the 365-day approval phase [US-PTE-APPROVAL-PHASE-FULL]), taking the expiry from 2026-06-30 [input: patents.P1.expiry] to 2029-06-29 [US-PTE-TESTING-HALF]; neither cap binds [US-PTE-CAP-5Y, US-PTE-CAP-14Y]. Diligence reductions were given as 0 by the seller [input: pte.diligence_reduction_testing_days; US-PTE-DILIGENCE]; counsel confirms [C-GOV3].
- EU SPC on E1 is capped at the five-year maximum [EU-SPC-DURATION, VP-C-062]: E1 expiry 2026-06-30 [input: patents.E1.expiry] to 2031-06-30 [EU-SPC-DURATION].
- Biggest open questions for counsel: (1) written description support for the F1 composition claims (IP-01, cannot tell: file wrapper missing); (2) whether the change-of-control clause in the Alpha University license (s.12.1) needs consent for this deal (IP-02, triggered); (3) the freedom-to-operate opinion, including the paragraph IV notice letter D1: HUMAN ONLY [C-GOV1].
- EU reform not yet law: current rules used [VP-C-091].

**What the v2 input adds** (the v2 register fixture passes the register validator [C-ENG6]):
- 156(a) table for P1 [VP-C-200 to VP-C-202]: first permitted marketing, never extended, owner of record applied, term not expired, regulatory review period: all met, so the extension is not CONDITIONAL. With the original input these three inputs are [GAP] and the extension shows CONDITIONAL. [US-PTE-ELIGIBILITY]
- Patent term adjustment of 30 days on P1 [input: patents.P1.pta_days; US-PTA-IN-BASE] moves its base expiry to 2026-07-30 [US-PTA-IN-BASE] and the composition-only date to 2029-07-29 [US-PTE-TESTING-HALF]; with no pta_days the register carries a GAP instead [C-R11].
- Paragraph IV notice D1 on P2, received 2025-02-01 [input: us.paragraph_iv]: the 45-day suit window [US-PIV-30M-STAY] ends 2025-03-18 [US-PIV-30M-STAY], before the as-of date 2026-11-06 [input: as_of_date]; no action recorded [input: disputes D1], so "the approval shall be made effective immediately" for that certification and no 30-month period applies [VP-C-205, C-R16]. The new-chemical-entity interplay is [CHECK] and no four-year date is stated [US-NCE1-4Y, C-R11].
- No indication-limited period is in force, so the dates with and without them are the same [C-R8].
- Search scope for counsel: compound, tablet formulation and use in the approved indication; US and EU [C-R6]; composition, formulation and method-of-use claims; cut-off 2026-11-06 [input: search cut-off]; one competitor family supplied by the BD team; no results returned yet [C-R14].

**What the v3 register adds** (the v3 register fixture passes the register validator [C-ENG6]):
- scope_statement calls the register a landscape and not a freedom-to-operate report [C-R7].
- effective_dates lists each date with its rule ids (US all patents 2031-02-01 [US-PTA-IN-BASE, C-R5]; US composition only 2029-06-29 [US-PTE-TESTING-HALF, US-PTE-APPROVAL-PHASE-FULL, US-PTE-CAP-5Y, C-R5]); EU dates wait on gap G2 and carry no date [C-R10, C-R11].
- Patent term extension, one patent per review period [US-PTE-ONE-PATENT, VP-C-014]: P1 is named and filed inside the 60-day period [US-PTE-DEADLINE-60D]; for P2 the register shows its window status, the consequence with no application inside the period (VP-C-015), and the extension it would get if it were the one extended, as an ALTERNATIVE only; which patent is extended is a decision for patent counsel with the owner [C-R4, C-GOV4].
- Regulatory periods show the base end and the end after each addition, each with its rule id [C-R16].
- next_skill names evaluate-regulatory-pathway-and-legal-risk, which needs this exclusivity register (effective dates, periods, disputes) as an input, and determine-commercial-viability, which needs both effective-date views [C-R17].
- An expiry the seller does not give is computed from the filing date only under C-R9 [US-TERM-20Y, EP-TERM-20Y] and labeled computed; here every expiry is supplied.

**Options (recommended: no for each).**
| Gap | Option | Effort | Risk |
|---|---|---|---|
| G1 file wrapper | ask the seller before signing | low | delay |
| IP-02 consent | make licensor consent a closing condition | medium | licensor may seek new terms |
| G2 E1 claims | ask counsel to read the E1 claims against the active ingredient | low | none to the timetable |

**Ranking stability.** The US all-patents and composition-only dates differ; the EU dates do not [C-R5]. A PTA figure for P1 or P2 moves the US dates later [US-PTA-IN-BASE]; a failed 156(a) condition [US-PTE-ELIGIBILITY] moves the composition-only date back to the base expiry. No date is put on a [GAP] input [C-R11, C-R12].

**Decisions needed.** Which patents and periods count (named IP reviewer with the BD head or investment lead) [C-GOV2]; which US patent is extended [US-PTE-ONE-PATENT, C-R4] (patent counsel with the owner) [C-GOV4]; the freedom-to-operate opinion (patent counsel, named) [C-GOV1]; materiality of the consent clause (BD head or investment lead, with counsel) [C-GOV7].

**Open items.** Next skills: evaluate-regulatory-pathway-and-legal-risk (input: this exclusivity register); determine-commercial-viability (input: both effective-date views) [C-R17]. Register check [C-ENG6]: no finding.

**Why this is good:** every date, period, clock and statute section names its id; both effective dates are shown; whether a period has ended is said only against the as-of date in the inputs; the question that only counsel can answer is a question, not a conclusion; gaps say what they block.

## Fact patterns and the real precedents they follow
Every fact below is fictional. The pattern behind it is documented in a registered passage of this skill (passage ids below, or of the skill named); the real names behind the passages are kept outside the plugin by the publisher.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| the five-year new-chemical-entity period ended before the as-of date | FDA exclusivity periods | VP-C-001 |
| patent term extension: testing phase halved, approval phase in full, caps checked, one patent | 35 U.S.C. 156(c), (g) | VP-C-010 to VP-C-017 |
| the EU SPC is capped at the five-year maximum | Regulation 469/2009 Art 13(2) | VP-C-061, VP-C-062 |
| EU reform not yet law, current rules used | the Commission SPC page: the reform proposal is not law (no year is given in the passage) | VP-C-091 |
| written description support for the composition claims (IP-01) | written description requirement separate from enablement | VP-C-110, VP-C-111, VP-C-112 |
| the change-of-control clause in the university license needs licensor consent; the chain from inventor to owner is mapped | chain of title: an IP map from inventor to owner; a present assignment beats a promise to assign | VP-C-130, VP-C-120 to VP-C-122 |
| counsel, not the agent, gives the opinion; a landscape is not an FTO opinion | WIPO guidelines on landscape and FTO reports | VP-C-100, VP-C-101 |
| the extension needs the 156(a) conditions, including first permitted marketing | 35 U.S.C. 156(a) | VP-C-200 to VP-C-202 |
| patent term adjustment is part of the base expiry | 35 U.S.C. 156(a), 154(b)(2)(B) | VP-C-200, VP-C-203 |
| the paragraph IV suit window, the thirty-month period and the consequence of no timely action | 21 U.S.C. 355(j)(5)(B)(iii) | VP-C-205, VP-C-206 |
| one patent extended per review period; the 60-day window | 35 U.S.C. 156(c)(4), 156(d)(1) | VP-C-014, VP-C-015 |
| statutory term from the filing date when no expiry is supplied | 35 U.S.C. 154(a)(2), (a)(3), (c)(1); EPC Art 63(1) | VP-C-213 to VP-C-217 |
