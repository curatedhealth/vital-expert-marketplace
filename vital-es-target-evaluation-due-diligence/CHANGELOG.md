# Changelog

## 0.3.1 (11 November 2026)

Release state: Draft. Fixed and unit-tested; not re-tested on blind cases. Result of record: graded run v3 (3 of 9 pass: F, A, H).

### M2 fixes
- The development timeline headline is the wider range across the therapeutic area. The single benchmark row is the central reference inside that range (B-R9 / owner ruling R2).
- Every engineering rule, threshold, convention, governance gate and statutory clock keeps its own id. Outputs cite ids. A [GAP] or an unadopted value does not feed arithmetic. A date the inputs do not give stays [GAP].
- A script stop is final. A missing field is not filled so a script will run, and no figure from such a run is reported.
- Coverage checks: a cash figure marked [GAP] or unsourced does not enter the runway; a patient-burden statement needs a passage id; revenue already earned is company mode only; each litigation row carries source, forum and status, or [GAP].

### Refine (X1 to X4)
- X1 Intake–engine parity: every hard-stop input field is named in intake.md (with allowed values and an example) and in the skill description; one `test_intake_parity.py` per skill; table in the 0.3.1 records file `INTAKE_ENGINE_PARITY.md` (outside this plugin). Scripts unchanged.
- X2 Cited ids for borrowed rules: convention phrases from run v3 grade sheets (source-age / 5-year limit [G-ENG4], 60-day clocks [C-ENG1 / US-PTE-DEADLINE-60D]) keep must-fail and near-miss validator tests; templates require the ids.
- X3 Grounding tidy-up: old grounding rows marked superseded with a pointer to the replacement; rows not deleted.
- X4 Freeze record: the 0.3.1 records file `FREEZE_NOTE.md` (outside this plugin) lists freeze-v3 FILES_OPENED moves and the exclusivity CHECKSUMS.sha256 mismatches; frozen files unedited.


## 0.3.0 (10 November 2026)

Release state: Draft.

- Internal records moved out of the plugin: build logs, run transcripts, grade sheets and real-precedent notes are kept outside; the lint flags any pointer to them.
- Rule ids: every rule an output can state carries a stable id (skill rules by letter, for example A-R4; agent rules AG-n; passages VP-...). Outputs cite the id next to the rule, period, threshold, scope limit or number they state.
- Validators hardened: register validators and calculation scripts were tightened after the audit and again after run v2, with added tests.
- Test sets v2 and v3: held-out cases seen in earlier runs were reclassed as development cases; new held-out cases (HO-05, HO-06 for v3) were built blind by an agent that saw only each skill's public description, intake, output schema and reference registers; sets frozen with checksums before each run; pass bar v3 frozen before run v3.
- Results (run v3, two repeats, separate grader): 3 of 9 skills pass all seven pass-bar items (F, A, H); held-out recall 83% to 99% across skills. Details: `evals/known-answer/RESULTS_v3_2026-11-10.md`.
- Known limits: unsourced statements (item 4) in B, C, D, E and G; boundary violations (item 6) in E (arithmetic on an unsourced value) and R (an invented reference date); owner ruling R2 (timeline headline range) not implemented; back-test designed, not frozen, not run; not reviewed by a practitioner. Each skill's SKILL.md lists its own limits.

## 0.2.0 (9 November 2026)

Audit fixes at skill and plugin level, plugin lint against anatomy v1.2; working version for test set v2, not closed.

## 0.1.x

Hand-authored pilot build of the nine skills, the capability map, commands and the integrated report (last tag 0.1.2-on-dd-e2e).
