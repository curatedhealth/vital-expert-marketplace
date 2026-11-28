# Tools: determine-commercial-viability

## Offline (required for scoring / checks)
| Tool | Path | Use for | Never for |
|---|---|---|---|
| `analog_range.py` | `scripts/analog_range.py` | Offline validation / computation for this skill | Live network; inventing missing inputs; human-only opinions |
| `option_set.py` | `scripts/option_set.py` | Offline validation / computation for this skill | Live network; inventing missing inputs; human-only opinions |
| `validate_register.py` | `scripts/validate_register.py` | Offline validation / computation for this skill | Live network; inventing missing inputs; human-only opinions |

## Templates
- `templates/viability-register.md` (the written register)
- `templates/viability-register.schema.json` (the machine-read register; `validate_register.py` checks it first, E_SCHEMA)

## Live connectors (optional)
See plugin [`connectors.md`](../../../connectors.md). Cite when used; label **not tool-checked** when skipped on claim-bearing outputs. Never treat connectors as substitutes for pack sources.

## Invocation rule
Offline first. Exit 0 = pass; 1 = hard rule error; soft issues → flags / [CHECK] / [GAP]. 
