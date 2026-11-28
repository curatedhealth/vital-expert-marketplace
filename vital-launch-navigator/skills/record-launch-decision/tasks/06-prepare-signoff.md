Input:     the verified record; the two signer names
Atom:      none
Tool:      Navigator decide_prepare_signoff (or the template section "Signers" when offline)
Template:  templates/decision-record.md, section "Signature status"
Output:    the record marked "prepared for signature", or "blocked" with the gaps list
Check:     the status is never "signed"; blocked whenever any finding or [GAP] remains
Human:     the two signers sign outside this skill
