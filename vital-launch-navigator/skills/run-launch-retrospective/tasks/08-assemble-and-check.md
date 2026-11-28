Input:     all sections
Atom:      compose-draft
Tool:      python3.13 scripts/prediction_error.py prediction-input.json
Template:  templates/retrospective-report.md
Output:    the retrospective report, the pattern records and the seed, with the final script result
Check:     script exit 0, or every finding listed as [GAP] in the report; each lesson has an owner; each pattern has a named steward decision; the report is blame-free; the open items list repeats every [GAP] and [CHECK]
Human:     the steward accepts the lessons by name
