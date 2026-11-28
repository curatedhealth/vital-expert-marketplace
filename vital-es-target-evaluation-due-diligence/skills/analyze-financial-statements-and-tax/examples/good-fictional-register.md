# Financial register: FICTIONAL Aurelian Bio Inc. (investor, mode investor, markets US, framework US)

Reviewers: accountant FICTIONAL CPA A. Example, UNSIGNED; tax FICTIONAL CPA A. Example (one specialist named, no split of roles [E-R15]), UNSIGNED; counsel [GAP] (no name supplied), UNSIGNED    Status: Draft
Quality of earnings: HUMAN ONLY    Net debt definition: HUMAN ONLY    Accounting opinion: HUMAN ONLY    Tax opinion: HUMAN ONLY
(Every name, figure and filing here is FICTIONAL. Currency units are illustrative. Machine-readable version: evals/fixtures/good-register-v3.json; runway input: evals/fixtures/good-runway-input-v3.json.)

## Answer first (three lines)
1. Liquid cash 120 at 30 June 2026 (restricted 4 excluded; covenant terms of the term loan not supplied [E-R9]). Base runway 10.0 months to 30 April 2027 on trailing operating cash flow (10 a month, FICTIONAL 10-Q) [E-R3], 8.64 months from the 10 August 2026 filing date [E-ENG2]; that is 2.0 months short of the 12-month horizon [FIN-HORIZON-12M], inside the short-term period of the Item 303(b)(1) short-term versus long-term split [E-R17, VP-E-001]. With the budget downside burn (multiplier 1.25 from the FICTIONAL management budget, data-room item 4.2 [E-R13]) and the licensor milestone paid, 9.08 months; with the planned follow-on (80, expected, not closed), 18.0 months, 6.0 months into the long-term period [E-R17]. A manufacturing commitment of 6 has no date: left out of every scenario, equal to 0.6 months of the stated burn; the cash-out date with it is blocked until its date is supplied [E-R12]. The filed 10-Q carries substantial-doubt language, quoted below.
2. Inherited obligations: the FX-601 license lets the licensor terminate for a lump sum if the licensee is not the surviving entity in a merger (needs consent); a revenue interest on FX-601 net sales whose rate is redacted (GAP); a term loan whose covenants were not supplied. Tax: supplied ownership shifts total 62 points in the 3-year testing period [TAX-382-TESTING-3Y, TAX-382-OWNERSHIP-50PT]; the tax specialist decides [E-GOV1].
3. Open questions that matter most: the licensor's termination option, the financing assumed in the seller's "runway into 2028" claim, and the term-loan covenants. The ASC 205-40 look-ahead is not applied ([CHECK], FIN-ASC205-40-ISSUE disabled [E-R4]).

## Cash, runway and going-concern language
| Item | Figure | Period / date | Rule id | Source (filing, period, note) |
|---|---|---|---|---|
| Cash and equivalents plus marketable securities | 120 | 30 Jun 2026 | n/a | FICTIONAL Form 10-Q, quarter ended 30 Jun 2026, balance sheet |
| Going-concern language (verbatim) | "these conditions raise substantial doubt about our ability to continue as a going concern within one year after the date the financial statements are issued" | 30 Jun 2026 | FIN-AUDITOR-1Y | FICTIONAL Form 10-Q, quarter ended 30 Jun 2026, note 1 |
| Management look-ahead from issuance (ASC 205-40) | not applied | n/a | FIN-ASC205-40-ISSUE disabled: [CHECK] | none |

## Runway scenarios
| Scenario | Burn multiplier (source) [E-R13] | Included items | Runway (months) [E-ENG1] | Cash-out date [E-ENG1] | Months from filing date [E-ENG2] | Against the 12-month horizon [E-R17, FIN-HORIZON-12M] | Flags |
|---|---|---|---|---|---|---|---|
| base | 1.0 | scheduled debt (20, due 31 Mar 2027) | 10.0 | 30 Apr 2027 | 8.64 | -2.0, short-term | FIN-HORIZON-12M, FIN-AUDITOR-1Y |
| budget downside, milestone paid | 1.25 (FICTIONAL management budget downside case, data-room item 4.2) | plus contingent licensor milestone (5, 15 Dec 2026) | 9.08 | 1 Apr 2027 | 7.69 | -2.92, short-term | same |
| planned raise closes | 1.0 | plus expected follow-on (80, 31 Oct 2026) | 18.0 | 30 Dec 2027 | 16.66 | +6.0, long-term | none |

Undated items (left out of every scenario [E-R12]): FICTIONAL manufacturing commitment, 6, equal to 0.6 months of the stated burn (6 / 10, runway.py undated_items); the cash-out date with it is blocked until the date is supplied.
Conventions: calendar months from the period end, events applied at month end, linear inside the cash-out month [E-ENG1]; months from the filing date are days divided by 30.4375, arithmetic only, no flag [E-ENG2]; restricted cash excluded [E-ENG7].

## Financing history and dilution
| Date | Type | Amount | Shares issued | Dilution % | Source |
|---|---|---|---|---|---|
| 15 Jan 2025 | Series B | 60 | 25 | 20.0 | FICTIONAL S-1 |

Overhang [E-R20, FIN-OVERHANG-ITEM201D]: options, warrants and rights 12; convertible shares 8; total 20, which is 16.0% of the 125 outstanding shares; fully diluted shares 145; overhang 13.79% of fully diluted; starting holders keep 68.97% fully diluted (FIN-OVERHANG-ITEM201D; counted as if exercised [E-ENG5]; source FICTIONAL 10-K Item 201(d) table and equity note).

## Debt covenants
| Facility | Covenant type | Threshold (as filed) | Status [E-ENG8] | Question | Source |
|---|---|---|---|---|---|
| FICTIONAL term loan (20, due 31 Mar 2027) | minimum liquidity | GAP | not supplied | does the loan carry a minimum-cash covenant or a change-of-control prepayment, and is the company in compliance? | FICTIONAL loan agreement, Exhibit 10.3 |

## Royalty, revenue-interest and other financing obligations
| Type | Counterparty | Trigger | Rate or cap | Passes to buyer, as the clause reads [E-R26] | Source |
|---|---|---|---|---|---|
| royalty_financing | FICTIONAL Royalty Fund L.P. | net sales of FX-601 | GAP (redacted; unredacted agreement requested) | gap: no transfer clause supplied [E-R26] | FICTIONAL revenue interest agreement, Exhibit 10.4 |

Debt or sale of future revenue [E-R9]: open [CHECK] question for the accountant (question 5); neither presentation is assumed.

Redaction note [E-R19]: a registrant may redact a term that is not material and that it customarily treats as private or confidential [VP-E-012]; the Commission or its staff may require the redacted text [VP-E-013]. Consequence: the royalty exposure cannot be sized from the filing; the unredacted agreement is requested.

## Upstream licensor obligations
| Licensor | Agreement | Type | Trigger | Amount or rate | Passes to buyer, as the clause reads [E-R26] | Source |
|---|---|---|---|---|---|---|
| FICTIONAL University X | 2021 license for FX-601 | milestone | first patient dosed in Phase 3 | 5 | needs consent (section 15.1 requires the licensor's consent to assignment) | FICTIONAL license, section 4.2 |
| FICTIONAL University X | same | change_of_control | merger in which the licensee is not the surviving entity | licensor option to terminate for a lump sum | needs consent (section 11, as the clause reads); whether it applies to this structure: counsel [E-GOV8] | FICTIONAL license, section 11 |

## Contingent and off-balance-sheet commitments
| Description | Amount and timing | Source |
|---|---|---|
| FICTIONAL manufacturing minimum purchase | 8 over 2 years | FICTIONAL 10-K commitments note |

## Tax attributes (flags for the specialist)
| Attribute | Flag (rule id) | Question for the specialist | Source |
|---|---|---|---|
| federal net operating loss carryforwards reported | supplied shifts total 62 points in the 3-year testing period, more than 50 (TAX-382-TESTING-3Y, TAX-382-OWNERSHIP-50PT); post-2017 losses limited to 80 percent of taxable income computed without that deduction; a tax specialist confirms which losses and years (TAX-172-NOL-80PCT) | has an ownership change occurred, and what annual limitation would apply? | FICTIONAL 10-K income tax note |

## Claims cross-checked (seller claims and the company's filed sufficiency statements)
| Claim (who makes it) | Filing reference | Result [E-ENG8] | Comparison [E-R22] | Question | Source |
|---|---|---|---|---|---|
| Company, 10-Q: cash sufficient "into the second quarter of 2027" | FICTIONAL 10-Q liquidity section, page 22 | consistent [E-R27] | base row cash-out 30 Apr 2027 is on or after 1 Apr 2027, the first day of the period the statement names ("into") | none | FICTIONAL 10-Q |
| Seller deck: "runway into 2028"; figure [CHECK] (unsourced) | FICTIONAL 10-Q liquidity section (above) and the base row | inconsistent [E-R18] | base row cash-out 30 Apr 2027 versus 1 Jan 2028: 8 calendar months earlier | what financing is assumed in the 2028 claim, and is any of it closed? | [CHECK] |
| Seller deck: "cash of 140 at year end" | searched: FICTIONAL 10-K balance sheet and liquidity section; 10-Q balance sheet | not found in filings; figure [CHECK] (unsourced) [E-R18] | none | seller to give the filing, the period and the page that state the 140; not used as a cash figure or a basis | [CHECK] |

## Failure-mode screen
| Mode | State | Register ref or reason | Gap |
|---|---|---|---|
| FE-01 | triggered | licensor_obligations[1] | |
| FE-02 | cannot tell | | no valuation basis for the asset was supplied |
| FE-03 | not triggered | the data-room index matches the list of exhibits the 10-K references | |
| FE-04 | triggered | going_concern | |

## Options to close each gap
| Gap | Option | Effort | Risk | Who decides | Recommended |
|---|---|---|---|---|---|
| term-loan covenant terms | request the full credit agreement and the latest compliance certificate | low: a data-room request | a breach found after signing could allow acceleration | investment lead with counsel | false |
| revenue interest rate | request the unredacted agreement under the confidentiality agreement | low to medium | the seller may decline; the obligation stays a GAP | investment lead | false |
| asset valuation basis | the buyer names the valuation specialist and supplies the basis before FE-02 is screened [E-GOV7] | medium | FE-02 stays cannot tell | investment lead [E-GOV6] | false |

**Ranking stability.** The top three questions keep their order if the revenue-interest rate resolves either way. If the term loan turns out to carry a minimum-cash covenant, the covenant question moves to first and every runway row is recomputed on the supplied amount [E-ENG4]; no amount was supplied, so nothing is computed here [E-R24].

## Decisions needed and who decides
Which burn basis counts: FICTIONAL CPA A. Example (accountant) [E-GOV2]. Materiality of the licensor termination option and the revenue interest in a deal term: investment lead with counsel [E-GOV3]; commercial viability is handled by determine-commercial-viability, and price is the investment lead's decision [E-GOV6, E-R16]. Whether the "into 2028" claim is a misstatement or a financing assumption: accountant [E-GOV4].

## Questions
1. Counsel: does the licensor's lump-sum termination option apply to this transaction structure, and can consent be sought before signing?
2. FICTIONAL CPA A. Example (tax): has an ownership change occurred in the 3-year testing period [TAX-382-TESTING-3Y, TAX-382-OWNERSHIP-50PT], and what annual limitation would apply? Which losses and years fall under the 80 percent limit, computed on taxable income without that deduction [TAX-172-NOL-80PCT]?
3. FICTIONAL CPA A. Example (accountant), with the seller: what financing is assumed in the "into 2028" claim, and is any of it closed?
4. FICTIONAL CPA A. Example (accountant) and counsel: does the term loan carry a minimum-cash covenant, and is the company in compliance (Regulation S-X Rule 4-08(c) note, VP-E-100)?
5. FICTIONAL CPA A. Example (accountant): is the revenue interest presented as debt or as a sale of future revenue, and on what basis ([CHECK], ASC 470-10-25 not opened)?

## Open items
[CHECK]: management look-ahead (ASC 205-40) not applied; overhang counted without the treasury stock method (ASC 260 not opened); debt or sale-of-revenue treatment of the revenue interest (ASC 470-10-25 not opened).  [GAP]: asset valuation basis (blocks FE-02); term-loan covenants; revenue-interest rate; date of the manufacturing commitment (blocks the cash-out date with it); counsel's name.  Hand-offs: licensor obligations to cross-check against the ownership and license chain in assess-ip-portfolio-and-freedom-to-operate; the register to determine-commercial-viability [E-R16].

## Fact patterns and the passages they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage of this skill's `references/verbatim-passages.json` (or of the skill named). The real cases behind the passages are kept outside the plugin by the publisher.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| cash is exhausted inside 12 months of the period end; the filing must discuss the course of action | Item 303 liquidity horizon and known trends | VP-E-001, VP-E-003 |
| filed going-concern language quoted verbatim; one year beyond the statements | PCAOB AS 2415 horizon | VP-E-050, VP-E-051 |
| ASC 205-40 look-ahead not applied; months from the filing date shown as arithmetic | the FASB text could not be opened | none (row E3, PARTIAL) |
| term-loan covenants not supplied; breach would be in the notes | Regulation S-X Rule 4-08(c); material contracts filed | VP-E-100, VP-E-010 |
| overhang from options, warrants, rights and convertibles | Item 201(d) column (a) | VP-E-101 |
| revenue interest with a redacted rate; licensor milestone and change-of-control clause | Item 601(b)(10) redaction and the Commission's power to require disclosure | VP-E-010 to VP-E-013 |
| ownership shifts of 62 points; the 80 percent cap for post-2017 losses and the IRS rate source | sections 382 and 172; Rev. Rul. 2019-04 Table 3 | VP-E-020 to VP-E-026 |
| commitments read from the notes, not a contractual obligations table | Release 33-10890 removed the table | VP-E-083, VP-E-084 |
| IPR&D treatment is a specialist flag; contingencies are the accountant's | practitioner articles, not standards | VP-E-030 to VP-E-034 |
| seller deck says "into 2028" against the 10-Q language: a seller's statement is a claim to cross-check | an engineering rule of this skill: a seller statement is a claim, not a source; the filed record controls | E-R18, E-R27 (no passage registered in this skill) |
