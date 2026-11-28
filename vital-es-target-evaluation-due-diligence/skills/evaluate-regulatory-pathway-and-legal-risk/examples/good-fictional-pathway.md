# Good example (fictional asset FX-401; not a real product, company or filing)

Inputs: the v4 good fixture of this skill's functional evals; investor buyer; asset unit; US and EU [D-R7]; US application type: original BLA, received 2027-02-01 (intake item 3). Upstream outputs: signed clinical register (reviewer and date recorded), ranges (final number UNSIGNED), exclusivity register (UNSIGNED) [D-R1].

Reviewer: UNSIGNED [D-GOV6]    Route choice: HUMAN ONLY [D-GOV1]    Legal opinion: HUMAN ONLY [D-GOV2]    Status: Draft

## Answer first (three lines)
1. Routes worth keeping open: US standard review (10 months of the 60-day filing date, original BLA [VP-D-100]; received 2027-02-01, inside the PDUFA VII receipt window [VP-D-105, D-R14]; filing date 2027-04-02 and goal date 2028-02-02 [D-R24, D-ENG2, D-ENG3]) and priority review (6 months of the 60-day filing date [VP-D-101]; goal date 2027-10-02 [D-R24]; PR2 a gap); each is a performance goal FDA aims to meet for 90 percent of applications, not a guarantee [D-R30]. Accelerated approval stays open only as a gap on AA3: FDA may require the confirmatory study underway before approval or within a specified time after (VP-D-112). Every open route carries the complete response letter's request for a new trial (K5) [D-R15]. EU: conditional authorisation is a candidate with gaps (CM2, CM4, CM5); accelerated assessment cannot be judged. EU pharma reform is not yet law: current rules used [D-R6]. The team chooses [D-GOV1].
2. Three risks that matter most: (K5) the complete response letter asks for an additional trial while the press release mentions only clarifications (RL-01, quoted below); (K2) drug substance comes from a contract site with no inspection history (RL-02); (K3) a paragraph IV notice letter carried from the exclusivity register. Counsel decides what each means legally [D-GOV2].
3. Open items that change a route or a risk: the trial design behind K5 (its effect on timing is for skill B [D-R12]); regulator minutes for the earlier "on track" statement (K1); the CDMO inspection report and comparability data; REMS correspondence; the EU paediatric investigation plan decision ([CHECK]).

## Pathway map
| Market | Route | Disposition [D-R22] | Criteria [D-R16, D-R28] | Precedent | Confirmatory / obligations [D-R29] | Open record deficiencies [D-R15] | Clock [D-R30] | Draft? |
|---|---|---|---|---|---|---|---|---|
| US | us_standard | candidate | none | gap: no sponsor-independent precedent supplied | none | K5 | 10 months of the 60-day filing date, original BLA [VP-D-100]; a performance goal, not a guarantee; received 2027-02-01, PDUFA VII [VP-D-105]; filing date 2027-04-02 (the date 60 days after receipt, VP-D-109, VP-D-140, D-ENG2); goal date 2028-02-02 [D-ENG3]: arithmetic on a performance goal, not a guarantee, an action date or a forecast [D-R24]; a major amendment may extend it by three months (VP-D-104) | no |
| US | us_priority_review | candidate | PR1 met on R1: "serious condition"; PR2 gap: no head-to-head data; consequence: until comparative data are supplied PR2 cannot be read as met, so the 6-month goal cannot be planned on [D-GOV1] | FICTIONAL priority review 2022 | none | K5 | 6 months of the 60-day filing date, original BLA [VP-D-101]; goal date 2027-10-02 [D-R24, D-ENG3]; a goal, not a guarantee | no |
| US | us_accelerated_approval | candidate | AA1 met on R1; AA2 met on R2, register-based reading; the regulatory reviewer confirms [D-GOV7]; AA3 gap: design not supplied; consequence: the route cannot be planned on until the design and start are supplied | FICTIONAL accelerated approval 2021 | underway: gap. FDA may require the study underway before approval or within a specified time after (VP-D-112); conditions set not later than approval (VP-D-111); approval can be withdrawn by expedited procedures if a required study is not conducted with due diligence or fails to verify benefit (VP-D-113); whether the study facts meet that condition is for the reviewer and counsel [D-GOV1, D-GOV2] | K5 | [CHECK] (no verified clock in the references) [D-R17] | yes (draft_basis_acknowledged) |
| EU | eu_accelerated_assessment | cannot_tell | AS1 gap: the CHMP decides major interest (VP-D-033); AS2 gap: no justification yet (VP-D-021); consequence: the 150-day timeframe cannot be planned on | n/a | n/a | K5 | 150 days if the CHMP agrees to a justified request (VP-D-021), against up to 210 days not counting clock stops (VP-D-022) | no |
| EU | eu_conditional_ma | candidate | CM1 met (R1); CM2 gap; CM3 met (R3), register-based reading [D-ENG7, D-GOV7]; CM4 gap; CM5 gap: no input says which part of the dossier is incomplete; consequence: if it is a non-clinical part the route is not a candidate (VP-D-029) [D-R22] | gap: no EPAR precedent supplied | specific obligations not yet proposed; of 30 conditional authorisations granted to 30 June 2016, 11 were converted, 2 withdrawn for commercial reasons and 17 still conditional, a historical count, not a forecast (VP-D-028) | K5 | [CHECK] (no verified clock in the references) [D-R17] | no |

Fast track and breakthrough designations are requested by the sponsor; FDA determines within 60 calendar days of the request whether the criteria are met (VP-D-114, VP-D-115). None is held (intake item 3).

## Legal-and-regulatory risk register
| Id | Category | Finding | Comparison [D-R26] | Public statement (quoted) | Record (quoted) / facility / inspection source | Source | Consequence |
|---|---|---|---|---|---|---|---|
| K1 | statement_vs_record | press release: filing "on track" | record_not_supplied | "on track" (FICTIONAL press release 2026-03-04) | [GAP]: no FDA minutes or letter supplied | press release | the statement cannot be compared with the record [D-R3]; RL-01 cannot rest on it |
| K2 | manufacturing | drug substance at a contract site with no inspection history | n/a | n/a | FICTIONAL CDMO site A; inspection source [GAP] | [CHECK] | for an OAI-classified CGMP inspection FDA may withhold approval of pending applications that list the facility (VP-D-064); the database leaves out pre-approval inspections and inspections waiting for final enforcement action (VP-D-061) and cannot count all inspections (VP-D-062) |
| K3 | litigation | paragraph IV notice letter | n/a | n/a | n/a | exclusivity register D1 | counsel's question [D-GOV2] |
| K4 | cmc_readiness | drug product process moved to the CDMO after the pivotal batches; no comparability data | n/a | n/a | FICTIONAL CDMO site A; [GAP] | [CHECK] | a BLA is approved on a demonstration that the product is safe, pure and potent and that the facility meets standards designed to assure it continues to be (VP-D-121); comparability means highly similar with no adverse impact on safety or efficacy, not identical (VP-D-123); both stay open [D-R23] |
| K5 | statement_vs_record (evidence deficiency) | the letter asks for an additional trial; the press release mentions only clarifications | contradicts | "FICTIONAL: the FDA asked only for clarifications" (press release 2026-05-02, paragraph 2) | "FICTIONAL: an additional adequate and well-controlled trial is needed" (complete response letter 2026-04-28, item 1; redacted text not compared, VP-D-053) | regulator letter | carried to every open route [D-R15]; no delay estimated [D-R12]. Published counts of such gaps (VP-D-050, VP-D-081) are context only and show nothing about this seller's intent [D-R20] |

## Obligations screen
| Item | Market | State | Source, or gap and consequence [D-R28] |
|---|---|---|---|
| Manufacturing readiness | US, EU | gap | no comparability report or inspection readiness plan; FDA can refuse an application whose manufacturing methods, facilities or controls are inadequate (VP-D-120) |
| REMS | US | gap | no FDA correspondence on whether a REMS is necessary; if FDA determines one is necessary and informs the applicant, a proposed REMS is submitted with the application (VP-D-130); what it would require is [CHECK], a question for the regulatory reviewer |
| Pediatric | US | supplied | FICTIONAL agreed initial pediatric study plan, 2025 |
| Paediatric investigation plan | EU | gap ([CHECK], not enforced) | no PIP decision supplied; an MAA without PIP results, a waiver or a deferral is not valid (VP-D-133, PARTIAL) |
| Risk-minimisation measures | EU | [CHECK] | no source opened |

## Failure-mode screen [D-R27]
| Mode | State | Register ref or reason | Gap |
|---|---|---|---|
| RL-01 | triggered | K5 (supplied letter contradicts the press release) | K1 stays a gap: no record supplied |
| RL-02 | triggered | K2 | |
| RL-03 | triggered | us_accelerated_approval | |
| RL-04 | cannot tell | | G1 |
| RL-05 | not triggered | no conditional or exceptional authorisation is assumed in the timeline; the CMA route is listed only as an option | |

## Options to close each gap
| Gap | Option | Effort | Risk | Who decides | Recommended |
|---|---|---|---|---|---|
| regulator correspondence (K1) | request FDA and EMA minutes for the "on track" statement | low: a data-room request | seller may decline; the gap stays open | BD head or investment lead [D-GOV3] | false |
| CDMO inspection history (RL-02) | request the site's last inspection report and the comparability protocol; ask counsel about a closing condition | medium | an OAI classification may hold approval of pending applications listing the facility (VP-D-064) | regulatory reviewer with the BD head [D-GOV1] | false |
| G1 representations (RL-04) | ask counsel to draft regulatory representations covering compliance and data integrity | medium | no remedy if none is given | counsel with the BD head [D-GOV2, D-GOV3] | false |
| CDMO comparability (K4) | pre-approval inspection readiness review by a CMC specialist | medium to high | the facility standard (VP-D-121) stays open | regulatory reviewer [D-GOV1] | false |
| K5 new trial | ask the seller for the trial design discussed with FDA and the minutes; route the timing question to skill B | low | the routes stay open only as gaps until the design is known | regulatory reviewer with the investment lead [D-GOV1] | false |

**Ranking stability [D-R9].** K5, K2, K3 keep their order if the PIP or REMS gaps resolve either way. An OAI classification for the CDMO site moves K2 above K5.

## Decisions needed and who decides
| Decision | Decides | What the register gives them |
|---|---|---|
| Route choice in each market [D-GOV1] | regulatory reviewer with the investment lead | routes, criteria, precedent, obligations, clocks |
| Legal opinion on K3 and the representations [D-GOV2] | counsel | the documents and the questions |
| Materiality of a gap or risk in a deal term, for example whether the CDMO gap is a closing condition [D-GOV3] | investment lead with counsel | the gap, the risk, the consequence |
| Whether the January 2025 draft is the working expectation [D-GOV4] | regulatory reviewer | the draft status and text |
| Whether AA2 and CM3 register-based readings stand [D-GOV7] | regulatory reviewer | the rows and the facts they state |
| Any probability of approval [D-GOV8] | regulatory reviewer | no registered source supports a probability for this asset; numeric ranges belong to estimate-development-risk-and-timeline [D-R25] |

**Investor view (options only).** The goal date, if the receipt date holds, is arithmetic on a goal [D-R24]; skill B's timeline assumed standard review from receipt and should be re-read against the 60-day filing date for an original BLA (VP-D-100).

**Why this is good:** every criterion of every route is assessed and each state states its row fact; every gap states its consequence; each US clock names its application type, starting point and receipt date and is called a goal, not a guarantee; the filing and goal dates follow from the receipt date by the cited counting rules; routes without a verified clock show [CHECK] and nothing else; the record deficiency is carried to every open route; RL-01 rests on a supplied letter quoted against the press release, and the statement with no record stays a gap; every decider is cited by its D-GOV id; no file name is cited; every option has recommended false; no outcome is stated as certain.

## Fact patterns and the passages they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage of this skill (or of the skill named). The real cases behind the passages are kept outside the plugin by the publisher.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| US clocks by application type; the PDUFA VII receipt window; filing date and goal date | PDUFA VII commitment letter; 21 CFR 314.101(a)(2) | VP-D-100, VP-D-101, VP-D-104, VP-D-105, VP-D-107 to VP-D-109, VP-D-140 |
| an action letter that is not an approval sets out the deficiencies (K5) | PDUFA VII commitment letter, definitions | VP-D-106 |
| designations requested by the sponsor and determined by FDA | 21 U.S.C. 356(a), (b) | VP-D-114, VP-D-115 |
| priority review needs a significant improvement; PR2 is a gap | FDA expedited programs guidance | VP-D-004, VP-D-005 |
| accelerated approval confirmatory study; withdrawal risk | 21 U.S.C. 356(c)(2), (3); the January 2025 draft marked DRAFT | VP-D-110 to VP-D-113, VP-D-011, VP-D-012 |
| conditional authorisation criteria and scope; conversion counts | EMA conditional marketing authorisation; Regulation 507/2006 recital 4; EMA ten-year report | VP-D-023, VP-D-028, VP-D-029 |
| accelerated assessment cannot be judged | EMA accelerated assessment | VP-D-021, VP-D-022, VP-D-033 |
| letter contradicts the press release (RL-01); statement with no record | press release statements versus complete response letters | VP-D-050 to VP-D-053, VP-D-080 to VP-D-082 |
| drug substance from a site without inspection history (RL-02); comparability (K4) | inspection classifications and limits; OAI consequence; refusal ground; BLA standard; ICH Q5E | VP-D-060 to VP-D-065, VP-D-120 to VP-D-123 |
| REMS and pediatric screen | 21 U.S.C. 355-1, 355c; Regulation 1901/2006 (PARTIAL) | VP-D-130 to VP-D-134 |
| route choice and legal opinion are human only | a seller's regulatory representations can be breached | VP-D-090 |
