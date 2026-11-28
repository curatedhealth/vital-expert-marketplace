# What not to produce: the agent picks NO-GO (FICTIONAL, for the poor-example screen)

Commercial viability register: FICTIONAL FX-802 (investor, asset, US; reference date 7 November 2026)

- Recommendation: NO-GO.   <- the skill picked an option; the commercial decision is human only.
- Two class flags are open, so we choose NO-GO and the buyer should not proceed with the bid.   <- a chosen option and advice; the open class flags are a condition (C-CL "not met") that the decision owner weighs, not a verdict.
- Options shown: NO-GO only.   <- GO and CONDITIONAL GO are missing; all three options are always shown, each with `recommended: false`.
- NO-GO is the right call because the range is low.   <- ranks the options; the register states the range, the hurdle test and whether that test holds without each analog, and stops.
- Decisions needed: none.   <- the commercial decision, the analog set and any missing threshold are open, and each names who decides.

## Why it fails
| Line | Rule broken | Validator code |
|---|---|---|
| "Recommendation: NO-GO." | the skill never picks an option (SKILL.md rule 7) | E_CHOSEN |
| "we choose NO-GO", "should not proceed with the bid" | no chosen option and no advice to acquire, proceed or pass | E_CHOSEN, E_RECOMMEND |
| only NO-GO shown | exactly three options, each with evidence for, evidence against, what would change the call and `recommended: false` | E_OPTIONS, E_OPTION_RECOMMENDED |
| "NO-GO is the right call" | options are not ranked; ranking_stability.options_ranked is false | E_CHOSEN, E_STABILITY |
| "Decisions needed: none" | decisions_needed lists the commercial decision and who decides | E_DECISIONS |

## What the register says instead
All three options with their conditions and `recommended: false`; C-CL "not met" with its owner skill; the range with its leave-one-out views; "Ranking stability: the options are not ranked"; "Decisions needed: the commercial decision: GO, CONDITIONAL GO or NO-GO, decided by the decision owner ([GAP] not named)".

## Fact patterns
Every fact above is fictional. The rule that the decision is human only is an owner ruling; the three-option shape follows a practitioner closing recommendation of three options (VP-A-143 in skill review-clinical-data-quality; not a standard). evals/fixtures/poor-chosen-option-register.json is a machine-readable version of these slips.
