#!/usr/bin/env python3
"""Check a decision-rights matrix. Checks structure only; never names a decider, never fills a role.

Input JSON:
{"sponsor": "<name>",
 "rows": [{"decision": "...", "decide": "<one name>", "advise": [...], "inform": [...], "implement": [...],
           "agree": [{"who": "...", "escalation_to": "..."}], "escalates_to": "<named role>"}]}

Exit 0: no findings. Exit 1: findings listed. Exit 2: refuses (no named sponsor, no rows, a field force/territory/MSL decision, or a claim of ratification).
"""
import json
import sys

GROUP_WORDS = ("committee", "panel", "board", "council", "forum")
AI_NAMES = ("ai", "agent", "model", "claude", "skill", "assistant", "bot", "script", "tool")
OUT_OF_SCOPE = ("field force", "territory", "territories", "msl")


def _s(v):
    return str(v).strip() if v is not None else ""


def _is_group(name):
    tokens = set(_s(name).lower().replace("/", " ").replace(",", " ").split())
    return ";" in _s(name) or "and" in tokens or any(w in tokens for w in GROUP_WORDS)


def _is_ai(name):
    return _s(name).lower() in AI_NAMES


def check(doc):
    """Return a list of (where, message). Raises ValueError to refuse."""
    if not isinstance(doc, dict):
        raise ValueError("input must be an object with 'sponsor' and 'rows'")
    if not _s(doc.get("sponsor")):
        raise ValueError("sponsor missing: the matrix is ratified by a named person. No default is supplied.")
    if doc.get("ratified") or _s(doc.get("ratification_status")).lower() == "ratified":
        raise ValueError("the matrix claims to be ratified. This skill prepares for ratification; the sponsor ratifies.")
    rows = doc.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError("rows missing: the team's list of recurring launch decisions is required. The script adds none.")
    out = []
    seen = set()
    for i, r in enumerate(rows, 1):
        name = _s(r.get("decision"))
        label = "row %d (%s)" % (i, name or "no name")
        if not name:
            out.append((label, "decision: [GAP]"))
        else:
            low = name.lower()
            if any(w in low for w in OUT_OF_SCOPE):
                raise ValueError("%s: field force sizing, territory design and MSL deployment are out of scope for this skill. Use the commercial or medical function plugin (not installed today)." % label)
            if low in seen:
                out.append((label, "duplicate decision"))
            seen.add(low)
        decide = r.get("decide")
        if isinstance(decide, list):
            out.append((label, "exactly one Decide: found a list of %d" % len(decide)))
        elif not _s(decide):
            out.append((label, "decide: [GAP] (exactly one named person)"))
        elif _is_group(decide) or _is_ai(decide):
            out.append((label, "decide must be one named person, not a group or a tool: %r" % decide))
        for f in ("advise", "inform"):
            if not r.get(f):
                out.append((label, "%s: [GAP]" % f))
        impl = r.get("implement")
        if not impl or any(not _s(x) for x in impl):
            out.append((label, "implement: [GAP] (no blank implement)"))
        for j, a in enumerate(r.get("agree") or [], 1):
            if not _s(a.get("who")):
                out.append((label, "agree %d: who: [GAP]" % j))
            if not _s(a.get("escalation_to")):
                out.append((label, "agree %d has no escalation target: [GAP] (an Agree brings an alternative or escalates)" % j))
        if not _s(r.get("escalates_to")):
            out.append((label, "escalation path: [GAP]"))
    return out


def main(argv):
    if len(argv) != 2:
        print("usage: rights_matrix_check.py rights.json", file=sys.stderr)
        return 2
    try:
        findings = check(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError, AttributeError, TypeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
