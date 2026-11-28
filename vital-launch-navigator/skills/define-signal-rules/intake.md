# Intake: define-signal-rules

Ask for all of these in one message.
1. The watch list (from design-control-tower) and the register signposts for each rule to serve. Missing: stop; ask for design-control-tower first.
2. The baseline period or analog band for each series feed, as numbers the team supplies, and who set the limits. Missing limits: refuse; offer no number.
3. The detector the team chooses per feed and its parameters, frozen before monitoring starts. Missing: ask; the published forms in SKILL.md are examples, not a menu to pick from for them.
4. Severity words (watch, act, escalate), the response owner, the forum and the arc (arc1, arc2 or none) per rule. Missing owner: `owner: [GAP]`.
5. Which feeds are safety metrics. They get route pv and no commercial severity.
6. A history series for the back-test (the quiet baseline and the current period). Missing: say the false-alarm count was not computed.
7. Event triggers (competitor approval, legislation change, publication rejection) as event rules with a named owner.

Don't: never supply or suggest a limit, a sigma multiple, a window, a severity, a response time or a rule count. Never copy a LEX or dossier rule. Never assign a response to a safety metric.
