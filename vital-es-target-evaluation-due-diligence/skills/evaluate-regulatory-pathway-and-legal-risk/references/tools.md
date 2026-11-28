# Tools: evaluate-regulatory-pathway-and-legal-risk

## Offline (required for scoring and checks)
| Tool | Path | Use for | Never for |
|---|---|---|---|
| `validate_pathway.py` | `scripts/validate_pathway.py` | Validates the map and register against `references/rules/pathway-rules.json` and `templates/pathway.schema.json` | Live network; inventing missing inputs; human-only opinions |

## Templates
- `templates/pathway-and-risk.md` (with the machine shape `templates/pathway.schema.json`)
- `templates/inspection-enforcement-red-flags.md` (worksheet for task 05)

## Live connectors (optional)
See plugin [`connectors.md`](../../../connectors.md). Cite when used; label **not tool-checked** when skipped on claim-bearing outputs. A connector never replaces a registered source.

## Invocation rule
Offline first. Exit 0 = pass; 1 = hard rule error; soft issues become flags, [CHECK] or [GAP].
