# Quality check (before human sign)

- [ ] Every claim-bearing row has a source, rule id, or `[CHECK]`/`[GAP]`
- [ ] Offline scripts in `references/tools.md` have been run (or marked not run)
- [ ] No human-only opinion issued by the agent
- [ ] Draft guidance labeled draft
- [ ] Register status UNSIGNED until reviewer.name + reviewer.date
- [ ] Every rule, number and scope limit carries an id (R-Rn, FC-..., VP-..., AG-n or input field) [R-R14]
- [ ] No [CHECK] or [GAP] value feeds another figure [R-R15]; no invented sensitivity step [R-R16]
- [ ] No general-knowledge statement [R-R17]; ranks and consequences read from this run [R-R18]; nothing about a country or input outside this run [R-R19]
- [ ] Calculator flags carried as written [R-R20]; no likelihood on a range [R-R21]; supplied values not overridden [R-R22]
- [ ] Reference date from the inputs or labelled [R-R23]; valuation routed to the future deal valuation capability only [R-R24]; year-by-year table and erosion comparison shown [R-R25]
- [ ] Reference date from this request's inputs, or [GAP] with the run date named; never carried from another request [R-R23, R-ENG9]
- [ ] Options: effort and risk "[GAP] not assessed" or carrying an id; no bare low, medium, high or none [R-R27]; every decider with its R-GOVn id [R-R30]
- [ ] Unadjusted post-exclusivity revenue said to be possibly overstated [R-R26]; seller or consensus value printed as supplied [R-R28]; Market Access row states supplied or not and the pack state [R-R7, R-ENG8]
- [ ] No file of this skill cited as a source; conventions cited as R-ENGn [R-R29]
- [ ] A limit, window, period, counting convention or decider owned by another skill, a shared atom or a script carries its owner's id in the same sentence (G-ENG4, B-ENG4, C-ENG1, D-ENG2, R-GOVn), or is left out [R-ENG13]
