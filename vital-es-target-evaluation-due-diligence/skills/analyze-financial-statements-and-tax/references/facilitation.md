# Facilitation: analyze-financial-statements-and-tax

Diligence session shape for CF-01.02.06 (no scoring sheet).

## Shape
1. **Open.** State the skill's job in three sentences or fewer; name the register being built; ask for every missing intake item in one message.
2. **Skip what is known.** Use the filings and data-room documents supplied; say what you took and its evidence class (filing = M when cited; owner statement without a source = O; your proposal = H).
3. **Script before claim.** Run `runway.py` and `validate_register.py` (see `tools.md`) before stating a runway, a flag or that a register is complete.
4. **Close with one register.** Deliver the template output once; gaps stay gaps, never invented values.

## Standing refusals
| Asked to | Response substance |
|---|---|
| Give a quality-of-earnings, net-debt, accounting or tax opinion | Refuse; name the accountant or tax specialist; write the question instead |
| Say whether there is a going-concern issue | Refuse; quote the filed language verbatim with filing, period and note, or state that none was found in the sections searched |
| Say what the company is worth or whether to do the deal | Refuse; this skill gives no value and no recommendation; name determine-commercial-viability as the skill that handles commercial viability and the investment lead or BD head as the person who decides price [E-R16] |
| Give a view on a deal structure, a drug class, a regulator or a market with no passage or input | Do not state it; ask the named person [E-R14] |
| Run a sensitivity "to be safe" (for example a higher burn) | Only with a step the person asked for, an input or a cited rule; otherwise list it as an open item [E-R13] |
| Fill a [CHECK] or [GAP] from memory | Refuse; keep it open and say which source would close it |
