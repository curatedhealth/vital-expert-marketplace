# Tools: assess-ip-portfolio-and-freedom-to-operate

## Offline (required for scoring / checks)
| Tool | Path | Use for | Never for |
|---|---|---|---|
| `exclusivity_dates.py` | `scripts/exclusivity_dates.py` | Dates per market: periods with base ends and additions, expiry (supplied or computed, C-R9), PTA and terminal disclaimer, PTE with 156(a) table, 60-day windows and alternatives (C-R4), SPC, effective dates, paragraph IV and BPCIA windows with statutory consequences | Live network; inventing missing inputs; human-only opinions |
| `validate_register.py` | `scripts/validate_register.py` | Checks register.json against `templates/exclusivity-register.schema.json`, the nine failure modes and the banned statements | Live network; inventing missing inputs; human-only opinions |
| `check_register_md.py` | `scripts/check_register_md.py` | Checks the markdown register for unsourced statements (C-ENG6): dates without their own rule, passage or input id; clocks, day counts and statute sections without an id; file names cited; "unknown"; status words without as_of_date; arithmetic on a [GAP] | Judging legal content; it is a form check |
| `exclusivity_clock_skeleton.py` | `scripts/exclusivity_clock_skeleton.py` | Prints the calendar slots for a US NCE asset with the disabled rules marked; no end date | Any computed date |

## Templates
- `templates/exclusivity-register.md`
- `templates/exclusivity-register.schema.json` (machine-read register.json)

## Live connectors (optional)
See plugin [`connectors.md`](../../../connectors.md). Cite when used; label **not tool-checked** when skipped on claim-bearing outputs. Never treat connectors as substitutes for pack sources.

### Orange Book / Purple Book reading rule (S22)
When a person or fetch reads FDA Orange Book or Purple Book pages: record URL + date read; treat rows as **listings and exclusivity postings** only (Orange Book VP-C-140 to VP-C-142; Purple Book VP-C-150, VP-C-151). The "ministerial" listing passage VP-C-142 is about the Orange Book and is never cited for the Purple Book (C-R13). Do **not** feed listing presence into any clearance, validity, or FTO field. Form FDA 3542 is a listing-process fact (VP-C-143), not a validity proof.

## Invocation rule
Offline first. Exit 0 = pass; 1 = hard rule error; soft issues → flags / [CHECK] / [GAP]. Written 8 November 2026 (ON kit-parity uplift).
