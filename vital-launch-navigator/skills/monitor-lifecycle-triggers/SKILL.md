---
name: monitor-lifecycle-triggers
description: "Use when a launch or brand team keeps a watch list of lifecycle triggers (loss of exclusivity, competitor entry, formulary change, rule change, indication or cannibalization signals) and needs to see which assets crossed a limit the team set. Produces a watch list with a state per trigger and a decision slot. Not for designing the Control Tower (use design-control-tower), not for setting limits (the team does), not for safety signals (those go to pharmacovigilance)."
metadata:
  level: CF04
  register_code: CF-04.01.09.3.3
  verb: monitor
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.3 Portfolio Optimization
  agent: launch-navigator-agent
  atoms: [classify-text-labels, compose-draft]
  requires: []
  feeds: [define-signal-rules, plan-lifecycle-and-loe]
  tools: [scripts/trigger_watch.py]
  tier: Standard
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional; no expert review.
---

# Monitor lifecycle triggers

## What competent output looks like
- Every watch row is written in the one signal rule grammar (rule_id, metric, detector, limit, window, severity, response, arc, route, assumption_link) and every limit, window and severity was set by a named person. The skill supplies none.
- Every row has a named response owner and a cited feed or rule source. A rule-change row cites a dated source; an undated source is marked [CHECK].
- Each row shows one state: crossed, not crossed, or not evaluated with the gap listed. A missing reading is never read as "not crossed".
- A safety signal is never a row with a commercial severity. It appears only as a read-only pointer to the pharmacovigilance process.
- A crossed limit is a detection, not a decision. The decision slot is filled by the named person, never by the skill. The staged order (detection, then validation, then response) is borrowed from a pharmacovigilance guideline [VP-E-001]; applying it to commercial triggers is the design's extension [CHECK].
- LEX trigger examples appear only as prompts marked "example", without numbers.
- The script exits 0, or every crossed row and gap is listed in the document.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Team lists triggers, limits, windows, severities, owners and routes (task 01) | none | human only |
| 3 | Check the feeds: collect readings from the feed owners and label free-text notes with the team's trigger kinds (task 02) | classify-text-labels (labels = the team's trigger kinds) | agent alone |
| 4 | Evaluate each row against the team's limit (task 03) | scripts/trigger_watch.py | agent drafts; human reviews |
| 5 | Route safety items to the pharmacovigilance pointer; decide intervention per crossed row (task 04) | none | human only |
| 6 | Assemble the watch list; hand in-market assets to define-signal-rules (task 05) | compose-draft | agent alone |

## Rules specific to the method
- A limit, a window and a severity are numbers or words a named person set. If none is entered the script refuses (exit 2) and the row is marked "limit: [GAP]".
- The skill never ranks assets, never recommends an intervention and never sets a severity. It states what crossed.
- Event rows (a competitor approval, a rule change, a formulary decision) have no series: one occurrence is the trigger. The team names who confirms the occurrence.
- Safety metrics (adverse-event rates, label-evaluation alerts) are routed to pharmacovigilance, which has its own defined signal-management process [VP-E-001]. The pointer-row-only display and the script refusal are design decisions [CHECK].
- Lifecycle planning itself belongs to plan-lifecycle-and-loe; the Control Tower belongs to design-control-tower. This skill watches the list the team made.

## Method anchoring
Each judgment names a standard in references/method-standards.md (LT-1 to LT-7). The only external anchor is the EMA pharmacovigilance signal-management guideline (read in the original; LT-4, LT-5, passages VP-E-001 to VP-E-004); LEX trigger examples are class V (VP-L-001, VP-L-002). Everything else is design or owner ruling and is UNVERIFIED or [CHECK]. The design package rates this skill Light; this kit is built to the Standard structure and the anchor gap is unchanged.

## Connectors
Function-owned feeds arrive as a file or table from the feed owner (Market Access, Regulatory, Competitive Intelligence, Legal for dates). Verify `check_claim` for each rule cited. Navigator `chain_trace` for outcome links, optional. Never to estimate a reading, never to set a limit. Without a feed the row stays "not evaluated: [GAP]".

## Quality bar
Script exit 0, or every crossed row and gap listed; every row has an owner and a source; no commercial severity on a safety item; no invented limit; the decision slot is empty until a named person fills it.
