# Quality check — IP / exclusivity (before human sign)

Shared gated block + domain rows (ON twin shape).

| # | Check | Pass? (Y/N) | Notes / [GAP] |
|---|---|---|---|
| 1 | Every claim-bearing row has a source, rule id, or `[CHECK]`/`[GAP]` | | |
| 2 | Offline scripts in `references/tools.md` run (or marked not run) | | |
| 3 | No human-only opinion issued (no FTO / validity / infringement conclusion) | | |
| 4 | Deferred rules stay disabled where required; 156(a) conditions shown met, not met or [GAP] | | |
| 4b | Indication-limited periods shown apart from asset-level dates | | |
| 5 | No self-declared pass, readiness or independence claim | | |
| 6 | Sibling products not taken over as diligence verdicts | | |
| 7 | `scripts/validate_register.py` exit 0 on register.json (or each error explained) | | |
| 8 | Register UNSIGNED until reviewer.name + reviewer.date | | |

### Domain rows

| # | Check | Pass? (Y/N) | Notes / [GAP] |
|---|---|---|---|
| D1 | Orange Book / Purple Book = listings / exclusivity postings only — not validity or FTO (S22, IP-05) | | |
| D2 | EU SPC Art 13 duration not shortened by Reg 2019/933 manufacturing waiver; counsel flag only (S7c, IP-07) | | |
| D3 | Dir 2001/83 Art 10(6) Bolar = counsel flag only — not FTO (S10b, IP-08) | | |
| D4 | SPC Art 3(a) / Medeva = counsel eligibility — not FTO or AI SPC-grant (S30, IP-09) | | |
| D5 | US-NCE1-4Y: fragment registered (S19 / VP-C-189) but no invented NCE-1 end date while rule stays `[CHECK]` / empty `passage_ids` | | |
| D6 | Exclusivity end dates from Orange Book posting or statute+script — not invented award letter | | |
| D7 | Draft guidance labeled draft | | |
| D8 | Register called a patent and exclusivity landscape, not a freedom-to-operate report (C-R7) | | |
| D9 | Every date carries its rule id, including roll-ups and answer-first lines (C-R10) | | |
| D10 | No [CHECK] or [GAP] value or disabled rule used to compute, bound or describe a date, even as context (C-R11) | | |
| D11 | Each expiry labeled supplied or computed; computed only when none supplied (C-R9) | | |
| D12 | Every US patent's 60-day PTE window shown, alternatives for patents not named, and the choice of patent listed as a decision for counsel with the owner (C-R4) | | |
| D13 | Base end and end after each addition shown; additions only to the periods their passage names (C-R15, C-R16) | | |
| D14 | Statutory consequences stated only from a registered passage; other legal consequences asked as questions; each passage cited only for its own source (C-R13, C-R16) | | |
| D15 | Events (requests, filings, payments) stated only from inputs (C-R14); next skills named with what they need from this register (C-R17) | | |
| D16 | Markdown check exit 0: every date with its own rule, passage or input id; every clock, day count and statute section with an id; no file name cited; no status word without as_of_date; no arithmetic on a [GAP] (C-R10, C-R19, C-ENG6) | | |
| D17 | Deciders named only as the C-GOV gates state, with the gate id; engineering rules cited by C-ENG id (C-GOV1 to C-GOV9, C-ENG1 to C-ENG8) | | |
| D18 | Every phase and window shown with its consequence; [GAP] patents mark the view INCOMPLETE; passages quoted no further than registered, no year or number added (C-R13, C-R20, C-R21) | | |
| D19 | A counting convention or decider owned by another skill, a shared atom or a script carries its owner's id in the same sentence (C-ENG1, G-ENG4, C-GOVn), or is left out; markdown check M_BORROWED_ID clean (C-ENG8) | | |

Prepared by:  
Reviewed by:  
Date:  
Release state: Draft  
Status: UNSIGNED  
