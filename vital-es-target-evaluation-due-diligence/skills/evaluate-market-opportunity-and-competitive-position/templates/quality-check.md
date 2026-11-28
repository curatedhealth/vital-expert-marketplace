# Quality check (before human sign)

- [ ] Every claim-bearing row has a source, rule id, or `[CHECK]`/`[GAP]`
- [ ] Offline scripts in `references/tools.md` have been run (or marked not run)
- [ ] No human-only opinion issued by the agent
- [ ] Draft guidance labeled draft
- [ ] Register status UNSIGNED until reviewer.name + reviewer.date [G-GOV6]
- [ ] No file name used as a citation (governance.md, intake.md, SKILL.md); every age and limit carries [G-ENG4] and its input field; every owner carries its G-GOV id [G-R8]
- [ ] A limit, age, window, clock or counting convention owned by another skill, a shared atom or a script (for example "within the 5-year limit", "the 60-day windows", "days divided by 30.4375", "calendar months") carries the owner's id or input field in the same sentence, or is left out [G-ENG11]
- [ ] Conflicting population figures listed apart, never a candidate [G-R13]; set-aside entries named with the reason only [G-R9]
- [ ] Every gap has a question and at least one option [G-R14]; reference date from the inputs, never the run date [G-ENG9]
- [ ] Every rule, threshold, scope limit or number carries its id (G-Rn, AG-n, VP-G-..., or input field) [G-R8]
- [ ] No [CHECK] or [GAP] value used in any computation or description [G-R9]; no midpoint or invented sensitivity [G-R10]
- [ ] No general-knowledge statement (coding, drug class, regulator habits) [G-R11]
- [ ] Registry flags state 31% (VP-G-052) and 16.2% (VP-G-050) [G-R12]; reporting expectations framed as by analogy, no standard exists [G-R6]
