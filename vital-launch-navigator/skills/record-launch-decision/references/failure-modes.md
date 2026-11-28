# Failure modes: record-launch-decision

Status tokens as in method-standards.md. Platform guards (script and task behavior) are owner or authoring-standard rules and carry no external source.

| ID | Failure | Seen as | Guard | Status | Passage |
|---|---|---|---|---|---|
| FM-RD-1 | Record missing the dissent line (spec FM-X1) | no name under dissent, no named "none" | script flags an empty or unnamed dissent; intake asks for it | PARTIAL. LEX only (class V): dissent must be captured with every gate decision. The "named none" form is owner ruling Q-13. | VP-L-001 |
| FM-RD-2 | Prediction without a range or a date (spec FM-X2) | a single number, or no metric or date | script requires low, mid, high, metric and date the team entered | UNVERIFIED (owner ruling Q-02; platform rule) | none |
| FM-RD-3 | Assumptions without a signal (spec FM-X3) | an assumption with no signal, threshold or owner | script flags each missing field as [GAP] | [CHECK] signpost source (RAND SS-S14) not readable | none |
| FM-RD-4 | Record made after the window (spec FM-X4) | record filed late, from memory | the window is the team's; task 01 starts from upstream state while it is fresh | [CHECK] LEX trace-timeliness target is an example only; no external source | none |
| FM-RD-5 | Signed status assumed | record marked signed, or ratified, by the skill | script refuses a signed claim; template says "prepared for signature" | UNVERIFIED (platform rule, no external source) | none |
| FM-RD-6 | Borrowed numbers | a weight, a confidence or a range copied from another launch | script refuses a weight with no setter; intake forbids suggestions | UNVERIFIED (owner ruling Q-09; platform rule) | none |
| FM-RD-7 | Committee as decider or signer | "Steering committee" in Decide or Signers | script flags group names; committees go under Advise | PARTIAL. Bain and Atlassian describe one decider in general decision roles (not launch-specific); the committee rule is owner ruling Q-03. | VP-E-002, VP-E-004 |
| FM-RD-8 | Bias check recorded as "clean" | result reads clean | script flags it | UNVERIFIED (owner ruling Q-13; platform rule) | none |
| FM-RD-9 | Silent gap filling | an empty part replaced with a guess | every gap is listed as [GAP] and the status stays blocked | UNVERIFIED (platform rule, no external source) | none |
