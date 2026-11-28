# US route table (reference)

Routes, criteria and clocks are held in rules/pathway-rules.json (the script reads that file; this note explains it). Status per row in method-standards.md.

| Route key | Source | Note |
|---|---|---|
| us_standard | R22, R1 | PDUFA VII goal (applications received 1 October 2022 through 30 September 2027, VP-D-105, VP-D-107, VP-D-108): 10 months of the 60-day filing date for an NME NDA or an original BLA (VP-D-100); 10 months of receipt for a non-NME original NDA (VP-D-102). The map states `application_type` and `from` on every US clock |
| us_priority_review | R22, R1, R5 | serious condition and, if approved, a significant improvement in safety or effectiveness (VP-D-004); 6 months of the 60-day filing date for an NME NDA or original BLA (VP-D-101); 6 months of receipt for a non-NME original NDA (VP-D-103, VP-D-005) |
| us_fast_track | R1 | serious or life-threatening condition and potential to address an unmet medical need |
| us_breakthrough | R1 | serious or life-threatening condition and preliminary clinical evidence of substantial improvement on a clinically significant endpoint |
| us_accelerated_approval | R23, R1, R3 (DRAFT), R2 (DRAFT) | surrogate or earlier clinical endpoint reasonably likely to predict benefit (VP-D-003); FDA may require the confirmatory study to be underway before approval or within a set time after it (21 U.S.C. 356(c)(2)(D), VP-D-112), with conditions set by the approval date (VP-D-111); the January 2025 draft says FDA generally intends to require it underway (DRAFT, VP-D-012); expedited withdrawal if the study is not conducted with due diligence or fails to verify benefit (VP-D-113); check the FDA surrogate table (R4) for precedent, case by case |

All US clocks: performance goals FDA aims to meet for 90 percent of applications (VP-D-100 to VP-D-103), not guarantees [D-R30]; a major amendment may extend the goal date by three months (VP-D-104). The 60-day filing date is the date 60 days after receipt (VP-D-140 for NDAs; VP-D-109; original BLAs [D-ENG2]); the goal date adds the goal months to it, or to receipt for a non-NME original NDA [D-ENG3, D-R24]. Fast track and breakthrough designations are requested by the sponsor, and FDA determines within 60 calendar days of the request whether the criteria are met (VP-D-114, VP-D-115). FT2 reads the unmet need (VP-D-007) with the drug's activity data (VP-D-008) [D-R16]. "Review and act on" means a complete action letter, which, if it is not an approval, sets out the deficiencies (VP-D-106).

Agreement period [D-R14]: keyed to the date the application is received, never to the goal date. Received on or before 30 September 2027: the PDUFA VII goal applies even if the goal date falls later (VP-D-105 for NME NDAs and original BLAs; VP-D-107, VP-D-108 submission cohorts for non-NME NDAs, read as the fiscal year of receipt [D-ENG1]). Received after 30 September 2027: agreement [CHECK] and no goal date is computed [D-R11]. No receipt date: [GAP].

Routes without a verified clock (fast track, breakthrough, accelerated approval): the clock cell is "[CHECK] (no verified clock in the references)" [D-R17]. How these routes relate to the standard or priority clock is not registered; do not describe it [D-R13].

Obligations screened on every US map (rules file `obligations_screen`): manufacturing readiness (R24, R25, R26, R14), REMS (R27), pediatric assessments or the orphan exemption (R28).

Not covered: RMAT and other designations, priority review vouchers, the pre-approval inspection compliance program, BIMO clinical-site inspections and the debarment list. Mark any such need [CHECK].
