# Failure modes: build-launch-scenarios

Status: VERIFIED only where a registered external passage shows the failure. Guards are plugin design and carry no external claim.

| ID | Failure | Seen as | Guard | Status | Passage |
|---|---|---|---|---|---|
| FM-S1 | Scenarios disconnected from choices and thresholds | a scenario with no trigger or no move | task 03 check; script lists scenarios lacking either | [CHECK] LEX only (class V) | VP-L-001 |
| FM-S2 | Single-point forecast | one number presented as the plan | template shows envelope and tornado; document must show a range | UNVERIFIED: the two FiercePharma pages (on Cha et al. and L.E.K.) returned a Cloudflare block; the Nature Reviews Drug Discovery article (doi 10.1038/nrd4127) showed only the opening paragraphs, which state the research questions, not a finding | none |
| FM-S3 | Base rate ignored | P50 accepted without the reference-class position | task 05 requires the position or "not yet run" | [CHECK] the reference-class source belongs to the anchor-forecast-to-reference-class skill and was not opened here | none |
| FM-S4 | Access headwinds underestimated | payer or access drivers missing from the drivers | task 01: the team is asked whether access drivers are in; the skill does not add them | VERIFIED for the two news accounts: slow formulary coverage after the Entresto launch, and lack of coverage leading to low Aduhelm sales (secondary reporting, not studies) | VP-E-002, VP-E-003 |
| FM-S5 | Borrowed ranges | numbers from another launch appear as defaults | script refuses a range with no named setter; intake forbids suggestions | [CHECK] platform guard (owner ruling Q-09); no external claim | none |
| FM-S6 | Envelope read as probability | all-low and all-high read as P10 and P90 | document states the mapping and who stated it, or "not stated" | [CHECK] design inference (see SC-2) | VP-L-002 |
| FM-S7 | Silent gap filling | empty source, owner or move replaced with a guess | script lists [GAP] and the agent keeps it | [CHECK] platform guard (authoring standard); no external claim | none |
