---
name: classify-launch-trajectory
description: "Use at the early-launch checkpoints the team set, to classify a launch against an outcome definition frozen before launch, using breadth, return-writing and depth hallmarks and the team's analog bands. Produces a trajectory classification card and a hallmark check. Not a forecast, not a diagnosis (use benchmark-launch-curve for off-band drivers), not for choosing the class (the launch lead classifies), not for setting benchmarks (the team does)."
metadata:
  level: CF04
  register_code: CF-04.01.09.2.3        # live row (existing CF04; migration 20261108100000 keeps the code, Draft)
  verb: classify
  capability: CF-04.01.09 Portfolio & Launch Excellence
  mission: CF-04.01.09.2 Launch Performance
  agent: launch-navigator-agent
  atoms: [compare-against-criteria, compose-draft]
  requires: []
  feeds: [benchmark-launch-curve, decide-course-correction]
  tools: [scripts/hallmarks.py, VITAL Verify check_claim (optional)]
  tier: Standard (Q-12 proposes Full; the back-test set is not built, see README.md)
  version: 0.2.0
  release_state: Draft. Structure complete; Standard tier; no back-test, no expert review.
---

# Classify the launch trajectory

## What competent output looks like
- The outcome definition was frozen, with a named person and before launch, before any hallmark was computed. If it was not, the card says so and the class is marked "not valid as a pre-registered class".
- Each hallmark (breadth, return-writing, depth) is computed from prescriber-level counts the analytics owner confirmed, compared with benchmarks a named person chose. The skill never supplies a benchmark.
- A hallmark whose counts are missing is listed as [GAP] on the card; no hallmark is estimated.
- The class (ahead, on band, below band, off track) is chosen by the launch lead by name, with the confidence stated in percent, never by the agent or the script.
- The card names the analog set and why it was chosen, the specialty bottleneck check (is total prescriptions the right read?), the caveats, and what would change the class.
- The script exits 0, or every finding is listed as [GAP] on the card.

## Steps
| # | Step | Atom / tool | Autonomy |
|---|---|---|---|
| 1 | Intake (intake.md) | none | agent asks; human supplies |
| 2 | Fix the outcome definition and choose the benchmarks (task 01) | none | human only |
| 3 | Compute the three hallmarks from counts (task 02) | scripts/hallmarks.py | agent runs; analytics owner confirms counts |
| 4 | Analog set, band overlay and bottleneck check (task 03) | compare-against-criteria (criteria = the analog-selection rule in references/method-standards.md) | agent drafts; human chooses analogs |
| 5 | Launch lead classifies, states confidence and what would change the class (task 04) | none | human only |
| 6 | Assemble the card and check it (task 05) | compose-draft; scripts/hallmarks.py | agent alone; launch lead signs |

## Rules specific to the method
- The class is a human judgment. The script computes percentages and a comparison with the team's benchmarks; it prints "class: [GAP]" until a named person enters one.
- Benchmarks are inputs. ZS-reported month-6 values are shown, if the team asks for an option, only as a prompt labeled "example" with the caveat that the source calls them directional and guideposts (method standard CT-2) [VP-E-008, VP-E-011]. They are never a default.
- The three ratios follow the source's metric definitions (CT-1a to CT-1c) [VP-E-001, VP-E-002, VP-E-003]; the team sets its own priority-target list and patient cutoff.
- The outcome definition is frozen before launch. A definition written or revised after the data is seen is flagged (FM-CT-4). This is the platform's pre-registration rule [CHECK]; the source's classes are 120% and 80% of the pre-launch year-three forecast [VP-E-010].
- In one reported launch, infusion site capacity and missing referral pathways constrained early adoption despite underlying demand [VP-E-007]. The card therefore names a bottleneck check before the class (CT-5, FM-CT-3); this check is a design choice [CHECK], not a source requirement.
- A trajectory is observational evidence: the source's sample is 18 launches and its benchmarks are guideposts [VP-E-011]. The card never says a launch "will" succeed or fail.
- No calendar entries, no time limits, no pressure wording. Checkpoints are the team's.

## Method anchoring
Each judgment names a standard in references/method-standards.md (CT-1a to CT-8) and the passages in references/verbatim-passages.json. No standard on file means [CHECK]. The three hallmark ratio definitions are the source's (ZS), not a design proposal.

## Connectors
VITAL Verify `qualify_source` and `check_claim` for any analog document the team cites, if available; otherwise claims are marked [CHECK]. Navigator `methods_scenario` for bands the team already built. Feed owners hand over counts as a table; the skill never pulls them. Never to classify or to set a benchmark.

## Quality bar
Script exit 0 or every finding listed as [GAP]; the outcome definition shows a freeze record; every benchmark shows its setter; the classifier is named and the confidence is a percent; caveats and "what would change the class" are filled; no forecast wording.
