Input:     the team's coding scheme (intake item 4); decision records with predicted ranges and actuals; prediction limits (intake item 5); method standard RR-3 and RR-6
Atom:      classify-text-labels (labels <- the team's coding scheme; subject <- each launch attribute; states <- the team's labels or "cannot tell")
Tool:      python3.13 scripts/prediction_error.py prediction-input.json; Decision Companion learning-loop (optional)
Template:  templates/prediction-input.json
Output:    coded launch attributes for the analog library; the prediction error table (median absolute percentage error, records outside the team's tolerance, interval hit rate where ranges were recorded)
Check:     the script exited 0 or 1; exit 2 means the limits are missing and the run stops until a named person sets them; a record with no actual stays open and is listed as [GAP]; no attribute was coded outside the team's scheme
Human:     the launch lead confirms the coded attributes; each record owner confirms the actual
