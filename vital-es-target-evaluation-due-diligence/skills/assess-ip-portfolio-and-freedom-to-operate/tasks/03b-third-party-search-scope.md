Input:    intake item 9 (product features, jurisdictions, cut-off date, known third-party families), the patent family table (task 01), the disputes list (task 03)
Atom:     compose-draft (the search request to counsel)
Tool:     none
Template: templates/exclusivity-register.md, section "Third-party search scope for counsel"
Output:   search_scope_for_counsel: product_features, jurisdictions, claim_types, date_cutoff, known_third_party_families (with who supplied each), results_from_counsel (family and counsel's reference only)
Check:    each feature is a product fact, not a legal view; results are recorded as counsel returns them with no reading of claims against the product; validate_register.py rejects any clearance, non-infringement or validity wording. Rule: a landscape and a search request are not a freedom-to-operate opinion (VP-C-100, VP-C-101); the skill never searches for or reads third-party patents itself
Human:    patent counsel (named) runs the search and reads the results; the BD head or investment lead confirms the features and jurisdictions
