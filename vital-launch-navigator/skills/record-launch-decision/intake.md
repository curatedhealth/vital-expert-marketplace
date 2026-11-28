# Intake: record-launch-decision

Ask for all of these in one message.
1. What decision this record is for, and its type: gate decision, strategy revision or war room decision. For a gate decision: the gate code the team uses. Missing: ask; do not infer a gate.
2. The named decider, and who advises, who is informed and who implements. Missing decider: record `decide: [GAP]`; the signature status stays "blocked".
3. What exists upstream: frame, options, criteria with weights and scores, pre-mortem, red-team view, bias check, dissent, verdict, predicted range, confidence, assumptions. Missing parts: list each as [GAP]; do not write them.
4. The team's settings: the gates that require a pre-mortem and the gates that require a red team (none is allowed if stated explicitly), and the person who set them. Missing: stop; the script will not run without them. LEX examples are shown as prompts only.
5. Whether the Navigator and Companion connectors are reachable. Not reachable: use templates/decision-record.md.
6. If this is a revision: the earlier record and its decision ID.

Don't: never assume a verdict, a confidence, a weight, a score, a range, a date or a signer. Never mark the record signed or ratified. If a request is to "fill in the confidence" or "pick the verdict", refuse and ask the decider.
