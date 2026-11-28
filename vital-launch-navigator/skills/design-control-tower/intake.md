# Intake: design-control-tower

Ask for all of these in one message.
1. The value tree leaves and the assumption-register signposts for the tower to watch. Missing: ask; do not invent signposts.
2. For each candidate feed: the named function owner, the source system, and the refresh cadence the owner can support. Missing owner: record the row with `owner: [GAP]`.
3. The launch decider and the number of watched rows they will accept (the team sets this number). Missing: stop before step 6.
4. Which metrics are safety metrics (adverse-event rates, label-evaluation alerts). They get a read-only pointer row routed to pharmacovigilance.
5. Any existing dashboards or reports the team already uses. Missing: proceed.
6. The gate at which the team wants the tower armed. Missing: "not yet set".

Don't: never assume a feed list, a cadence, a row count, a threshold or a date. Never choose an owner. Never assign a commercial severity or response to a safety metric. If asked to "pick the usual feeds", offer the menu as a prompt labeled example and ask the team to choose.
