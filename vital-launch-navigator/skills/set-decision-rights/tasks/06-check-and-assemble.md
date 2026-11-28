Input:     the completed matrix; the sponsor's name
Atom:      compose-draft
Tool:      python3.13 scripts/rights_matrix_check.py rights.json
Template:  templates/decision-rights-document.md
Output:    the decision-rights document and the check result
Check:     script exit 0, or every finding listed as [GAP] in the document; the ratification line says "prepared for ratification"
Human:     the sponsor ratifies by name
