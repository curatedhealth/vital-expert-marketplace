# Quality check (before human sign)

- [ ] Every claim-bearing row has a source, rule id, or `[CHECK]`/`[GAP]`
- [ ] Offline scripts in `references/tools.md` have been run (or marked not run)
- [ ] No human-only opinion issued by the agent
- [ ] Draft guidance labeled draft
- [ ] Register status UNSIGNED until reviewer.name + reviewer.date
- [ ] Every rule, period, threshold, scope limit and number carries an id (E-R, rule, VP-E, AG, script field or input) [E-R11]
- [ ] No [CHECK] or [GAP] value used to compute, bound or describe another figure or date; undated items left out and listed [E-R12]
- [ ] No sensitivity row without a sourced step [E-R13]; no general-knowledge statement [E-R14]
- [ ] Every question names its person; no "to be named" for a role that has a name [E-R15]
- [ ] Value and price routed to determine-commercial-viability and the BD head or investment lead [E-R16]
- [ ] Each scenario shows months against the 12-month horizon and the short-term or long-term period [E-R17]
- [ ] Seller figures not found in filings are [CHECK] with filing, period and page requested [E-R18]
- [ ] Redacted terms carry the three-part note [E-R19]; overhang total and % of outstanding stated [E-R20]
- [ ] Script flags copied word for word [E-R21]; derived differences show their arithmetic [E-R22]
- [ ] A limit, window, period, counting convention or decider owned by another skill, a shared atom or a script carries its owner's id in the same sentence (E-ENG2, D-ENG2, C-ENG1, G-ENG4, E-GOVn), or is left out [E-ENG11]
