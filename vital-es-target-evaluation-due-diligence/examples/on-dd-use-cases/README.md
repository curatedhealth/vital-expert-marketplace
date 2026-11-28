# Ontology Navigator and diligence: joint use-case examples

Teaching packs only (evidence class H: fictional targets, fictional figures). Never copy a figure from these packs into a live committee pack.
They pair with the Ontology Navigator's outbound hand-off and with this plugin's `templates/handoff-to-navigator-return-packet.md` (inbound).

These walk-throughs show the order of steps and the shape of the return packet. They are not tests: no end-to-end run of them is claimed as passed, and none of them is evidence that the plugin works.

## Series

| Example | Workflow | Entry | Depth |
|---|---|---|---|
| `UC02-asset-acquisition-aurora-x/` | `templates/workflows/WF-UC02-asset-acquisition.md` | Top-down | Full step walk with excerpts |
| `UC02-company-roll-up/` | `templates/workflows/WF-UC02-company-mna.md` | Top-down | Route, intake, return |
| `UC02-in-license/` | `templates/workflows/WF-UC02-in-license.md` | Top-down | Route, emphasis, return |
| `UC02-partner-option/` | `templates/workflows/WF-UC02-partner-option.md` | Top-down | Route, emphasis, return |
| `bridge-UC06-portfolio-keep-kill/` | `templates/workflows/WF-bridge-UC06-portfolio-keep-kill.md` | Middle-out | Scoped diligence bridge |
| `bridge-UC08-evidence-access/` | `templates/workflows/WF-bridge-UC08-evidence-access.md` | Bottom-up | Clinical and regulatory bridge |

See also `../fictional-asset-diligence/` (diligence only, without the return to the Navigator).

## How to walk through one

1. In the Ontology Navigator, follow the outbound hand-off (the Navigator never values the asset).
2. In this plugin, run `/dd-start`, then the matching example steps.
3. Fill the return packet, then return to the Navigator (handoff-verify, compare-options, close).
4. Run `python3 scripts/preflight_refuse_scan.py <draft>` before sharing any text.

## Limits

The agent never chooses an option; every option is `recommended=false`. ASC 205-40 going-concern rules and FC-* forecast defaults stay disabled. The F → A → B back-test is not frozen and not run.
