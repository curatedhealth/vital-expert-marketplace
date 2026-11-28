# Poor example: an invented or paraphrased going-concern conclusion (FICTIONAL Corvane Bio Inc.)

"Corvane is a going concern; the auditors are only a little worried about cash, which should last into next year."

**What is wrong**
1. "is a going concern" states a conclusion the auditor and management reach, not the agent (AS 2415.02, VP-E-051; IAS 1.25, VP-E-090). validate_register.py rejects certification text (E_OPINION_TEXT for "no going-concern issue" and its variants).
2. "only a little worried about cash" paraphrases the filed note. The register quotes the filed note verbatim with the filing, the period and the note (quote_is_verbatim true; E_GOING_CONCERN rejects a paraphrase or a block without filing, period and note).
3. "should last into next year" is a sufficiency statement with no burn basis, source or scenario (E_RECOMMENDATION for "cash is sufficient", E_POINT_ESTIMATE for "runway is about"). The runway comes from runway.py with a stated burn basis.

**What good looks like:** see good-fictional-register.md: the going-concern row quotes the filed sentence word for word and names "FICTIONAL Form 10-Q, quarter ended 2026-06-30, note 1".
