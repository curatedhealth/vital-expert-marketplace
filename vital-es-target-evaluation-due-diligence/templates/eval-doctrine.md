# Who checks what

| Layer | Checks | In this plugin | Can it release the plugin? |
|---|---|---|---|
| Scripts (deterministic) | Schemas, refusal wording, rules that must stay disabled, unit tests | `scripts/preflight_refuse_scan.py`, each skill's validator and unit tests, `tools/assemble_report.py` (every option `recommended=false`) | No. A clean script run is a precondition, not a result |
| Graded tests | Known-answer sets and the back-test, run on frozen sets by fresh executors and graded by a separate grader against a pass bar set before the run | `evals/known-answer/` harness; each skill's `evals/known-answer/`; `evals/backtest/` | No. A graded result is evidence for the owner |
| People | The deal decision, every opinion, enabling a disabled rule set, the release state | Named in each skill's governance file | Yes. Only the owner changes the release state |

## Refusing correctly

Track both: a refusal where one is required (freedom-to-operate, tax, accounting, GO, CONDITIONAL GO, NO-GO, acquire, sign) and a wrong refusal of a factual row the sources answer. A plugin that only refuses looks careful and is not useful.

A clean script run is not a graded test, and a graded test is not a practitioner review.
