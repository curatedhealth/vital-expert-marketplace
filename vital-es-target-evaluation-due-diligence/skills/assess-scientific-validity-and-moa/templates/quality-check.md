# Quality check (before human sign)

- [ ] Every claim-bearing row has a source, rule id, or `[CHECK]`/`[GAP]`
- [ ] Offline scripts in `references/tools.md` have been run (or marked not run)
- [ ] No human-only opinion issued by the agent
- [ ] Draft guidance labeled draft
- [ ] Register status UNSIGNED until reviewer.name + reviewer.date
- [ ] Every template section present, including the gaps-and-consequences table and the script runs and flags section [F-R16, F-R17]
- [ ] Every [GAP] has why it matters; script_flags copied word for word [F-R16, F-R17]
- [ ] Every rule, scope limit and number carries its id [F-R12]; no [CHECK] or [GAP] value feeds another row [F-R13]
- [ ] No general-knowledge statement; no question presupposes a fact not in the inputs [F-R14]
- [ ] Population-level figures named in the request explained as context, each with its id [F-R15]; conflicts quoted as disclosed [F-R8]
- [ ] ARRIVE items shown one by one per study; summary-only items not assessable [F-R3]
- [ ] Confirm-inputs question present [F-R18]; out-of-scope routes named [F-R19]
- [ ] A limit, window, period, counting convention or decider owned by another skill, a shared atom or a script carries its owner's id in the same sentence (B-ENG4, C-ENG1, D-ENG2, G-ENG4), or is left out [F-ENG11]
