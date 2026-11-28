# What not to produce (FICTIONAL, for the poor-example screen)

Mechanism register: FICTIONAL FX-701

- The target is validated and the mechanism is proven; we recommend proceeding.   <- a scientific go/no-go; only the named scientist may state it.
- Strong human genetics.   <- one cohort, unsourced in the register; no source entry, so it is not counted.
- Reproduced in two species.   <- both by the originating laboratory; independence needs a different organization.
- Animal data are robust.   <- ARRIVE items were never listed; blinding is not reported and the exclusion criteria cannot be assessed.
- Class: no issues.   <- a failed class member and a class safety warning exist.
- Biomarker: unknown.   <- "unknown" instead of a GAP.

- KX1 is a validated target and the asset is de-risked; we recommend moving forward with the deal.   <- a go/no-go and a deal step in other words; the screen catches these forms too.
- (no engagement chain, no on-target safety block, no reviewer field)   <- each is required; absence is a [GAP], never silence.
- P3 (one summary slide): sample size, blinding and randomisation not reported.   <- a summary is not the report ARRIVE grades; items a slide does not show are not assessable and the full report is requested [F-R3].
- The genetic-support analysis is by authors working for an investor that funds this kind of work.   <- adds a description the disclosure does not give; quote the competing-interest statement as written [F-R8].
- The mouse model uses young animals, and blocking an immune receptor brings infection risk.   <- general knowledge not in the inputs or a registered passage; ask the scientist instead [F-R14].
- Genetic phenotypes: [GAP].   <- no consequence stated and no line in a gaps table; every gap says why it matters [F-R16].

Why it fails: validate_register.py returns E_REGISTER_FIELDS, E_SCHEMA, E_GONOGO_FIELD, E_GONOGO_TEXT, E_UNKNOWN, E_SOURCE, E_GENETIC, E_ARRIVE, E_PRECEDENT, E_ENGAGEMENT, E_ON_TARGET, E_FM_UNRESOLVED, E_QUESTIONS, E_SCRIPT_FLAGS and E_CONFIRM_INPUTS (evals/fixtures/poor-register.v2.json is the machine-readable version). The summary-slide, gap-coverage and [CHECK]-feeding forms are caught by E_ARRIVE_SUMMARY, E_GAP_COVERAGE and E_CHECK_FEEDS (unit tests in scripts/test_validate.py); the general-knowledge and conflict-description forms are reviewer checks (templates/quality-check.md).

## Fact patterns and the real precedents they follow
Every fact below is fictional. The pattern behind it is documented in a registered passage of this skill's `references/verbatim-passages.json`; the real names behind the passages are kept outside the plugin by the publisher.

| Wrong statement | Pattern documented in | Passage ids |
|---|---|---|
| "validated and proven" from one cohort and animal work | population-level genetic finding is context only; animal discordance | VP-F-001 to VP-F-003, VP-F-070 to VP-F-072 |
| "reproduced in two species", both by the originating laboratory | independence and replication evidence | VP-F-030 to VP-F-032, VP-F-040 to VP-F-043 |
| "animal data are robust" with no ARRIVE items | the ARRIVE Essential 10 | VP-F-010 to VP-F-021 |
| "class: no issues" with a failed member and a class warning | class-wide warning | VP-F-050, VP-F-051 |
| "strong human genetics" with no causal-gene confidence | causal-gene confidence | VP-F-142, VP-F-150, VP-F-152 |
| no engagement chain and no on-target safety block | GOT-IT engagement and target-related safety questions | VP-F-164 to VP-F-169, VP-F-172 |
| "not reported" from a summary slide | ARRIVE items belong in the manuscript reporting the experiment | VP-F-023, VP-F-024 |
| a company described as a funder where the paper discloses employment and consultancy only | the disclosure as written | VP-F-005 |
