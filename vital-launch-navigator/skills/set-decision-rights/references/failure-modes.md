# Failure modes: set-decision-rights

Status tokens as in method-standards.md. Platform guards (script and task behavior) are owner or authoring-standard rules and carry no external source.

| ID | Failure | Seen as | Guard | Status | Passage |
|---|---|---|---|---|---|
| FM-DR-1 | Two deciders or none (spec FM-D1) | two names or an empty cell in Decide | script requires exactly one name per row | VERIFIED for the general principle: Bain describes one person who decides, Atlassian says the Approver should be one person. The exactly-one-name rule is owner ruling Q-03. | VP-E-002, VP-E-011 |
| FM-DR-2 | Vetoes without alternatives (spec FM-D2) | an Agree with no alternative and no way forward | script requires an escalation target for every Agree; task 05 resolves each | VERIFIED (Bain 2006: a veto must come with an alternative or an escalation) | VP-E-003 |
| FM-DR-3 | Input filtered through overlapping committees (spec FM-D3) | the same advice routed through several forums | task 02 lists Advise by named person; committees advise, they do not decide | VERIFIED as a case description (Wyeth), not a measured effect | VP-E-004 |
| FM-DR-4 | Unclear decision rights at an interface (spec FM-D4) | global and local, center and business unit, function and function, or inside and outside decisions with no named decider | task 04 checks each interface the team named | VERIFIED | VP-E-005 |
| FM-DR-5 | Committee as decider | "Steering committee" in Decide | script flags group deciders | PARTIAL. Bain and Atlassian describe one decider in general decision roles; the committee rule is owner ruling Q-03. Bain adds that consensus "can be an obstacle to action". | VP-E-002, VP-E-006, VP-E-011 |
| FM-DR-6 | Names proposed by the agent | the draft shows who should decide | intake and task 02 forbid it; people assign every role | UNVERIFIED (owner ruling Q-09; platform rule) | none |
| FM-DR-7 | Ratification assumed | matrix marked ratified | script refuses a ratified claim; template says "prepared for ratification" | UNVERIFIED (platform rule, no external source) | none |
| FM-DR-8 | Scope creep into field force, territories or MSL deployment | a row about sizing a field force | script refuses; one-line pointer to the function plugin | UNVERIFIED (owner ruling 8e) | none |
| FM-DR-9 | LEX list used as the team's | example decisions copied in | intake item 2; examples appear only as prompts | UNVERIFIED (owner ruling Q-09; platform rule) | none |
