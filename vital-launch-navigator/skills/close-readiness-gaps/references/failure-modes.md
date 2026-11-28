# Failure modes: close-readiness-gaps

| ID | Failure | Seen as | Guard | Status | Passage |
|---|---|---|---|---|---|
| FM-G1 | Gap with no owner | status 'assigned' with a blank owner | script finding: cannot be marked assigned without a named owner | [CHECK] (CG-1) | none |
| FM-G2 | Closure by activity | "outreach completed" | task 01 check; script flags activity wording | [CHECK] (CG-2) | none |
| FM-G3 | Gap quietly accepted | option 'accept the gap' with no named person | script finding; governance gate | [CHECK] (CG-3) | none |
| FM-G4 | Missing options | only one closure option on the table | script flags a set without accept or delay | [CHECK] (no source found) | none |
| FM-G5 | Blocker with no forum | critical-path gap, no escalation target | script flags it; forum named by the team | [CHECK] (CG-4 supports clear decision roles only) | none |
| FM-G6 | Skill chooses | an option marked preferred by the agent | task 02 check; chooser must be a named person | UNVERIFIED (platform rule: people decide, the skill prepares) | none |
| FM-G7 | Not a gap by the team's own bar | score at or above the bar listed as a gap | script flags it | UNVERIFIED (platform rule, owner ruling Q-09) | none |
