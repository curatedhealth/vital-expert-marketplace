# Governance

## Human gates (present options, sources and consequences; name who decides; stop)
Each gate has the id SKILL.md gives it; an output names a deciding role only as written here, with the gate id.

| Id | Gate | What is presented | Deciding role |
|---|---|---|---|
| B-GOV1 | Choice of the benchmark stratum | the strata that fit, with n per transition and any LOW_N flag [B-ENG1] | BD head or investment lead, advised by the development reviewer |
| B-GOV2 | Duration row for the central reference when the rate stratum reports no phase durations [B-R9] | that the stratum has no duration row (no interpolation, B-R12); the candidate rows with their totals as context only; that the central reference and the mid approval year stay blocked until a row is chosen; the headline cross-area spread [B-R9] | BD head or investment lead, advised by the development reviewer |
| B-GOV3 | Using a designation effect (B13) as a timeline adjustment | the designation context row, its 95% interval, the definition difference from the benchmark durations | BD head or investment lead, advised by the regulatory reviewer |
| B-GOV4 | Every adjustment (reason and bounds) | the adjustment, its reason, its register row or failure-mode reference, its bounds and their source, the sensitivity without it; a candidate without sourced bounds as an open item [B-R19] | BD head or investment lead (supplies or confirms the bounds) |
| B-GOV5 | The final probability and timeline number | the benchmark first, then the adjusted ranges and drivers | the named owner of the number (BD head or investment lead): value, owner and date recorded |
| B-GOV6 | Decision on bid, price, milestones or contingent terms | the implications by buyer mode, as options | BD head or investment lead |
| B-GOV7 | Release of the estimate outside the buyer team | the signed estimate | BD head or investment lead |

The timeline headline is not a gate: it is the cross-area spread with the stratum row as the central reference [B-R9].

## Review and release
B-GOV8: a named development or regulatory reviewer signs the estimate; the register reads UNSIGNED until reviewer name and date are present. The final number stays UNSIGNED until a named owner records it [B-GOV5]. Nothing from this skill goes outside the buyer team without a named human release [B-GOV7].

## Flags
- [CHECK]: a figure or rule not traced to a registered verbatim passage from a dated primary document
- [GAP]: a fact missing (for example the EU approval benchmark)
- UNSIGNED: no named owner for the final number
- ENGINEERING RULE: a script constant or design rule that rests on no external source; each has an id B-ENGn in SKILL.md, and an output cites that id, never the label alone or a file

## Conflicts of interest
B-GOV9: if a cited benchmark or analysis has industry-affiliated authors, the reference says so (the BIO benchmark is published by an industry association with commercial data providers; the Wong analysis authors are academics at a university laboratory).

## Confidentiality
B-GOV10: data-room material and the buyer's valuation stay inside the buyer's environment.
