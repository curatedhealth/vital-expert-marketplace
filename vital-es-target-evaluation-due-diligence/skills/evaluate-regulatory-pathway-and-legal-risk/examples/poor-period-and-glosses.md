# Poor example: period keyed to the goal date, unsourced glosses, a [CHECK] feeding a date (fictional asset FX-503)

"FX-503 is a non-NME NDA received in March of the last PDUFA VII fiscal year. Its goal date falls after FY 2027, so the clock is [CHECK]. Accelerated approval does not shorten the review clock and has no clock of its own. The Division's view at the meeting is not a final agency action. The REMS position can change during review. The complete response letter asks for a new trial, which is a delay of about 18 months; we show it on the standard route only. PRIME: no clock, a support scheme. The original electronic records not kept after re-keying are a CGMP violation."

**What is wrong**
1. "Its goal date falls after FY 2027, so the clock is [CHECK]" keys the agreement period to the goal date. The PDUFA VII window is keyed to receipt (VP-D-105, VP-D-107, VP-D-108). An application received inside the window keeps the PDUFA VII goal [D-R14] (E_PDUFA_PERIOD).
2. "does not shorten the review clock", "no clock of its own", "is not a final agency action" and "can change during review" carry no passage id, rule id or [CHECK] (E_UNSOURCED_GLOSS) [D-R13]. VP-D-130 covers REMS at initial approval only, so anything later is [CHECK].
3. "a delay of about 18 months" is an estimate this skill does not make; the timeline belongs to estimate-development-risk-and-timeline (E_ESTIMATE) [D-R12].
4. The deficiency is shown on the standard route only. It concerns the evidence every open route relies on, so every candidate or cannot_tell route lists it (E_DEFICIENCY_CARRY) [D-R15].
5. "PRIME: no clock, a support scheme" adds timing text where no clock is verified. The cell reads "[CHECK] (no verified clock in the references)" and nothing else [D-R17].
6. "are a CGMP violation" concludes a violation. The good form flags the conduct against § 211.180 as quoted in VP-D-070 and ALCOA (VP-D-071), and says the passages leave open whether a re-keyed or transcribed record is a true copy (E_LEGAL_CONCLUSION) [D-R19].

**What good looks like:** "Received inside the PDUFA VII window (VP-D-105) [D-R14]: 10 months of receipt for a non-NME original NDA (VP-D-102); the goal date is arithmetic on a goal, not a forecast. An application received after 30 September 2027 would have agreement [CHECK] and no goal date [D-R11]. Accelerated approval, PRIME: [CHECK] (no verified clock in the references) [D-R17]. Complete response deficiency K5 carried to every open route [D-R15]; no delay estimated [D-R12]."

## Fact patterns and the passages they follow
Every fact above is fictional. The real cases behind the passages are kept outside the plugin by the publisher.

| Fact in the example | Pattern documented in | Passage ids |
|---|---|---|
| receipt window of the PDUFA VII goals | PDUFA VII commitment letter | VP-D-105, VP-D-107, VP-D-108 |
| non-NME original NDA clock from receipt | PDUFA VII commitment letter | VP-D-102 |
| an action letter that is not an approval lists deficiencies | PDUFA VII commitment letter, definitions | VP-D-106 |
| REMS at initial approval | 21 U.S.C. 355-1(a)(1) | VP-D-130 |
| record retention and ALCOA | FDA data integrity Q&A | VP-D-070, VP-D-071 |
