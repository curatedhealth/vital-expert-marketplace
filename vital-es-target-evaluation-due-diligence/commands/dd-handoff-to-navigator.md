---
command: /dd-handoff-to-navigator
args: [engagement name, mode (asset|company), as_of date, path to the integrated report or to the scoped registers, deal lead]
intake: templates/on-dd-session-contract.md (the joint session contract must exist)
mission: closing step; returns the diligence results to the Ontology Navigator decision record (CF-01.06.01)
---
# Return results to the Ontology Navigator

Use when diligence registers (full or scoped) exist and the deal lead wants the Ontology Navigator to compare options and close the decision record. Default use case: asset acquisition (UC02); also the portfolio (UC06) and evidence-access (UC08) bridges.

1. Confirm the session contract (`templates/on-dd-session-contract.md`).
2. Fill `templates/handoff-to-navigator-return-packet.md`: graded claims, gaps, conflicts, and the options, each `recommended=false`.
3. Attach the integrated report pointer and `templates/gap-list.md`.
4. Run `python3 scripts/preflight_refuse_scan.py <packet>` on the packet text.
5. Stamp: `python3 tools/stamp_check_line.py --skill handoff-to-navigator --mode assemble`.
6. Name the Navigator's next steps: handoff-verify, then compare-options (people score), then the board pack, then close-the-decision.

Never: value the asset or compute a risk-adjusted value in the packet; advise signing; state a readiness or pass claim; copy teaching examples from `examples/on-dd-use-cases/` into a live packet.

Teaching walk-throughs: `examples/on-dd-use-cases/README.md`; workflow step lists: `templates/workflows/`.
