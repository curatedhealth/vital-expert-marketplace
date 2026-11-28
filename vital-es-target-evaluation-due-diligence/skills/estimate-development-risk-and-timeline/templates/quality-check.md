# Quality check (before human sign)

- [ ] Every claim-bearing row has a source, rule id, or `[CHECK]`/`[GAP]`
- [ ] Offline scripts in `references/tools.md` have been run (or marked not run)
- [ ] No human-only opinion issued by the agent
- [ ] Draft guidance labeled draft
- [ ] Register status UNSIGNED until reviewer.name + reviewer.date
- [ ] No invented PoS, HC discount, or multi-stratum multiply; BIO/Wong/Schuhmacher never averaged
- [ ] US PDUFA figures (B10) and EU EMA averages (B11) stay in separate keys — never merged
- [ ] SPIRIT (B12) used only as protocol-completeness / timeline narrative — never a PoS stratum
- [ ] Every rule, period, threshold, scope limit or number carries its id ([B-Rn], [B-ENGn], [B-GOVn], VP-B-..., AG-n, input field) (B-R23); no file name or bare ENGINEERING RULE label as a citation
- [ ] Timeline headline is the cross-area spread; the stratum row is the central reference inside it (B-R9)
- [ ] Drivers come only from the sensitivity rows (B-R4); no effect stated for a candidate or [GAP] value (B-R18); dates only from inputs (B-ENG11)
- [ ] Every adjustment's bounds come from an input or a cited rule; candidates without one are open items (B-R19); no [CHECK] or [GAP] value feeds a figure (B-R18)
- [ ] Central reference: the stratum's own row, or the owner's named choice; otherwise it is blocked (B-R9, B-GOV2)
- [ ] No statement about a drug class, regulator, market or the benchmark population without a passage or input (B-R20); only passage ids this skill registers or names (B-R21)
- [ ] Peak sales, revenue and price, deal value routed by name (B-R7)
- [ ] EU approval probability still marked `[GAP]` unless a sourced stratum with matching denominator is cited
- [ ] A limit, window, period, counting convention or decider owned by another skill, a shared atom or a script carries its owner's id in the same sentence (B-ENG4, E-ENG2, C-ENG1, D-ENG2, B-GOVn), or is left out [B-ENG14]
