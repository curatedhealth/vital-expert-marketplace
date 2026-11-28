# Mechanism register: {asset} ({buyer_mode}, {unit}, markets {markets} [F-R7])

Prepared by: {agent or person}    Reviewed by: {name, role, date or UNSIGNED}    Version: {n}    Release state: Draft
Scientific go/no-go: HUMAN ONLY (scientist: {name}) [F-R1, F-GOV1]    Status: Draft; UNSIGNED until a named scientist signs [F-GOV7]
Structure: decision-ready order of the authoring anatomy 3.6 [F-ENG9].

Writing rules for this template (they apply to every output, whatever its length):
- Every section below appears, in this order. A short answer shortens rows; it never drops a section, the gaps table or the script section [F-R16].
- Every rule, period, threshold, scope limit or number carries its id in brackets: a skill rule (F-Rn), an engineering rule (F-ENGn), a governance gate (F-GOVn), a script rule (for example ARRIVE-FULL-REPORT), a passage (VP-F-...), a failure mode (FM-0n) or an input (request item n, input field, data-room source). Cite the id, never a file name and never the bare words "engineering rule". A statement that cannot carry an id is left out [F-R12].
- Who decides or owns something is written only as an F-GOV gate gives it, with the id; anything else is "owner not named by this skill [F-GOV9]" [F-R12].
- Facts the request states directly are inputs: cite the request item or input field and count them; a seller claim without its basis document is [CHECK] [F-R22]. Inputs are copied as given, never changed or filled [F-R23]. A date the inputs do not give is [GAP] [F-R27].
- A value marked [CHECK] or [GAP] is never used to count, grade, bound, compute or describe anything else, even as a "not adopted" figure; say what it blocks [F-R13].
- Nothing from general knowledge: no statement about a drug class, the target's biology, a model's features (age, sex, strain), a row's population, route or exposure, or a regulator that is not in the inputs or a registered passage for that row; ask the scientist instead. Questions do not presuppose facts the inputs do not give [F-R14].
- Competing interests of a cited analysis are quoted as the source discloses them, with nothing added about the named companies [F-R8].

## Answer first (three lines)
1. The evidence chain as supplied [F-ENG3]: {human_genetic | clinical_pharmacology | preclinical_only | none}, in one sentence of what that rests on.
2. The weakest points of the chain (for example single cohort, originator-only reproduction, no human engagement data, an unaddressed class failure, an unexamined on-target safety question) and what each puts at risk.
3. Disabled rules ([CHECK]) and GAPs that change what can be said.

## 1. Target and mechanism (as claimed)
| Target | Mechanism (as claimed) | Indication | Seller's words (claim_quote) | Source |
|---|---|---|---|---|

## 2. Human evidence
First question (GOT-IT AB1, VP-F-163, a prompt): is the target perturbation a cause or consequence of the human disease process?
Population-level figures are context only, never this asset's probability and never combined [F-R15]. If the request or inputs name any such figure, explain each one here as population-level context with its id (for example the approval base rate across clinical programmes, VP-F-001; the relative figure for genetic support, VP-F-003); otherwise do not cite them.

| Kind | Cohort / study | Size | Finding (direction of effect) | Causal-gene confidence (Mendelian or coding variant / GWAS locus mapped / GWAS locus not mapped / [GAP]; unranked) [F-R9, F-ENG4] | Source |
|---|---|---|---|---|---|

## 3. Preclinical evidence and translatability
ARRIVE grades reporting, not truth [F-R3]. Items are graded on the full report (VP-F-023, VP-F-024). Source kind: full report (study report or full paper) or summary (slide, abstract, poster, deck, notes); with a summary only, every item it does not show is "not assessable", never "not reported", and the full report is a gap [F-R3, F-ENG2, ARRIVE-FULL-REPORT]. Each item is copied from the source as given [F-R23].

| Id | Model (species) | Originator | Source kind | Experimental unit; does n count units? (VP-F-110, VP-F-111) | ARRIVE reported / 10 | What the model does not represent (from the inputs only [F-R14]) | Strengths and weaknesses of the cited prior research (VP-F-171) | Source |
|---|---|---|---|---|---|---|---|---|

ARRIVE Essential 10, item by item for every study (R = reported, NR = not reported, NA = not assessable, a gap) [F-R3]:

| Id | Study design | Sample size | Inclusion and exclusion criteria | Randomisation | Blinding | Outcome measures | Statistical methods | Experimental animals | Experimental procedures | Results |
|---|---|---|---|---|---|---|---|---|---|---|

## 4. Independent reproduction
A reproduction needs its own data (VP-F-100); its result is a degree, not pass/fail (VP-F-101), and a successful repeat does not confirm the finding (VP-F-043); independent means a different organization [F-R2, F-ENG1]. A repeat the request states (performer, own data, organization, result) is an input, cited by its request item, and counts [F-R22].

| Finding | Performed by | New data collected | Independent of originator [F-ENG1] | Original result / repeat result (as given) | Degree: relative difference from `mechanism_check.py`, or why not computed [F-R24, F-ENG7] | Source |
|---|---|---|---|---|---|---|

## 5. Biomarkers and the exposure-to-engagement chain
| Marker | Type (pharmacodynamic per VP-F-075, other, or [GAP] if the inputs do not say) [F-R23] | Species (as the input gives it for this row [F-R14]) | Target engagement shown | Source |
|---|---|---|---|---|

Human pharmacodynamic biomarker of target engagement: {the marker and source, or the script flag word for word: "no sourced pharmacodynamic biomarker shows target engagement in humans"} [F-R17].

| Link [F-R10] | State (shown in humans / shown in animals only / not shown / [GAP]) [F-ENG5] | Source | If not shown in humans: what cannot be told |
|---|---|---|---|
| Exposure at the site of action | | | |
| Target binding | | | |
| Functional pharmacological activity | | | |

## 6. Class precedent and on-target safety
| Agent | Target / mechanism | Outcome [F-ENG6] | What a class warning rests on for this agent (trial, pharmacovigilance or pooled, mechanistic extrapolation) [F-ENG6] | Source |
|---|---|---|---|---|

If no class precedent is supplied: "class precedent: [GAP]; class risk cannot be judged" (also in the gaps table). Whether a class warning reaches or applies to this asset is a question for the scientist with the regulatory reviewer, never a statement here [F-R5, F-GOV3].

| On-target safety item (GOT-IT AB2) [F-R11] | Finding or [GAP] | Source |
|---|---|---|
| Genetic links of the target to other diseases or phenotypes (loss- or gain-of-function carriers; VP-F-164, VP-F-166) | | |
| Tissue expression of the target, in humans or animals (VP-F-165, VP-F-168); expression shown only in the disease tissue leaves other tissues a [GAP] | | |
| Knockout or conditional knockout phenotype (may differ from the drug's effect, VP-F-167) | | |

Each [GAP] here states its consequence in the gaps table: a target-related safety risk from modulating the target is not examined, and class precedent alone does not cover it [F-R11, F-R16].

## 7. Differentiation versus the class
| Versus | Claim | Basis | Source |
|---|---|---|---|

A claim without a basis and a source is recorded and not counted [F-R5, F-R13]. A seller claim whose basis is named but whose basis document is not supplied has source [CHECK] and is not counted [F-R22].

## Failure-mode screen (FM-01 to FM-06)
| Mode | State (triggered / not triggered / cannot tell) [F-ENG8] | Register ref (report_ref: CF-01.02.06.1.1:<section>[<n>]) or reason | Gap |
|---|---|---|---|

## Gaps and their consequences [F-R16]
Every [GAP] anywhere above appears here once. Never "unknown".

| Gap | What is missing | Why it matters (what it puts at risk, or what cannot be told) |
|---|---|---|

## Script runs and flags [F-R17]
- `mechanism_check.py`: exit code; evidence-chain grade; disabled rules printed ([CHECK]); every line of script_flags, word for word; the degree line of each repeat.
- `validate_register.py` on the machine-read register: exit code and status.

## Questions for the named scientist
1. Confirm the inputs the scripts used [F-R18]: for each reproduction, who performed it, whether it collected new data, and whether the performer is a different organization from the originator; for each engagement link and biomarker, the species and the source.
2. ...

## Options to close each gap (effort, risk; options only, none recommended)
| Gap | Option | Effort | Risk |
|---|---|---|---|

## Decisions needed (owner)
Deciding roles only as the F-GOV gates give them, with the id; any other decision: "owner not named by this skill [F-GOV9]".

| Decision | Deciding role (with F-GOV id) |
|---|---|
| Whether the evidence chain is strong enough to proceed (scientific go/no-go) | named scientist [F-GOV1] |
| Whether a class failure or warning applies to this asset (where class precedent exists) | named scientist with the regulatory reviewer [F-GOV3] |
| Whether a target-related safety finding is acceptable (where one is recorded) | named scientist with the safety or toxicology lead [F-GOV4] |

## Open items
[CHECK]: ...  [GAP]: ...
Out of scope, with routes [F-R19]: clinical data, review-clinical-data-quality; probability of success and timeline, estimate-development-risk-and-timeline (final number human-owned; owner not named by this skill [F-GOV9]); deal value, a valuation capability outside this plugin, owned by the investment lead or BD head [F-GOV8]; a deal step such as a term sheet, outside this skill (owner not named by this skill [F-GOV9]); markets other than US and EU, [GAP] [F-R7].
Hand-off: review-clinical-data-quality (signed register only [F-GOV7]).
