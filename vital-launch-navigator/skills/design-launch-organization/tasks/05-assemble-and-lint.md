Input:     all sections
Atom:      compose-draft
Tool:      python3.13 scripts/charter_lint.py charter.json
Template:  templates/launch-organization-charter.md; templates/charter-input.json
Output:    the launch organization charter and the lint result
Check:     script exit 0, or every finding listed as [GAP] in the charter; exit 2 means the script refused (no sponsor, no team-set required-function list with a setter, or an excluded topic) and the run stops; the ratification line says "prepared for ratification"
Human:     the sponsor ratifies by name
