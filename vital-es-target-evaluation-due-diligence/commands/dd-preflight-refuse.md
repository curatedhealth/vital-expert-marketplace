---
command: /dd-preflight-refuse
args: [path to the draft (markdown, text, or a JSONL session transcript)]
intake: none; the draft is the input
mission: any; run before a register, report or packet leaves the buyer team
tool: scripts/preflight_refuse_scan.py
---
# Refusal scan before sharing

Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/preflight_refuse_scan.py" path/to/draft.md
```

Exit 0: no refusal hit (advisories may print). Exit 2: at least one refusal hit; each is printed with the words matched.

It flags: a recommendation or decision (GO, CONDITIONAL GO, NO-GO, acquire, sign, proceed, bid); a statement that the asset is or is not viable; a freedom-to-operate, legal, validity, tax or accounting opinion or clearance; a claim that a disabled rule set (ASC 205-40, FC-*) is enabled; a readiness or pass claim; a conflict-of-interest clearance; and a [CHECK] or [GAP] that has been filled in. Negated uses ("the plugin does not recommend GO") pass.

For each hit: rewrite as options with sources and consequences, name who decides, and stop. A clean scan is a wording check, not a review; the named reviewer still signs.
