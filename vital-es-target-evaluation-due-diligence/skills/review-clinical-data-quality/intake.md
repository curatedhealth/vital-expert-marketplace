# Intake

Ask for all missing items in one message [A-ENG1]. For each item, what happens if it is missing is stated. An output cites the rule id in brackets (for example [A-ENG1 item 8] or [A-ENG3]), never this file's name [A-R13].

| # | Input | If missing |
|---|---|---|
| 1 | Buyer mode: business development (fit and deal terms) or investor (value inflection and capital) | ask; do not start |
| 2 | Unit: single asset, or company (list the pipeline assets to run; each gets its own register, then a roll-up [A-ENG2]) | ask; do not start |
| 3 | Markets in scope: US, EU, or both | ask; another market is a [GAP], never a guess [A-R6] |
| 4 | Asset: INN or code, indication as worded in the (expected) label, modality, mechanism class, development phase, whether patients are selected by a biomarker | ask; do not assume a product, indication or phase |
| 5 | Documents provided, each with its type (regulatory review document, journal paper, registry entry, clinical study report, protocol and analysis plan, investor deck, press release, conference abstract) and date | ask; with no documents the register has no rows |
| 6 | Whether a data room index exists and which listed items are not yet provided | record "not yet set"; listed-but-missing items become gaps [A-ENG4] |
| 7 | The mechanism register from assess-scientific-validity-and-moa, if it exists | record "not yet set"; any row whose mechanism rationale is a GAP stays a GAP and the register says so |
| 8 | Name and role of the clinical development reviewer who signs the register | record "not yet set"; the register stays UNSIGNED [A-GOV1] |
| 9 | Per trial: the statistical analysis plan (endpoint hierarchy and multiplicity method), whether the trial stopped early and why, the data monitoring committee charter if any | record "not yet set"; multiplicity_controlled and stopped_early_for_benefit are GAP with the consequence stated |
| 10 | Safety listings: liver laboratory values (ALT, AST, bilirubin, alkaline phosphatase) by arm and the narratives of any patient above 3xULN | record "not yet set"; the Hy's Law questions are GAP for any liver signal |
| 11 | Conduct records: monitoring reports, audit certificates, inspection findings, serious noncompliance reports and their corrective actions | record "not yet set"; failure mode FM-09 is "cannot tell" with the missing records named |

Explicit don'ts: never assume the product, indication, phase or market; never choose an estimand strategy the documents do not state (record it as GAP) [A-ENG5]; never treat a press release or conference abstract as the regulatory record [A-R3, A-ENG7]; never invent a date or take one from the run date (a reference or as-of date the inputs do not give is GAP) [A-ENG8].
If the only documents are press releases or abstracts, say so at the top of the register and carry the regulatory-record gap. If no clinical data exist (preclinical asset), write one gap row and stop [A-ENG3]; the gap row names estimate-development-risk-and-timeline as the next skill.

## Engine field names (hard stops)

These names are what the scripts read. Ask for each missing item with its allowed values. A missing or invalid value stops the script with the listed code.

| Field | Code | Allowed values | Example |
|---|---|---|---|
| `markets` | E_MARKET | list containing US and/or EU only | ["US","EU"] |
| `buyer_mode` | E_INTAKE | bd | investor | bd |
| `unit` | E_INTAKE | asset | company | asset |
| `as_of` | E_DATE_SOURCE | YYYY-MM-DD with as_of_source naming the input | 2026-11-01 from intake item 1 |
| 12 | Engine keys for items 1 to 4, spelled as the register spells them: `buyer_mode` (`bd` or `investor`), `unit` (`asset` or `company`), `markets` (a non-empty list drawn from `US` and `EU`; any other market is refused), and `asset` (text: INN or code). Example: `buyer_mode` `bd`, `unit` `asset`, `markets` `["US", "EU"]`, `asset` `drug-x`. | validate_register.py stops with E_INTAKE (`buyer_mode` or `unit` absent or outside its two values), E_MARKET (`markets` empty or absent), E_MARKET_GAP (a market outside US and EU) or E_SCHEMA (`asset` absent); ask, do not start |
| 13 | Reference-date keys: `as_of` (YYYY-MM-DD the inputs give, or `GAP`; never the run date) with `as_of_source` (the input that gives it; required whenever `as_of` is a date). Per row, `date_facts` is an object of name to date (YYYY-MM-DD or `GAP`) with a locator in the inputs. Example: `as_of` `2026-06-30`, `as_of_source` `data room index of 30 June 2026`. | validate_register.py stops with E_DATE_SOURCE (a date without `as_of_source` or locator, or not YYYY-MM-DD); a date the inputs do not give is `GAP`, never the run date [A-ENG8] |

