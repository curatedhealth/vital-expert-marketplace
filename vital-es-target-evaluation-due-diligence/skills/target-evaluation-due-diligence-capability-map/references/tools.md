# Tools: capability map

| Tool | Path | Use for | Never for |
|---|---|---|---|
| Integrated report assembler | `tools/assemble_report.py` | Assembling signed skill outputs into an UNSIGNED report | Adding a finding; recommending a deal |
| Assembler tests | `tools/test_assemble_report.py` | Offline regression tests | Network access |
| Refusal scan | `scripts/preflight_refuse_scan.py` | Flagging recommendation, decision, opinion and filled-[CHECK] wording before text is shared | Treating a clean scan as a review |
| Known-answer harness | `evals/known-answer/run_ka_suite.py` | Listing the known-answer sets and running the skills' unit tests; writes only to an output folder outside the plugin | Grading the plugin's own results or claiming a pass |

Live connectors: `connectors.md` at the plugin root.
