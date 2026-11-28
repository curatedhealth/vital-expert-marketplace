---
command: /dd-intake
args: [asset or company, buyer_mode (bd|investor), unit (asset|company), markets (US|EU|both), documents provided]
intake: templates/workstream-intake.md, then the intake.md of each skill the deal lead names
mission: the capability map decides; the intake names which missions run
---
# Diligence intake (short session)

Use when the owner wants a structured start on an asset or company before opening each skill.

1. Read the capability map (skills/target-evaluation-due-diligence-capability-map/SKILL.md). Refuse an investment verdict, an approval or a self-graded pass; route those to the named people.
2. Ask for every missing argument in one message. Do not start on an assumption.
3. Fill `templates/workstream-intake.md` (five questions and the workstream order F, A, B, C, D, E, G, R, H, then the report).
4. Fill `templates/worksheet.md`; start `templates/red-flag-register.md` and `templates/hitl-raci.md`.
5. Apply the gap rules (skills/target-evaluation-due-diligence-capability-map/references/gap-rules.md): a missing fact is `[GAP]`, never a silent assumption.
6. Run only the workstreams the deal lead names; each closes with its own quality check and `python3 tools/stamp_check_line.py`.
7. Assemble with `/dd-integrated-report` (every option `recommended=false`); the deal lead confirms each proposed status.
8. Before anything is shared: `python3 scripts/preflight_refuse_scan.py <draft>`.

Outputs: the intake and worksheet (UNSIGNED); the red-flag register (rows may be empty); the roles table with names; a gap list started (`templates/gap-list.md`).

Never: choose GO, CONDITIONAL GO or NO-GO or advise signing; give a freedom-to-operate, tax or quality-of-earnings opinion; enable a disabled rule set (ASC 205-40, FC-*); state a conflict-of-interest clearance.
