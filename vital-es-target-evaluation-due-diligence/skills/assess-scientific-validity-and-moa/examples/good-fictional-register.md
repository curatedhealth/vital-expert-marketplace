# Mechanism register: FICTIONAL FX-701 (bd, asset, markets US and EU)

Prepared by: agent    Reviewed by: UNSIGNED    Version: 1    Release state: Draft
Scientific go/no-go: HUMAN ONLY (scientist: to be named) [F-R1]    Status: Draft    Markets: US and EU [F-R7]
(Every name, study and result here is FICTIONAL. Machine-readable version: evals/fixtures/good-register.v3.json; validate_register.py exit 0, status UNSIGNED.)

## Answer first (three lines)
1. Evidence chain as supplied: human_genetic, resting on one biobank cohort in which predicted loss-of-function coding variants in the kinase KX1 are associated with lower fibrosis risk. It is the only human evidence and it is not replicated.
2. Weakest points: the mouse finding was only partly reproduced by an independent laboratory and the rat finding by the originating laboratory alone; exposure, binding and functional activity are not shown in humans; a previous KX1 compound failed on efficacy and a KX-family compound carries a class safety warning, with no sourced differentiation; KX1 is also expressed in the kidney and no knockout phenotype is supplied.
3. Gaps that change what can be said: differentiation basis; human engagement data; knockout phenotype; a second cohort. Disabled rule SEOK-MOUSE-HUMAN-R2 (contested) is not applied.

## 1. Target and mechanism (as claimed)
| Target | Mechanism (as claimed) | Indication | Seller's words (claim_quote) | Source |
|---|---|---|---|---|
| FICTIONAL kinase KX1 | inhibition is claimed to reduce fibroblast activation | FICTIONAL progressive fibrosis | "KX1 is a validated driver of fibrosis" (quoted, not the register's view) | F-2, deck slide 4 |

## 2. Human evidence
First question (GOT-IT AB1, VP-F-163): is the target perturbation a cause or consequence of the human disease process? One cohort cannot settle it; it is question 2 for the scientist. No population-level figure was named in the request, so none is cited [F-R15].

| Kind | Cohort / study | Size | Finding (direction of effect) | Causal-gene confidence | Source |
|---|---|---|---|---|---|
| human_genetic | FICTIONAL biobank cohort (one cohort) | [GAP] (not in the summary supplied) | loss-of-function variants with lower fibrosis risk (direction matches inhibition) | mendelian_or_coding_variant (predicted loss-of-function coding variants) | F-1 |

## 3. Preclinical evidence and translatability
| Id | Model (species) | Originator | Source kind | Experimental unit; does n count units? | ARRIVE reported / 10 | What the model does not represent (from the inputs) | Strengths and weaknesses of the cited prior research | Source |
|---|---|---|---|---|---|---|---|---|
| P1 | bleomycin lung injury (mouse) | FICTIONAL Lab Alpha | full report | cage; whether n counts cages is not stated, so pseudoreplication cannot be excluded ([GAP]; VP-F-110) | 8 | the seller's report describes an acute injury model; the disease is chronic and progressive (F-2) | strength: randomized; weakness: no blinding, unit unclear | F-2 |
| P2 | unilateral injury (rat) | FICTIONAL Lab Alpha | full report | animal; n counts animals | 10 | second species but same laboratory and same injury concept (F-3) | strength: all ten items reported; weakness: one laboratory | F-3 |

ARRIVE Essential 10 item by item [F-R3]:

| Id | Study design | Sample size | Inclusion and exclusion criteria | Randomisation | Blinding | Outcome measures | Statistical methods | Experimental animals | Experimental procedures | Results |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | R | R | NA | R | NR | R | R | R | R | R |
| P2 | R | R | R | R | R | R | R | R | R | R |

## 4. Independent reproduction
| Finding | Performed by | New data collected | Independent of originator [F-ENG1] | Original result / repeat result (as given) | Degree [F-R24, F-ENG7] | Source |
|---|---|---|---|---|---|---|
| P1 | FICTIONAL Lab Beta | yes | yes | 40% / 22% reduction in lesion score versus vehicle (F-2, F-4) | same direction; the repeat effect is 45% smaller than the original [F-ENG7]; partial, not a confirmation (VP-F-101, VP-F-043) | F-4 |
| P2 | FICTIONAL Lab Alpha | yes | no | reproduced (originator only); effect sizes not given | not computed: the inputs give no effect sizes [F-R24] | F-3 |

## 5. Biomarkers and the exposure-to-engagement chain
| Marker | Type | Species | Target engagement shown | Source |
|---|---|---|---|---|
| FICTIONAL phospho-substrate in blood | pharmacodynamic (VP-F-075) | mouse | yes, in animals; not measured in humans | F-2 |

Human pharmacodynamic biomarker of target engagement: "no sourced pharmacodynamic biomarker shows target engagement in humans" (script flag) [F-R17].

| Link | State | Source | If not shown in humans: what cannot be told |
|---|---|---|---|
| Exposure at the site of action | shown in animals only (lung tissue levels in mouse) | F-2 | whether clinical doses reach lung fibroblasts |
| Target binding | shown in animals only | F-2 | whether KX1 is engaged at clinical doses |
| Functional pharmacological activity | not shown | none | whether binding changes fibroblast activity; a negative trial could not show whether the mechanism was tested |

## 6. Class precedent and on-target safety
| Agent | Target / mechanism | Outcome | What a class warning rests on for this agent | Source |
|---|---|---|---|---|
| FICTIONAL compound C1 | KX1 | failed_efficacy | not a warning | F-5 |
| FICTIONAL compound C2 | KX family | class_safety_warning | mechanistic extrapolation (vigilance, not proof of the same toxicity) | F-6 |

| On-target safety item (GOT-IT AB2) | Finding or [GAP] | Source |
|---|---|---|
| Genetic links to other phenotypes | carriers show no reported disease phenotype in the cohort summary | F-1 |
| Tissue expression (VP-F-165, VP-F-168) | expressed in lung fibroblasts and in kidney tubules | F-7 |
| Knockout phenotype | [GAP]: no knockout or conditional knockout data supplied | none |

## 7. Differentiation versus the class
| Versus | Claim | Basis | Source |
|---|---|---|---|
| [GAP] | no differentiation claim supplied | none | none |

## Failure-mode screen (FM-01 to FM-06)
| Mode | State | Register ref or reason | Gap |
|---|---|---|---|
| FM-01 | triggered | CF-01.02.06.1.1:independent_reproduction[1] | |
| FM-02 | triggered | CF-01.02.06.1.1:preclinical_evidence[0] | |
| FM-03 | triggered | CF-01.02.06.1.1:class_precedent[1] | |
| FM-04 | cannot tell | one cohort supplied; causal-gene confidence is stated but no second cohort | second cohort and replication of the association |
| FM-05 | triggered | CF-01.02.06.1.1:preclinical_evidence[0] | |
| FM-06 | cannot tell | expression in the kidney is reported; no knockout phenotype | knockout phenotype; kidney findings in toxicology |

## Gaps and their consequences [F-R16]
| Gap | What is missing | Why it matters |
|---|---|---|
| cohort size | the size of the biobank cohort | the weight of the only human evidence cannot be judged |
| second cohort | any replication of the KX1 association | the human link rests on one cohort |
| P1 experimental unit | what n counts in P1 | if n counts subsamples, variability is underestimated and false positives are likelier (VP-F-110) |
| P1 inclusion and exclusion criteria | not assessable from the report | ad hoc exclusion of data cannot be ruled out (VP-F-022) |
| exposure at the site of action in humans | human tissue or plasma exposure data | whether clinical doses reach lung fibroblasts is not shown |
| target binding in humans | human occupancy data | whether KX1 is engaged at clinical doses is not shown |
| functional activity | any measure, in any species | a negative trial could not show whether the mechanism was tested (VP-F-169, VP-F-172) |
| human pharmacodynamic biomarker | engagement shown in humans | target engagement at clinical doses is not shown |
| knockout phenotype | knockout or conditional knockout data | a target-related safety risk from modulating KX1 is not examined; class precedent alone does not cover it [F-R11] |
| differentiation | a sourced basis against C1 and C2 | class risk cannot be judged against this asset |

## Script runs and flags [F-R17]
- `mechanism_check.py` (machine input evals/fixtures/good-mechanism-input.v2.json): exit 0; evidence chain human_genetic; disabled rule printed: SEOK-MOUSE-HUMAN-R2 [CHECK] is not applied.
- script_flags: "no sourced pharmacodynamic biomarker shows target engagement in humans"; "the class has adverse precedents and no sourced differentiation addresses them"; "a class-wide safety warning exists; the safety section of the differentiation must address it. ..." (full text in the machine register).
- `validate_register.py` on evals/fixtures/good-register.v3.json: exit 0, status UNSIGNED.

## Questions for the named scientist
1. Please confirm the inputs the reproduction check used [F-R18]: P1 was repeated by FICTIONAL Lab Beta with new data; P2 by the originating laboratory, FICTIONAL Lab Alpha, with new data. Is that correct for each, and is Lab Beta a different organization from Lab Alpha?
2. Is one biobank cohort enough human support, and has the association been replicated elsewhere?
3. Does the class safety warning for compound C2 apply to FX-701's selectivity profile? (with the regulatory reviewer [F-R5])
4. What did the previous KX1 compound's failure show, and does FX-701 differ in the way that matters?
5. Does KX1 expression in kidney tubules raise a target-related safety question that the seller's toxicology addresses?
6. Without human exposure, binding and activity data, could a negative phase 2 be read as a test of the mechanism?

## Options to close each gap (effort, risk; options only, none recommended)
| Gap | Option | Effort | Risk |
|---|---|---|---|
| second cohort | ask the seller for any second-cohort analysis | low | may not exist |
| second cohort | look the variants up in a second public biobank | medium | different ancestry or phenotype definition |
| human engagement | request the phase 1 pharmacokinetic and biomarker report | low | may hold exposure but no engagement measure |
| knockout phenotype | request the knockout and toxicology study reports | low | a knockout phenotype may differ from the drug's effect |
| differentiation | ask the seller for selectivity data against compound C2 | low | seller data are claims to check |

## Decisions needed (owner)
| Decision | Deciding role (with F-GOV id) |
|---|---|
| Whether the evidence chain is strong enough to proceed (scientific go/no-go) | named scientist [F-GOV1] |
| Whether the class safety warning for compound C2 applies to FX-701 | named scientist with the regulatory reviewer [F-GOV3] |
| Whether to ask the seller for the independent laboratory's full report | owner not named by this skill [F-GOV9] |

## Open items
[CHECK]: SEOK-MOUSE-HUMAN-R2 (contested; not applied).  [GAP]: as in the gaps table.
Out of scope, with routes [F-R19]: clinical data, review-clinical-data-quality; probability and timeline, estimate-development-risk-and-timeline (final number human-owned; owner not named by this skill [F-GOV9]); deal value, a valuation capability outside this plugin, owned by the investment lead or BD head [F-GOV8].
Hand-off: review-clinical-data-quality once signed [F-GOV7].

## Fact patterns and the real precedents they follow
Every fact above is fictional. The pattern behind it is documented in a registered passage of this skill's `references/verbatim-passages.json`; the real names behind the passages are kept outside the plugin by the publisher.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| the human evidence is one biobank association (context, not a probability) | population-level analysis of genetic support | VP-F-001 to VP-F-003 |
| coding loss-of-function variants carry higher causal-gene confidence than an unmapped locus | causal-gene confidence | VP-F-142, VP-F-150, VP-F-152 |
| an independent laboratory reproduced the mouse finding only partly | replication effect sizes much smaller than the originals | VP-F-040 to VP-F-043 |
| the rat finding was repeated by the originating laboratory alone | reproduction by the originator is not independent (house rule F-ENG1); selected landmark findings often not confirmed | VP-F-030 to VP-F-032 |
| ARRIVE: blinding not reported, exclusion criteria not assessable; experimental unit unclear | the ARRIVE Essential 10 items; pseudoreplication | VP-F-016, VP-F-014, VP-F-022, VP-F-110 to VP-F-112 |
| the seller's report describes an acute injury model for a chronic disease | animal models benefit where trials show none | VP-F-070 to VP-F-072 |
| the gaps table names every gap with why it matters; the script flags are carried word for word; the first question confirms the script inputs | skill rules F-R16 to F-R18 (house rules) | none: house rules, cited by their F-R ids |
| exposure and binding shown in animals only; activity not shown | exposure linked to efficacy through target engagement; engagement in patients | VP-F-169, VP-F-172 (VP-F-173 abstract, prompt only) |
| kidney expression with no knockout phenotype | GOT-IT target-related safety questions | VP-F-164 to VP-F-168 |
| a prior compound failed; another in the class carries a class warning | class-wide warning triggered by one member's safety trial; vigilance, not proof | VP-F-050, VP-F-051, VP-F-121, VP-F-123 |
| target engagement shown with a blood biomarker in animals, not in humans | pharmacodynamic biomarker definition | VP-F-075 |
