# Finding card

Number findings 1 to N in workstream order. One card per material finding.

```text
### Finding N: {workstream}:{id}
Claim: …
Support: rule id / passage id (VP-*) / primary URL / [CHECK] / [GAP]
Severity (set by the deal lead): open | watch | closed
Blocks: …
Out of scope for this card: any opinion (freedom-to-operate, legal, tax, accounting), any decision or recommendation
```

Optional stamp: `python3 tools/stamp_check_line.py --skill <skill-id> --extra "Finding N"`.
