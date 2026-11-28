# Quality check before handing to the next skill or the deal lead

Shared checks for every register. A skill may add its own rows below the shared block.

| # | Check | Pass? (Y/N) | Notes / [GAP] |
|---|---|---|---|
| 1 | Every claim-bearing row has a source, rule id, or `[CHECK]`/`[GAP]` | | |
| 2 | Offline scripts ran (or are marked not run) | | |
| 3 | No human-only opinion or decision issued (freedom-to-operate, validity, tax, quality of earnings, GO, CONDITIONAL GO, NO-GO) | | |
| 4 | Disabled rules stay disabled (ASC 205-40, FC-*, the US new chemical entity date arithmetic) | | |
| 5 | No readiness, pass or conflict-of-interest clearance stated | | |
| 6 | Outputs of other plugins (Ontology Navigator, Market Access, review or launch tools) used only as cited inputs, never as findings of this register | | |
| 7 | `scripts/preflight_refuse_scan.py` clean on the draft (or each hit explained) | | |
| 8 | Next skill or report assembly named; register UNSIGNED until a reviewer name and date are present | | |

### Domain rows (skill appends)

| # | Check | Pass? (Y/N) | Notes / [GAP] |
|---|---|---|---|
| D1 | | | |

Prepared by:  
Reviewed by:  
Date:  
Release state: Draft  
Status: UNSIGNED  
