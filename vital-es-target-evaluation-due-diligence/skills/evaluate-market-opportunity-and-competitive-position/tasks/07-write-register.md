Input:    all rows and the screen
Atom:     compose-draft
Tool:     python3 scripts/validate_register.py register.json (fixture: evals/fixtures/good-register-v2.json); templates/market-register.md
Template: templates/market-register.md
Output:   the written register with the answer in three lines (including what would change the picture), options to close each gap (effort, risk, who decides, none recommended), the decisions needed and their owner, the access-inputs GAP, failure-mode references as CF-01.02.06.2.1:<path>, and the hand-off to determine-commercial-viability
Check:    validator exit 0 (schema templates/market-register.schema.json, then the rules, including E_CHECK_FED, E_MIDPOINT, E_SCOPE, E_RULE_ID, E_FILE_CITE, E_LIMIT_ID, E_REF_DATE, and for schema_version 3 E_OPTIONS and E_PIPE_STATUS); every rule, threshold, scope limit and number carries its id [G-R8]; the route line of G-R4 is stated as written; status UNSIGNED until a named reviewer signs [G-GOV6]; ids cited, never file names [G-R8]; no sales, revenue, price, cost-of-treatment, share or access figure in any currency. Rule: nothing in the register reads as a sales forecast
Human:    the named reviewer with market and clinical knowledge reviews the output
