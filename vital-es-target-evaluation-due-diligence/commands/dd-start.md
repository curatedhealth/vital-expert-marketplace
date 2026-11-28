---
command: /dd-start
args: [optional: what the user wants to do, in their words]
intake: none; it routes to the command or skill whose intake runs next
mission: any; it reads the capability map (skills/target-evaluation-due-diligence-capability-map/SKILL.md) first
---
# Start a diligence session (router)

Read the capability map first, then route.

| What the user wants | Next |
|---|---|
| A new engagement | `/dd-intake` (fills `templates/workstream-intake.md`) |
| One workstream | The matching skill F, A, B, C, D, E, G, R or H (the map's "Use when" column; phrase routing in `hooks/phrase-routing.json`) |
| The integrated report | `/dd-integrated-report` |
| A check of a draft before it is shared | `/dd-preflight-refuse` |
| What the plugin may claim about its own tests | README, sections Status and Known-answer status |
| Return results to the Ontology Navigator | `/dd-handoff-to-navigator` (teaching walk-throughs in `examples/on-dd-use-cases/`) |
| A joint use-case workflow | `templates/workflows/README.md` |

Standing context to carry into every route:
- Freedom-to-operate, tax and quality-of-earnings opinions, and GO, CONDITIONAL GO or NO-GO, are human only.
- ASC 205-40 going-concern rules and FC-* forecast defaults stay disabled.
- A conflict-of-interest disclosure is not a clearance.
- Run `scripts/preflight_refuse_scan.py` on any text before it leaves the buyer team.

Never: grade the plugin's own tests; state a readiness or pass claim; invent an exclusivity end date that the exclusivity register marks [CHECK].
