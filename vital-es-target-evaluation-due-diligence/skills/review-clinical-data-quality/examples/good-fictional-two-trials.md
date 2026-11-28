# Clinical evidence register: FICTIONAL FX-101 (bd, asset, markets US and EU [A-R6])

Prepared by: agent    Reviewed by: UNSIGNED    Version: 1    Release state: Draft
Clinical go/no-go: HUMAN ONLY (clinical development reviewer: to be named)    Documents reviewed: a regulatory-style review summary, a registry entry, a press release, a journal paper (all FICTIONAL)
(Not a real product. Machine-readable version: evals/fixtures/good-register.v2.json; validate_register.py exit 0, status UNSIGNED.)

## Answer first (three lines)
1. The only controlled evidence is one 180-patient phase 2 trial (R1) with 22% missing week-12 data and no sensitivity analysis; it is the only row that can support the efficacy case, and the missing sensitivity analysis blocks a judgement on the missing-outcome-data domain [A-R5, A-R17].
2. Two patients on FX-101 in R1 had ALT above 3x the upper limit; bilirubin, alkaline phosphatase and the work-up for other causes are not supplied, so the second and third Hy's Law questions are GAP and the screen is blocked [A-R9, A-R14]; causality is the reviewer's call [A-GOV3].
3. The open-label extension (R2) is known only from a press release, with a subgroup claim (patients under 50) and no analysis plan; the cohort comparison (R3) is at serious risk of bias (ROBINS-I) [A-R5]. Neither row can be used as the regulatory record or as a replication of R1 [A-R3, A-R11].

## Register
| Row | Trial / analysis | Design, phase, n, control | Primary endpoint | Estimand | Risk of bias | Multiplicity; stopped early | Replication | Safety signals (Hy's Law) | Precedent US / EU | Flags | Gaps (missing; why it matters) | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | randomized phase 2 | double-blind, phase 2, n=180, placebo | change in symptom score at week 12 | adults with condition Z, as randomized; FX-101 vs placebo as assigned; change in score at week 12; difference in means; rescue and discontinuation: treatment policy | RoB 2 for the primary result, effect of assignment: missing outcome data "some concerns" (22% missing, FICTIONAL p. 14); other domains low; overall some concerns (Table 3, VP-A-009); agent draft, reviewer to confirm [A-R17] | controlled: single primary endpoint, secondaries in a prespecified fixed sequence (FICTIONAL plan p. 9); not stopped early | single study | two ALT elevations above 3x upper limit, treated arm only (FICTIONAL p. 31). Hy's Law: aminotransferase imbalance yes; bilirubin above 2xULN without raised ALP GAP; other cause excluded GAP | US: clinical endpoint, not on the surrogate table; EU: [CHECK] no EU surrogate endpoint table located (M12) | HYS_LAW_NOT_ASSESSABLE [A-R9] | bilirubin, ALP and work-up for the two patients; a Hy's Law case cannot be ruled out | FICTIONAL review document p. 12; registry entry |
| R2 | open-label extension | open-label, phase 2, n GAP, no control | GAP | GAP (missing: analysis plan; cannot tell what was measured after discontinuation) | GAP (missing: study report); single-arm questions: prespecified GAP, effect isolation GAP | multiplicity GAP; not applicable (not randomized) | GAP | GAP (missing: safety tables) | US: GAP; EU: [CHECK] no EU surrogate endpoint table located (M12) | NOT_REGULATORY_RECORD [A-R3]; SINGLE_ARM, EXTERNAL_CONTROL_CAUTION, SUBGROUP_CLAIM, SUBGROUP_UNREPLICATED [A-R4] (text under Flag basis) | size, endpoint, estimand, safety, analysis plan; the subgroup claim ("largest benefit in patients under 50") has no prespecification or interaction test | FICTIONAL press release 1 Mar 2026 |
| R3 | retrospective cohort comparison | FX-101 compassionate use vs concurrent standard care, same centers, n=64, non-randomized | change in symptom score at week 12 | GAP (missing: analysis population and handling of treatment switches) | ROBINS-I: confounding serious; selection moderate; classification low; deviations moderate; missing data no information; measurement serious (unblinded); reported result moderate; overall serious (Table 2, VP-A-235; FICTIONAL p. 4); agent draft, reviewer to confirm [A-R17] | not a trial | single study | none reported (FICTIONAL p. 6) | US: clinical endpoint, not on the surrogate table; EU: [CHECK] no EU surrogate endpoint table located (M12) | none | estimand | FICTIONAL journal paper 2026 |

## Flag basis (script flag_basis, quoted in full) [A-R18]
| Flag | Rows | Rule | Passage text |
|---|---|---|---|
| EXTERNAL_CONTROL_CAUTION | R2 | A-R4 | "Inability to control bias is the major and well-recognized limitation of externally controlled trials and is sufficient in many cases to make the design unsuitable." (VP-A-120) "A consequence of the recognized inability to control bias is that the potential persuasiveness of findings from externally controlled trials depends on obtaining much more extreme levels of statistical significance and much larger estimated differences between treatments than would be considered necessary in concurrently controlled trials." (VP-A-121) "The inability to control bias restricts use of the external control design to situations in which the effect of treatment is dramatic and the usual course of the disease highly predictable." (VP-A-122) No number is applied [A-R15] |
| NOT_REGULATORY_RECORD | R2 | A-R3 | "Press releases are incomplete substitutes for the detailed information contained in complete response letters." (VP-A-085) |
| SUBGROUP_UNREPLICATED | R2 | A-R4 | (VP-A-088, VP-A-089 printed in full by the script) |

R2 replication: GAP; whether another study of the extension cohort exists is not shown, so no label can be set [A-R11].

## Failure-mode screen (FM-01 to FM-09)
| Mode | State | Register row or written dismissal / what is missing |
|---|---|---|
| FM-01 | not triggered | no probability of success is supplied in the documents |
| FM-02 | triggered | CF-01.02.06.1.2:R1 (single phase 2 trial carries the case) |
| FM-03 | triggered | CF-01.02.06.1.2:R2 (subgroup claim in the press release) |
| FM-04 | not triggered | the endpoint is clinical, not a surrogate; no accelerated route is claimed |
| FM-05 | cannot tell | no preclinical package supplied |
| FM-06 | triggered | CF-01.02.06.1.2:R1 (liver signal absent from the seller deck) |
| FM-07 | triggered | CF-01.02.06.1.2:R2 (press release only) |
| FM-08 | cannot tell | no manufacturing section supplied |
| FM-09 | cannot tell | no monitoring, audit or inspection record supplied for R1 (conduct worksheet [A-ENG14]) |

## Options to close each gap (effort, risk; options only, none recommended)
| Gap | Option | Effort | Risk |
|---|---|---|---|
| R1 Hy's Law questions | request the liver laboratory listings and narratives for the two patients | low | listings may be incomplete |
| R2 regulatory record | request the open-label extension study report | low | seller may hold only an interim report |
| R2 regulatory record | seller call with the study statistician | medium | oral answers are claims to check |
| FM-09 conduct records | request monitoring reports, audit certificates and inspection findings for R1 | medium | seller may decline before exclusivity |

## Decisions needed (owner)
| Decision | Deciding role |
|---|---|
| Whether the clinical evidence supports going ahead (clinical go/no-go) | named clinical development reviewer |
| Whether the liver findings change a deal term | clinical development reviewer with the BD lead |

## Open items
[CHECK]: EU surrogate table statement (M12).  [GAP]: R1 bilirubin, ALP and work-up; R2 study report; R3 estimand; conduct records.  Next skill: estimate-development-risk-and-timeline once signed.

Why it is good: absent evidence is a GAP with the consequence, not "unknown"; the press-release row is not treated as the record; the EU statement keeps its [CHECK]; the liver signal is put to the Hy's Law questions, not judged; the non-randomized comparison is judged with ROBINS-I; nothing says the data are robust or the effect clinically meaningful (the seller's words "clinically meaningful improvement" are kept in claim_quote).

## Fact patterns and the real precedents they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage of this skill's `references/verbatim-passages.json`; the real names behind the passages are kept outside the plugin by the publisher.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| a single phase 2 trial carries the efficacy case | phase 2 results not confirmed in phase 3 (FM-02) | VP-A-080, VP-A-081 |
| 22% of week-12 data missing: "some concerns" in the missing-outcome-data domain | RoB 2 domain 3 and the overall rule | VP-A-005, VP-A-009, VP-A-010 |
| rescue and discontinuation handled with the treatment policy strategy; four estimand attributes | ICH E9(R1) attributes and strategies | VP-A-020 to VP-A-025 |
| secondaries tested in a fixed sequence after the primary | FDA Multiple Endpoints guidance | VP-A-200, VP-A-202, VP-A-203 |
| ALT above 3x upper limit with bilirubin not supplied | Hy's Law components | VP-A-210 to VP-A-213 |
| the open-label follow-up is known only from a press release | press release versus the regulatory record (FM-07) | VP-A-083 to VP-A-085 |
| a subgroup finding with no interaction test or replication | subgroup claims in randomized trial abstracts (FM-03) | VP-A-088, VP-A-089 |
| a non-randomized cohort comparison at serious risk of bias | ROBINS-I domains, levels, overall rule | VP-A-230 to VP-A-235 |
| liver enzyme elevations not discussed in the seller deck | safety evidence that is anecdotal or reaches the record late (FM-06) | VP-A-086, VP-A-087 |
| no monitoring or inspection record supplied | ICH E6(R3) data integrity and essential records (FM-09) | VP-A-190, VP-A-192 |
| US precedent: clinical endpoint, not on the surrogate table; EU statement kept as [CHECK] | FDA table of surrogate endpoints; EMA qualification opinions are for a specific context of use | VP-A-050, VP-A-053, VP-A-240, VP-A-241 |
