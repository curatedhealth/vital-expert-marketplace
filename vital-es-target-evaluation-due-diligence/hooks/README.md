# Hooks

Two layers with different jobs. Keep them separate.

| File | Host | Job |
|---|---|---|
| `hooks.json` | Agent Skills hosts | Phrase routing: a phrase opens a skill; a refusal phrase stops the request |
| `claude-code-hooks.json` | Claude Code (optional) | Lifecycle: on Stop, run `scripts/preflight_refuse_scan.py --hook`, which reads `transcript_path` from the hook JSON and scans the assistant text of the last turn |

Rules that must hold every time belong in a hook or a script, not only in instructions. A hook does not replace the named reviewer.

## Routing table (`hooks.json`)

| Hook id | Route |
|---|---|
| `H-dd-intake`, `H-dd-report`, `H-dd-return-on` | Capability map (intake, integrated report, return packet to the Ontology Navigator) |
| `H-dd-science` to `H-dd-viability` | Skills F, A, B, C, D, E, G, R, H |
| `H-dd-refuse` | Stop: deal approval, freedom-to-operate opinion or clearance, enabling a disabled rule set, a readiness or self-graded pass claim, investment clearance |

## What the scan refuses

`scripts/preflight_refuse_scan.py` (tests: `scripts/test_preflight_refuse_scan.py`) flags:
- a recommendation or decision (GO, CONDITIONAL GO, NO-GO, acquire, sign, proceed, bid) or a viability verdict;
- a freedom-to-operate, legal, validity, tax or accounting opinion or clearance;
- a claim that ASC 205-40 or FC-* rules are enabled;
- a readiness or self-graded pass claim, or a conflict-of-interest clearance;
- a [CHECK] or [GAP] that has been filled in.

Negated uses pass ("the plugin does not recommend GO"). The scan matches wording; it does not judge meaning, so a clean scan is not a review.

## Stop hook behavior

Exit 2 shows the hits to the model so it rewrites the answer. When the hook JSON says `stop_hook_active` is true, the scan still reports but exits 0, so the session cannot loop. A missing `transcript_path` is reported as an error (exit 1) and nothing is scanned.
