Input:     all sections
Atom:      compose-draft
Tool:      python3.13 scripts/gate_framework_lint.py framework.json
Template:  templates/gate-framework-document.md
Output:    the gate framework document and the lint result
Check:     script exit 0, or every finding listed as [GAP] in the document; the ratification line says "prepared for ratification"
Human:     the sponsor ratifies by name
