# Failure modes: design-gate-framework

Status tokens as in method-standards.md. Platform guards (script and task behavior) are owner or authoring-standard rules and carry no external source.

| ID | Failure | Seen as | Guard | Status | Passage |
|---|---|---|---|---|---|
| FM-GF-1 | Activity criteria | "Plan approved", "Report completed" | task 02 check; lint flags activity language | PARTIAL. LEX only (class V): activity criteria give "false assurance". | VP-L-004 |
| FM-GF-2 | Borrowed bars | numbers from another launch appear as defaults | lint refuses a bar with no setter; intake forbids suggestions | UNVERIFIED (owner ruling Q-09; platform rule, no external source) | none |
| FM-GF-3 | Committee as decider | decider reads "Steering committee" | lint flags group deciders | PARTIAL. Bain: "one person who must decide" (general decision-roles source, not gate-specific); the committee rule itself is owner ruling Q-03. | VP-E-003 |
| FM-GF-4 | Invented calendar | dates or day counts not from the team | calendar is "not yet set" until the team supplies entries | UNVERIFIED (owner ruling, no external source) | none |
| FM-GF-5 | Ratification assumed | document marked ratified without a signature | template states "prepared for ratification"; governance.md | UNVERIFIED (platform rule, no external source) | none |
| FM-GF-6 | Silent gap filling | empty owner or evidence replaced with a guess | lint lists [GAP] and the agent keeps it | UNVERIFIED (platform rule, no external source) | none |
| FM-GF-7 | Gates become status meetings | no decision on the table at the gate | task 01 requires a decision statement and a decider per gate | PARTIAL. LEX only (class V). | VP-L-001 |
| FM-GF-8 | Unclear accountability at interfaces | global versus local, center versus business unit, function versus function, inside versus outside decisions with no named decider | task 04 | VERIFIED (Bain names these four bottlenecks; read in the original page) | VP-E-004 |
