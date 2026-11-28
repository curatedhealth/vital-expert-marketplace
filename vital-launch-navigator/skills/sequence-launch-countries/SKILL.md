---
name: sequence-launch-countries
description: "Use when a portfolio team must decide market order and a go, defer or no-go call per market, once the Market Access owner has handed over the reference-pricing inputs. Produces candidate sequences (including a defer option) with team-entered net prices cascaded through team-entered referencing rules, access time against a team-entered benchmark, a most-favored-nation flag per market, and a per-market decision table. Not the pricing-spillover analysis (Market Access), not regulatory pathway analysis, not a price estimate, and not the choice (the portfolio lead decides)."
metadata:
  level: CF04
  register_code: CF-04.01.09.3.4        # pending: no live row yet
  verb: sequence
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.3 Portfolio Optimization
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [build-wave-plan, run-gate-review, record-launch-decision]
  tools: [scripts/price_cascade.py, Verify check_claim (optional), Decision Companion tradeoff and widen-options (optional), Market Access suite connectors (status reads)]
  tier: Standard
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional; no expert review. Original papers not reachable (abstracts and summaries only).
---

# Sequence launch countries

## What competent output looks like
- The Market Access owner has handed over, as one simple table per input, the reference baskets, the referencing rule per market and the corridor, each with its source. If that table is missing, the work stops at step 1 and lists the request. The skill never estimates a cascade.
- Every net price is entered by a named person. Every referencing rule is one of the types the script knows (minimum, average, lowest three with a team factor), with its basket and source. The Market Access lead states, per market, whether the price is capped at the reference.
- Candidate sequences are the team's and include a defer or do-nothing option, a one-market option and a launch-everywhere option, or the output lists the absent one as [GAP].
- The output shows, per sequence and market, the referenced price, the effective price, the erosion against the entered price, access time against the team's benchmark, and the most-favored-nation flag. It ranks nothing and recommends no sequence.
- Each market has a go, defer or no-go call with a rationale and a named decider, or the line reads "prepared for decision".
- No price, rule, factor, benchmark or sequence comes from LEX or TYK2 examples. The LEX statement of a share of global revenue lost to reference pricing is not quoted (its source is a generic landing page).

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md); read the Market Access inputs and list gaps (task 01) | none | agent asks and lists gaps; human supplies |
| 2 | Team lists candidate sequences, including defer, one market only and every market (task 02) | Decision Companion widen-options (optional) | human only |
| 3 | Team enters prices, rules, baskets, caps and flags; Market Access lead confirms (task 03) | none | human only |
| 4 | Cascade each sequence (task 04) | scripts/price_cascade.py | agent alone |
| 5 | Overlay access timing and patient-access trade-offs (task 05) | compare-against-criteria (criteria = the team's access criteria; states = met / not met / unscored) | agent drafts; human reviews |
| 6 | Per-market go, defer or no-go with rationale; draft the plan (task 06) | compose-draft | agent drafts; human decides |
| 7 | Panel gate before the order is committed (run-gate-review, portfolio profile) | none | human only |

## Rules specific to the method
- Many countries set prices by referencing the average, or another metric, of a basket of other countries [VP-E-001]. A sequence is therefore compared with the cascade modeled, not decided market by market [VP-L-001].
- Launching first in free-pricing countries and later in countries that reference the minimum, or a share of the lowest three prices, was the pattern in one ten-year model [VP-E-002] [VP-E-003]. The skill lists this as a prompt for the team's baskets, not as a rule: the source was read as an abstract only and the model's inputs were not seen, so a must or should drawn from it is [CHECK].
- Identical list prices can still erode through referencing, up to 12 percent in some markets in that model [VP-E-004]. The size of erosion for the team's own baskets comes only from the team's inputs.
- Simulating the cascade matters for sequence choice, and some erosion should not take priority over patient access [VP-E-005]. The skill therefore keeps the access timing and access trade-off column beside the price column.
- Access time is compared with a benchmark the team enters. One published median is 532 days, from 56 days in Germany to 1,201 days in Romania [VP-E-006]; it is shown as an example the team may adopt, never as a default.
- Most-favored-nation exposure is a per-market flag supplied by Market Access. For a product with strong exposure, the choice between a U.S.-focused path and full global launch is made asset by asset [VP-E-007]; partial ex-U.S. launches are named a losing strategy in many cases [VP-E-008], and delays beyond about two to three years risk missing ex-U.S. peak sales before loss of exclusivity [VP-E-009]. These come from a vendor white paper: they are prompts and flagged "vendor source", not thresholds.
- Referencing explains a share of launch delay in lower-income European countries [VP-E-010] [VP-E-011]. The size of any effect for the team's markets is not taken from these.
- The effect of the EU joint clinical assessment on launch order is anticipated, not measured [VP-E-012]. The skill states no sequence effect from it.
- Submitting to the hardest health technology assessment body first without cross-reference evidence is a LEX failure statement [VP-L-003]; it is a prompt, class V.
- The script refuses to run (exit 2) without a net price and setter per market, an explicit rule (or an explicit null) per market, a source on every rule, a known rule type, a factor for the lowest-three type, the Market Access lead's cap statement, and an MFN flag per market. "Unknown" is a valid MFN entry and is listed as [GAP].
- The reading of "90% of the lowest 3 prices" as a factor times the mean of the lowest three is [CHECK]: the abstract does not define it.

## Method anchoring
Each judgment names a standard in references/method-standards.md (SC-1 to SC-10) and a register row where one exists. No standard on file means [CHECK].

## Connectors
Market Access suite connectors (for example scheme lists and reimbursement status) are the source of status facts only; the cascade inputs arrive from the Market Access owner as a table with a source. Verify `check_claim` for each source statement against its quoted passage. Decision Companion `tradeoff` and `widen-options` for the option step. Never to estimate a price or a basket. Offline fallback: scripts/price_cascade.py and a markdown record.

## Quality bar
Script exit 0 or every finding listed as [GAP] or [CHECK]; a defer option, a one-market option and an every-market option present or listed; the Market Access lead's confirmation recorded; no sequence recommended; the decision line says who decided or "prepared for decision".
