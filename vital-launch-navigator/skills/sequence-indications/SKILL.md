---
name: sequence-indications
description: "Use when a portfolio team must order several possible indications for one asset by value, evidence readiness, cannibalization and rule exposure. Produces an indication table, candidate sequences compared on cannibalization-adjusted value at low, base and high with both ordering doctrines shown, a rule-date table and a decision slot. Not the valuation (finance), not the regulatory pathway (Regulatory), not label drafting, and not a choice of order (the portfolio lead decides)."
metadata:
  level: CF04
  register_code: CF-04.01.09.3.2        # existing CF04, Portfolio Optimization
  verb: sequence
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.3 Portfolio Optimization
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [build-wave-plan, run-gate-review, record-launch-decision]
  tools: [scripts/indication_sequence_compare.py, Verify check_claim (optional), Navigator methods_mcda_rank (optional)]
  version: 0.2.0
  release_state: Draft. Structure complete; known-answer set is fictional; no expert review.
---

# Sequence indications

## What competent output looks like
- The long-list is the team's. Every indication carries a low, base and high value that the finance owner set, with the named setter. The skill never estimates a value.
- Cannibalization is pairwise and entered by finance (LEX is the only source for the method [VP-L-003], so it is [CHECK]): for each earlier-then-later pair that appears in any candidate sequence, one coefficient with its setter. The way coefficients combine for a later indication with several earlier ones is chosen by the team and recorded. The skill supplies neither a coefficient nor a combining rule.
- Candidate sequences are the team's, labeled by the ordering doctrine each follows. Both doctrines appear: one that opens broad and one that opens narrow, as the team defines them (no house view; open question Q-10). If only one is shown, the output lists the other as [GAP].
- The skill ranks sequences on the team's numbers at each band, shows where the rank changes between bands and where sequences tie, and recommends none.
- Evidence readiness, orphan status, rule exposure and the competitive window are scored by named people on the scale and criteria the team sets. The skill sets no scale and scores nothing.
- Each rule the team cites (for example a price-negotiation clock or a joint-assessment scope) has a source and an effective date the team supplies and Verify checked, or is marked [CHECK] in the rule-date table. The skill never states a rule date from memory.
- The portfolio lead has decided, or the line reads "prepared for decision".
- No value, coefficient, scale, rule date or sequence comes from LEX or TYK2 examples.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Team lists the indications (task 01) | none | human only |
| 3 | Draft the score table of dimensions; named people score it (task 02) | compare-against-criteria (criteria = the dimension definitions the team sets; states = scored / unscored) | agent drafts; human reviews |
| 4 | Finance enters values, cannibalization coefficients and the combining rule; the team lists candidate sequences with doctrine labels (task 03) | none | human only |
| 5 | Compare sequences (task 04) | scripts/indication_sequence_compare.py | agent alone |
| 6 | Rule-date table, lead-indication logic, decision slot (task 05) | compose-draft | agent drafts; human decides |
| 7 | Panel gate before the order is committed (run-gate-review, portfolio profile) | none | human only |

## Rules specific to the method
- The script refuses to run (exit 2) without finance values at three bands for every indication, a named setter for each, a coefficient for every earlier-later pair that occurs in a sequence, a named setter for the coefficients, and a team-chosen combining rule. It supplies no default coefficient and no default combining rule.
- Ranking is arithmetic on the team's numbers. It is not a recommendation. A request to name the first launch is answered with the table, both doctrines and the decision slot, and the portfolio lead is named as decider.
- A secondary indication launched before the primary has a formulary position is a failure the team watches for (FM-I6). LEX is the only source [VP-L-005]; [CHECK]. The skill asks which maturity milestones of the primary gate a secondary and records the team's answer; it sets none.
- LEX contains two opposite doctrines on order: a narrow-first warning [VP-L-001] and a broad-first platform view [VP-L-002] (conflict C-LEX-25). Neither is a default here; no external source settles it, so any rule between them is [CHECK].
- Rule exposure is shown as flags and a rule-date table. The skill does not estimate a company's exposure; finance supplies it.

## Method anchoring
Each judgment names a standard in references/method-standards.md (IS-1 to IS-14). No standard on file means [CHECK]. The dimension list is the design package's assembly and is [CHECK] (IS-1). Rule statements were read in secondary originals only (IS-8 to IS-12), not in statute or agency text, so each rule the team cites still needs its own source and effective date; the orphan carve-out source gives no effective date [VP-E-001].

## Connectors
Verify `check_claim` for each rule cited, against its quoted passage. Navigator `methods_mcda_rank` for weighted scoring of dimensions only when the team has set the weights. Market Access and finance outputs arrive by file. Never to produce a valuation, a coefficient or a rule date. Offline fallback: the script and a markdown record; rule statements marked [CHECK].

## Quality bar
Script exit 0 or every finding listed as [GAP]; both doctrines present or the missing one listed; rule-date table complete or marked [CHECK]; the decision line says who decided or "prepared for decision".
