# Governance: design-control-tower

## Human gates
| Gate | What is presented | Deciding role |
|---|---|---|
| Each feed | feed, source, owner, latency | the function owner of that feed |
| Cadence | cadence per row and why | the feed owner and the launch decider |
| Watch list size | the number of rows | launch decider (named person) |
| Linked rules and responses | each row's rule id and response owner | each response owner; launch decider accepts |
| Safety routing | the pointer rows | the pharmacovigilance owner is told; the skill assigns no response |

## Review and release
The launch decider accepts by name. The skill records "prepared for acceptance" until a person accepts; it does not mark anything accepted.

## Flags
- [CHECK]: a rule not traced to a registered passage.
- [GAP]: a fact missing, never filled.
- example: a LEX value shown as a prompt only.

## Confidentiality
Unpublished launch plans and feed data stay in the team's environment.
