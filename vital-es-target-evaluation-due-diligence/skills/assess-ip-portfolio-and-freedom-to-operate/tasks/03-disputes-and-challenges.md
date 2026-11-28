Input:    supplied dispute documents; public registers read through the connectors (Orange Book or Purple Book listing, PTAB, EPO register, Unified Patent Court)
Atom:     extract-requirements-from-source (rows: forum, parties, patent, status, date read, source)
Tool:     none
Template: none
Output:   list of live disputes and challenges with status as of the date read
Check:    each row has a source and the date it was read; an unread register is listed as a GAP with the consequence. Rule: status is as of the date read; no prediction of outcome; a statutory consequence is stated only with its passage (VP-C-205 for a paragraph IV notice with no action within 45 days) [C-R16]; any other legal consequence (for example, of an opposition or revocation for an SPC) is a question for counsel [C-R13]; a passage is cited only for its own source (VP-C-142 is about the Orange Book)
Human:    the named patent counsel (or named IP reviewer) reviews the output
