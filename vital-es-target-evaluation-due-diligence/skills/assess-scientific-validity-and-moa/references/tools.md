# Tools: assess-scientific-validity-and-moa

## Offline (required for scoring / checks)
| Tool | Path | Use for | Never for |
|---|---|---|---|
| `mechanism_check.py` | `scripts/mechanism_check.py` | Offline validation / computation for this skill | Live network; inventing missing inputs; human-only opinions |
| `validate_register.py` | `scripts/validate_register.py` | Offline validation / computation for this skill | Live network; inventing missing inputs; human-only opinions |

## Templates
- `templates/mechanism-register.md`
- `templates/register.schema.json` (machine-read register shape; the validator checks the same fields)

## Live connectors (optional)
See plugin [`connectors.md`](../../../connectors.md). Cite when used; label **not tool-checked** when skipped on claim-bearing outputs. Never treat connectors as substitutes for pack sources.

## Invocation rule
Offline first. Exit 0 = pass; 1 = hard rule error; soft issues → flags / [CHECK] / [GAP].
Unit tests: `cd scripts && PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (leaves no cache files in the plugin).
