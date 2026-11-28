Input:     the analog documents
Atom:      extract-requirements-from-source (fields: forecast, actual, timepoint, source; subject: each analog document)
Tool:      Verify qualify_source (optional)
Template:  templates/analogs-input.json
Output:    one row per analog with forecast, actual, timepoint and source, or [GAP]
Check:     every row has a source; blanks stay [GAP]; nothing recalled from memory
Human:     the analog chooser confirms the extracted numbers
