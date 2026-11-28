# Intake: monitor-lifecycle-triggers

Ask for all of these in one message.
1. The assets on the watch list. Missing: ask; do not infer assets from the portfolio.
2. The triggers the team watches, in its own words, and for each: the metric or event, the feed, the feed owner. If none are named: ask; do not propose the example triggers as the team's list.
3. For each series trigger: the limit, the direction (above or below), the window in consecutive periods, and the person who set them. Missing: record `limit: [GAP]` and do not run the script on that row.
4. For each trigger: the severity word the team uses (watch, act or escalate), the response owner and forum, and the arc (tactical, strategic or none) if the team uses arcs. Missing: record [GAP].
5. Which items are safety items. Those are routed to pharmacovigilance with a pointer row only.
6. For rule-change triggers: the cited rule and the source with its stated date. Missing date: mark [CHECK].
7. Any assumption in the strategy register each trigger is the signpost for. Missing: proceed; assumption_link stays empty.

Don't: never assume a trigger, a limit, a window, a severity or a feed. Never choose an owner. If asked to "suggest the thresholds", refuse and ask the team. Never evaluate a safety metric as a commercial item.
