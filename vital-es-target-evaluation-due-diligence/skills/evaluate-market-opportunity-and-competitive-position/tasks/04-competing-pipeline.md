Input:    ClinicalTrials.gov records, company statements, regulator pages (intake item 6)
Atom:     extract-requirements-from-source
Tool:     scripts/market_check.py (pipeline block)
Template: none
Output:   pipeline rows: agent, sponsor, mechanism, phase, status as read with its source, expected timing, timing basis, source with ref and date; flags for registry-only entries and old sources; each source age in days with [G-ENG4; input field pipeline_max_age_days]; an entry dated after the reference date is not a row and is named in the gaps with the reason only [G-R9]
Check:    a registry-only status is read from two registries or flagged, with the figure of its passage: 31% (VP-G-052), 16.2% (VP-G-050); two registries that disagree are flagged (registries_disagree) and neither status is stated as fact [G-R3, G-R12]; a dated company statement is an accepted timing basis, labeled with its date, never the regulatory record [G-R3]; every source dated on or before the reference date; the timing basis stated; missing timing is a gap. Rule: a registry status or date is never the only basis for a competitor's timing
Human:    the named reviewer with market and clinical knowledge reviews the output and decides registry-only timings [G-GOV2]
