# Governance: define-signal-rules

## Human gates
| Gate | What is presented | Deciding role |
|---|---|---|
| Detector set | the detectors chosen and frozen | launch decider |
| Limits and windows | each limit, its baseline and its setter | the named setter; launch decider accepts |
| Severity map | rule, severity, arc | launch decider (named person) |
| Responses | each rule's response and forum | each response owner |
| Safety routing | pointer rows only | the pharmacovigilance owner is told; no response is assigned here |

## Review and release
The decider accepts by name. The skill records "prepared for acceptance" until a person accepts. A rule that escalates is never auto-actioned; a person validates every signal.

## Flags
- [CHECK]: a rule not traced to a registered passage.
- [GAP]: a fact missing, never filled.
- example: a LEX value shown as a prompt only.

## Confidentiality
Unpublished launch data and baselines stay in the team's environment.
