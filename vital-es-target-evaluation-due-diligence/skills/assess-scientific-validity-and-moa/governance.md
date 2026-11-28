# Governance

## Human gates (present options, sources and consequences; name who decides; stop)
Each gate has a stable id (F-GOVn, also listed in SKILL.md). An output names an owner only as a gate below gives it, with the id; it never names an owner for anything else.
| Gate | What is presented | Deciding role |
|---|---|---|
| F-GOV1 The scientific go/no-go: whether the evidence chain is strong enough to proceed | the register: evidence chain grade, weakest points, class flags, questions | named scientist (scientific lead with disease and target expertise) |
| F-GOV2 How much weight a single human cohort, a single species or a single laboratory's result carries | the evidence rows and what each rests on | named scientist |
| F-GOV3 Whether a class failure or class warning applies to this asset's specifics (selectivity, dose, population) | the class precedent rows and the differentiation basis | named scientist, with the regulatory reviewer for safety warnings |
| F-GOV4 Whether a target-related safety finding (genetic phenotype, expression in a non-target organ, knockout phenotype) is acceptable | the on-target safety block with sources and gaps | named scientist, with the safety or toxicology lead |
| F-GOV5 Whether the mechanism can be judged tested if the clinical data are negative | the exposure-to-engagement chain | named scientist, with the clinical pharmacology lead |
| F-GOV6 Release of the register outside the buyer team | the signed register | BD head or investment lead |
| F-GOV7 Sign-off of the register | the register with its open items | a named scientist (name and date); until then UNSIGNED and HUMAN ONLY |
| F-GOV8 Deal value (out of scope; route only, F-R19) | the route: a valuation capability outside this plugin | investment lead or BD head |
| F-GOV9 Any other decision (a deal step such as a term sheet, requesting documents, naming the scientist, the final probability or timeline number) | the open item | owner not named by this skill: the output writes "owner not named by this skill [F-GOV9]" and never invents one |

## Review and release
A named scientist signs the register before it goes to the clinical data skill. The register is UNSIGNED until a person with a name and a date signs it [F-GOV7].

## Flags
- [CHECK]: a rule or status not traced to a registered verbatim passage from a dated primary document, or contested; a finding on which two sources disagree; a seller claim whose basis document is not named or supplied [F-R22]. A fact the request states directly is an input cited by its request item or input field, not [CHECK] [F-R22]
- [GAP]: a fact the documents do not give
- PARTIAL / abstract-only: a source read only in part (status PARTIAL); never used for a figure or a rule; an abstract may be quoted as a prompt and is labeled so
- UNSIGNED: no named reviewer
- SCIENTIFIC GO/NO-GO: HUMAN ONLY (shown on every register)
- ENGINEERING RULE: a design rule or constant that rests on no external source; each has an id F-ENGn (SKILL.md) and an output cites the id, never the label or a file

## Conflicts of interest
Where a cited analysis discloses competing interests (for example authors employed by, or consulting for, a company; or a company reporting its own preclinical audit), the reference quotes the disclosure as the source writes it (for example VP-F-005) and adds nothing about the named companies, such as calling them funders or investors, unless a registered passage says so [F-R8]. The seller's own data are claims to check, not independent evidence [F-R21]; a seller claim counts only with its basis document [F-R22].

## Confidentiality
Seller data, unpublished study reports and the buyer's views stay inside the buyer's environment. Do not paste them into public tools.
