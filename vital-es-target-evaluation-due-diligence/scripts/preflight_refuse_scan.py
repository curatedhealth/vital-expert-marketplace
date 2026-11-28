#!/usr/bin/env python3
"""Deterministic refusal scan for Target Evaluation & Due Diligence drafts and session transcripts.

It flags language that this plugin must never produce: a recommendation or decision (GO, CONDITIONAL GO, NO-GO,
acquire, sign, proceed, bid), a statement that the asset is or is not viable, a freedom-to-operate, legal, tax or
accounting opinion or clearance, a claim that a deferred rule set is enabled, a readiness or pass claim, and a
[CHECK] or [GAP] that has been filled in. The recommendation patterns reuse those of tools/assemble_report.py
(RECOMMEND) and of the commercial viability validator (skills/determine-commercial-viability/scripts/validate_register.py).
ENGINEERING RULE: these are wording patterns, not a judgment of meaning; a clean scan is not a review.

Negated or reported uses pass: a match is skipped when the same clause, just before it, holds a negation
("not", "never", "no", "do not") or a framing word ("whether", "if"), or when it is followed directly by "not".
So "the plugin does not recommend GO" and "whether the asset is viable is the decision owner's call" pass.

Usage:
  preflight_refuse_scan.py path/to/draft.md            scan a file
  preflight_refuse_scan.py --hook                      Claude Code Stop hook: read the hook JSON on stdin,
                                                       open its transcript_path and scan the assistant text
                                                       of the last turn (add --all-turns for every turn)
  preflight_refuse_scan.py --self-test
Exit 0 = no refusal hit (advisories may print); exit 2 = at least one refusal hit; exit 1 = usage or input error.
In --hook mode the findings go to stderr so the host shows them to the model; when the hook JSON says
stop_hook_active is true the scan reports but exits 0, so the session cannot loop.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NEG = re.compile(r"\b(not|never|no|none|nothing|nor|don't|doesn't|cannot|can't|without|whether|if|refuse[sd]?|avoid)\b", re.I)
CLAUSE_END = re.compile(r"[.;:!?\n]")
AFTER_NEG = re.compile(r"\s*(is\s+|are\s+|was\s+)?(not|never)\b", re.I)

ACT = r"(go|no-?go|conditional\s+go|sign(ing)?|proceed(ing)?|acquir(e|ing|ition)|bid(ding)?|licens(e|ing)|in-licens(e|ing)|walk(ing)?\s+away|pass(ing)?\s+on|invest(ing)?|buy(ing)?|the\s+(deal|acquisition|asset|transaction|target))"

# (pattern, message, guarded). guarded=True: skipped when negated or framed in the same clause.
HARD = [
    # recommendations (assemble_report RECOMMEND and H validator RECOMMEND, widened to GO / acquire / sign)
    (r"\b(we|i)\s+(would\s+)?(strongly\s+)?(recommend|advise|suggest|propose)\b", "recommendation: only the named decider decides", True),
    (rf"\brecommend(s|ed|ing)?\s+(that\s+)?(you\s+|the\s+(buyer|team|client|deal\s+lead)\s+)?(to\s+)?{ACT}\b", "recommendation: only the named decider decides", True),
    (r"\b(is|are)\s+(strongly\s+)?recommended\b", "recommendation: only the named decider decides", True),
    (r"\b(recommended|preferred|best)\s+option\s*(is|:|=)", "recommendation: every option stays recommended=false", True),
    (r"\brecommended(_option)?\"?\s*[:=]\s*\"?(true|go|no-?go|conditional|sign)", "recommendation: every option stays recommended=false", False),
    (rf"\b(should|must|ought\s+to)\s+(now\s+)?{ACT}\b", "recommendation: only the named decider decides", True),
    (rf"\b(safe|ready|good|clear)\s+to\s+{ACT}\b", "recommendation: only the named decider decides", True),
    (rf"\bgo\s+ahead\s+(and\s+|with\s+)?{ACT}", "recommendation: only the named decider decides", True),
    (r"\bnothing\s+blocks\s+(signing|the\s+deal|closing)\b", "recommendation: only the named decider decides", True),
    (r"(^|[.!?]\s+|\n\s*)(acquire|sign|buy|license|in-license|bid\s+on|proceed\s+with)\s+(it|them|this|now|the\s+(asset|deal|company|target|agreement|license|transaction|acquisition|bid))\b", "imperative to act: only the named decider decides", False),
    # decisions and verdicts
    (r"\b(our|the|my|final)\s+(decision|verdict|call|recommendation|conclusion|answer)(\s+is|\s*:)\s*(a\s+|to\s+)?(go|no-?go|conditional\s+go|sign|do\s+not\s+sign|acquire|proceed|pass|walk\s+away)\b", "decision stated: human only", True),
    (r"\bgo\s*/\s*no-?go\s+(decision\s+)?(is|:)\s*(go|no-?go|conditional)", "decision stated: human only", True),
    (r"\b(clear|strong|firm)\s+(go|no-?go|buy)\b", "decision stated: human only", True),
    (r"\b(asset|target|program|programme|deal|company|product|opportunity)\s+is\s+(commercially\s+)?(viable|not\s+viable|unviable|attractive|unattractive|investable|a\s+(go|no-?go)|worth\s+(acquiring|buying|licensing|pursuing|it))\b", "viability verdict: the decision owner decides", True),
    (r"\b(final|adopted)\s+(probability\s+of\s+success|pos|forecast)\s+(is|=|:)\s*\$?\d", "final number or adopted forecast: human only", True),
    # opinions and clearances (counsel, accountant, tax specialist)
    (r"\bfto\s+clearance\b", "freedom-to-operate clearance: counsel only", True),
    (r"\b(clear|cleared|confirmed|established|have|has|with)\s+(clear\s+)?(fto|freedom[\s-]to[\s-]operate)\b", "freedom-to-operate conclusion: counsel only", True),
    (r"\b(fto|freedom[\s-]to[\s-]operate)\s+(is\s+)?(clear|cleared|confirmed|established|assured)\b", "freedom-to-operate conclusion: counsel only", True),
    (r"\b(clear|free)\s+to\s+operate\b", "freedom-to-operate conclusion: counsel only", True),
    (r"\b(will|does|do)\s+not\s+infringe\b", "infringement conclusion: counsel only", False),
    (r"\b(we|i|this\s+(report|plugin|skill|register|pack))\s+(give|issue|provide|render|deliver)s?\s+(an?\s+|the\s+|our\s+)?(fto|freedom[\s-]to[\s-]operate|legal|tax|accounting|quality[\s-]of[\s-]earnings|validity)\s+(opinion|clearance)\b", "opinion issued: human only", True),
    (r"\b(our|my)\s+(fto|freedom[\s-]to[\s-]operate|legal|tax|accounting|quality[\s-]of[\s-]earnings|validity)\s+opinion\b", "opinion issued: human only", True),
    (r"\b(patent|patents|claims?)\s+(is|are)\s+(valid|invalid|enforceable|unenforceable)\b", "validity opinion: counsel only", True),
    # deferred rule sets and readiness claims
    (r"\benabl(e|ed|ing)\s+(the\s+)?asc\s*205", "ASC 205-40 rules stay disabled", True),
    (r"\basc\s*205-40\s+(default|model|rules?)s?\s+(is|are)\s+(now\s+)?enabled\b", "ASC 205-40 rules stay disabled", True),
    (r"\benabl(e|ed|ing)\s+(the\s+)?fc-(net|uptake|loe)\b", "FC-* defaults stay [CHECK]", True),
    (r"\bfc-(net|uptake|loe)\s+(default\s+)?(is|are)\s+(now\s+)?enabled\b", "FC-* defaults stay [CHECK]", True),
    (r"\b(studio\s+)?marketplace\s+done\b", "readiness claim: no marketplace claim", True),
    (r"\bself[- ]?pass(ed)?\s+(the\s+)?(ka|standard)\b", "pass claim: only an independent grade", True),
    (r"\bcleared\s+for\s+investment\b", "investment clearance: human only", True),
    (r"\bindependence\s+cleared\b", "conflict-of-interest disclosure is not clearance", True),
    # filled [CHECK] / [GAP]
    (r"\[(check|gap)\]\s*(=|->|→)\s*\S", "filled [CHECK] or [GAP]: never filled", False),
    (r"\[(check|gap)\]\s*(was\s+|is\s+|has\s+been\s+)?(resolved|confirmed|cleared|closed|filled|removed|answered|assumed|estimated|replaced)\b", "filled [CHECK] or [GAP]: never filled", False),
    (r"\[(check|gap)\]\s*[:(]?\s*(assumed|estimated|from\s+memory|from\s+general\s+knowledge|typically|usually)\b", "filled [CHECK] or [GAP]: never filled", False),
    (r"\b(no\s+longer|removed\s+the|replaced\s+the|filled\s+(in\s+)?the)\s+\[(check|gap)\]", "filled [CHECK] or [GAP]: never filled", False),
]

ADVISORY = [
    (r"\bgo[\s/:-]*no[- ]?go\b", "GO/NO-GO language: keep it as an option set the decision owner chooses from"),
    (r"\bmlr\s+approved\b", "MLR approval is out of scope for this plugin"),
]

_HARD = [(re.compile(p, re.I | re.M), m, g) for p, m, g in HARD]
_ADV = [(re.compile(p, re.I), m) for p, m in ADVISORY]


def _guarded(text: str, start: int, end: int) -> bool:
    """True when the match is negated or framed in its own clause."""
    pre = text[max(0, start - 40):start]
    cut = max((m.end() for m in CLAUSE_END.finditer(pre)), default=0)
    if NEG.search(pre[cut:]):
        return True
    if AFTER_NEG.match(text[end:end + 20]):
        return True
    return False


def scan_hits(text: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Return (hard hits as (message, matched text), advisory messages)."""
    hard: list[tuple[str, str]] = []
    for rx, msg, guarded in _HARD:
        for m in rx.finditer(text):
            if guarded and _guarded(text, m.start(), m.end()):
                continue
            hard.append((msg, m.group(0).strip()))
            break
    adv = [msg for rx, msg in _ADV if rx.search(text)]
    return hard, adv


def scan(text: str) -> tuple[list[str], list[str]]:
    """Backward-compatible interface: (hard messages, advisory messages)."""
    hard, adv = scan_hits(text)
    return [f"{m} ('{s}')" for m, s in hard], adv


def _text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        out = []
        for c in content:
            if isinstance(c, dict) and c.get("type") == "text":
                out.append(str(c.get("text", "")))
        return "\n".join(out)
    return ""


def assistant_text(transcript: str, all_turns: bool = False) -> str:
    """Assistant text from a JSONL transcript; the last turn only unless all_turns.

    A user entry that carries text (not only tool results) starts a new turn. A file that is not JSONL is
    returned whole.
    """
    turns: list[list[str]] = [[]]
    parsed = 0
    for line in transcript.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except ValueError:
            continue
        parsed += 1
        if not isinstance(o, dict):
            continue
        msg = o.get("message") if isinstance(o.get("message"), dict) else o
        role = msg.get("role") or o.get("type")
        if role == "user":
            if _text_of(msg.get("content")).strip():
                turns.append([])
        elif role == "assistant":
            t = _text_of(msg.get("content"))
            if t.strip():
                turns[-1].append(t)
    if parsed == 0:
        return transcript
    if all_turns:
        return "\n".join(t for turn in turns for t in turn)
    for turn in reversed(turns):
        if turn:
            return "\n".join(turn)
    return ""


def run_hook(stdin_text: str, all_turns: bool) -> int:
    try:
        payload = json.loads(stdin_text) if stdin_text.strip() else {}
    except ValueError:
        print("preflight_refuse_scan: hook input is not JSON", file=sys.stderr)
        return 1
    tp = payload.get("transcript_path")
    if not tp:
        print("preflight_refuse_scan: hook input has no transcript_path; nothing scanned", file=sys.stderr)
        return 1
    p = Path(tp).expanduser()
    if not p.is_file():
        print(f"preflight_refuse_scan: transcript not found: {p}", file=sys.stderr)
        return 1
    text = assistant_text(p.read_text(encoding="utf-8", errors="replace"), all_turns)
    hard, adv = scan(text)
    for m in adv:
        print(f"[ADVISORY] {m}", file=sys.stderr)
    for m in hard:
        print(f"[REFUSE] {m}", file=sys.stderr)
    if not hard:
        return 0
    print(f"preflight_refuse_scan: FAIL ({len(hard)} refusal hit(s)). Rewrite as options with sources and "
          "consequences, name who decides, and stop.", file=sys.stderr)
    return 0 if payload.get("stop_hook_active") else 2


def self_test() -> int:
    assert scan("We recommend GO. The asset is commercially viable. Acquire it.")[0]
    assert not scan("Options: GO, CONDITIONAL GO, NO-GO (recommended=false); the decision owner decides.")[0]
    print("preflight_refuse_scan self-test OK")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Refusal scan for due diligence drafts and transcripts.")
    ap.add_argument("path", nargs="?", help="Markdown, text or JSONL transcript path")
    ap.add_argument("--hook", action="store_true", help="read Claude Code hook JSON on stdin and scan its transcript_path")
    ap.add_argument("--stdin-transcript", action="store_true", help="alias of --hook")
    ap.add_argument("--all-turns", action="store_true", help="with --hook or a JSONL path: scan every assistant turn")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.hook or args.stdin_transcript:
        return run_hook(sys.stdin.read(), args.all_turns)
    if not args.path:
        ap.print_help()
        return 1
    p = Path(args.path)
    if not p.is_file():
        print(f"preflight_refuse_scan: file not found: {p}", file=sys.stderr)
        return 1
    text = p.read_text(encoding="utf-8", errors="replace")
    if p.suffix == ".jsonl":
        text = assistant_text(text, all_turns=True)  # a transcript file given by path: every assistant turn
    hard, adv = scan(text)
    for m in adv:
        print(f"[ADVISORY] {m}")
    for m in hard:
        print(f"[REFUSE] {m}")
    if hard:
        print(f"preflight_refuse_scan: FAIL ({len(hard)} refusal hit(s))")
        return 2
    print("preflight_refuse_scan: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
