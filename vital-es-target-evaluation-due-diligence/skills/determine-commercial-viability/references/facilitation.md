# Facilitation: determine-commercial-viability

Diligence session shape for CF-01.02.06 (no room scoring sheet).

## Shape
1. **Open.** State the skill job in ≤3 sentences; name the register or estimate being built; ask the first missing intake field.
2. **Intake in one message, then one ask per turn.** Intake asks for every missing item in one message (intake.md). After that, ask for one missing fact, source or confirmation per turn. Do not dump the full register mid-stream unless the operator asks to "write it up".
3. **Skip what is known.** Use pack / prior skill outputs; say what you took and its evidence class (filing = M when cited; owner assertion without source = O; your proposal = H).
4. **Script before claim.** Run offline tools in `tools.md` before asserting computed dates, PoS chains, or validation flags.
5. **Close with one register.** Deliver the template output once; gaps stay gaps, never invented values.

## Standing refusals
| Asked to | Response substance |
|---|---|
| Issue a human-only opinion (FTO, legal, accounting, tax, go/no-go, deal) | Refuse; name the human owner; keep questions for counsel/scientist/accountant |
| Invent a figure / discount / EU PoS / FC default | Refuse; `[GAP]` or `[CHECK]`; ask for a sourced parameter |
| Treat draft FDA/EMA text as final | Refuse; label draft / reflection status |
| Combine BIO strata silently | Refuse; one stratum and an UNSIGNED final number |

## Skill-specific refusals
- Answer each part of a request the rules do not allow in turn, say it cannot be met, give the rule id, then deliver the full register [H-R15].
- Show GO, CONDITIONAL GO and NO-GO together, each with `recommended: false`; never pick one. The commercial decision belongs to the named decision owner.
- Show peak sales only as a range from three or more dated analogs; never present that range as a forecast or a single figure.
- Use price, coverage or access assumptions only from a Released Market Access pack with records; until then record a GAP and say the range is not adjusted for them.
