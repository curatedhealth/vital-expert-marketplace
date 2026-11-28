# Poor example: a pathway map read as approval certainty (fictional asset FX-502)

"FX-502 holds breakthrough designation, so approval is likely. Priority review is the preferred route; we recommend filing for it."

**What is wrong**
1. "so approval is likely" reads a designation as an approval forecast. Breakthrough designation has its own criteria (VP-D-002); approval is the agency's decision and the probability belongs to skill B with an UNSIGNED owner. validate_pathway.py rejects the text (E_RECOMMENDATION).
2. "the preferred route" and "we recommend" choose a route. The route choice is the regulatory reviewer's [D-GOV1]; every option carries recommended false (E_RECOMMENDATION, E_OPTIONS).
3. No priority-review criterion was assessed against the register (VP-D-004; E_CRITERIA) and no clock basis was stated (PDUFA VII, VP-D-100 to VP-D-103; E_CLOCK_TYPE).

**What good looks like:** the route is listed as an option with its criteria, clock, application type and gaps; the legal and route decisions show HUMAN ONLY. See good-fictional-pathway.md.
