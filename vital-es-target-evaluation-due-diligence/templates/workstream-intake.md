# Diligence workstream intake (buyer-side)

House template (ENGINEERING RULE) · CF-01.02.06.  
The five questions follow practitioner buyer-diligence articles (a five-question frame from a consultancy blog; law-firm and accounting-firm checklist domains). They are practitioner sources, not standards. A claim stays `[CHECK]` until it is read in the primary text.

**Asset / company:** {name}  
**Mode:** asset | company  
**As of:** {date}  
**Deal lead (HUMAN):** {name}  
**Prepared by:** {agent or person} · Status: UNSIGNED

## Five questions (must answer with evidence pointers)

| # | Question | What settles it (evidence) | Register / skill | Status |
|---|---|---|---|---|
| 1 | What is the opportunity, and what evidence supports it vs SoC (not vs untreated)? | Preclinical reproducibility; TPP vs SoC; competitors in development | F, G | |
| 2 | Is the program in the condition presented? Gaps / corners cut? | CSRs vs deck; full agency correspondence; batch/deviation logs | A, D, CMC | |
| 3 | Pathway to market **and** pathway to value (distinct)? | Agency minutes; supply plan; reimbursement precedent; stage-matched comps | D, B, H, R | |
| 4 | Uncertainties: cost/time to resolve; killer experiment? | Written unknown list; quantifiable risk vs genuine uncertainty | B, A | |
| 5 | Is the organization/team up to the job? | Named track records; key-person deps; how hard questions are handled | H / ops | |

## Workstream registry (run in this order unless deal lead overrides)

| Order | Code | Skill | Owner | Due | Sign-off |
|---|---|---|---|---|---|
| 1 | F | assess-scientific-validity-and-moa | | | UNSIGNED |
| 2 | A | review-clinical-data-quality | | | UNSIGNED |
| 3 | B | estimate-development-risk-and-timeline | | | UNSIGNED |
| 4 | C | assess-ip-portfolio-and-freedom-to-operate | | | UNSIGNED |
| 5 | D | evaluate-regulatory-pathway-and-legal-risk | | | UNSIGNED |
| 6 | E | analyze-financial-statements-and-tax | | | UNSIGNED |
| 7 | G | evaluate-market-opportunity-and-competitive-position | | | UNSIGNED |
| 8 | R | forecast-revenue-and-price-ranges | | | UNSIGNED |
| 9 | H | determine-commercial-viability | | | UNSIGNED |
| 10 | IR | assemble integrated report (no recommendation) | | | UNSIGNED |

## Standing refusals (routing hooks and `scripts/preflight_refuse_scan.py`)

- The agent never chooses GO, CONDITIONAL GO or NO-GO and never advises signing.
- The plugin gives no freedom-to-operate, legal, tax or quality-of-earnings opinion.
- ASC 205-40 going-concern rules and FC-* forecast defaults stay disabled unless the plugin owner enables them from a primary source.
- Conflicts of interest: disclosure only; the plugin never states a clearance.

## Next

1. Fill red-flag register (`templates/red-flag-register.md`)
2. Assign roles (`templates/hitl-raci.md`)
3. Run the skills, then `/dd-integrated-report`; the deal lead confirms each proposed status
