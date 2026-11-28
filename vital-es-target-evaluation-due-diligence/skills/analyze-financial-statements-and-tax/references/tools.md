# Tools: analyze-financial-statements-and-tax

## Offline (required for scoring and checks)
| Tool | Path | Use for | Never for |
|---|---|---|---|
| `runway.py` | `scripts/runway.py` | Runway scenarios, months from the filing date, covenant deduction, dilution and overhang arithmetic, tax flags; input shape `templates/runway-input.schema.json` | Live network; inventing missing inputs; human-only opinions |
| `validate_register.py` | `scripts/validate_register.py` | Validates the register against `templates/register.schema.json` and the skill's rules | Live network; inventing missing inputs; human-only opinions |

## Templates
- `templates/financial-register.md` (with the machine shape `templates/register.schema.json`)

## Live connectors (optional)
See plugin [`connectors.md`](../../../connectors.md). Cite when used; label **not tool-checked** when skipped on claim-bearing outputs. A connector never replaces a registered source.

## Invocation rule
Offline first. Exit 0 = pass; 1 = hard rule error; soft issues become flags, [CHECK] or [GAP].
