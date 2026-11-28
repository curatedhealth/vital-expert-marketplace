#!/usr/bin/env python3
"""Lint a gate framework. Checks structure only; never writes or suggests a bar.

Input JSON:
{"gates":[{"id","decision","decider","escalation_to","criteria":[{"text","owner","evidence":[...],"bar","bar_set_by","kind"}]}],
 "calendar":[{"gate","milestone"}] | "not yet set", "sponsor": "<name>|null"}
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refuses (a bar without a setter, or malformed input).
"""
import json
import sys

ACTIVITY_WORDS = ("approved", "completed", "delivered", "prepared", "reviewed", "submitted", "signed off", "finalized", "finalised")


def lint(doc):
    findings = []
    if not isinstance(doc, dict) or not isinstance(doc.get("gates"), list) or not doc["gates"]:
        raise ValueError("input needs a non-empty 'gates' list")
    seen = set()
    for g in doc["gates"]:
        gid = str(g.get("id") or "").strip()
        if not gid:
            raise ValueError("every gate needs an id")
        if gid in seen:
            findings.append((gid, "duplicate gate id"))
        seen.add(gid)
        for field in ("decision", "decider", "escalation_to"):
            if not str(g.get(field) or "").strip():
                findings.append((gid, "%s: [GAP]" % field))
        decider = str(g.get("decider") or "")
        if ";" in decider or " and " in decider.lower() or "committee" in decider.lower() or "panel" in decider.lower():
            findings.append((gid, "decider must be one named person, not a group: %r" % decider))
        crits = g.get("criteria") or []
        if not crits:
            findings.append((gid, "no exit criteria"))
        for i, c in enumerate(crits, 1):
            label = "%s criterion %d" % (gid, i)
            if not str(c.get("text") or "").strip():
                findings.append((label, "text missing"))
                continue
            if c.get("bar") not in (None, "") and not str(c.get("bar_set_by") or "").strip():
                raise ValueError("%s: a bar without a named setter. The script does not accept an unattributed bar." % label)
            if not str(c.get("owner") or "").strip():
                findings.append((label, "owner: [GAP]"))
            if not c.get("evidence"):
                findings.append((label, "evidence list: [GAP]"))
            if c.get("bar") in (None, ""):
                findings.append((label, "bar: [GAP]"))
            low = c["text"].lower()
            if c.get("kind") == "activity" or (c.get("kind") is None and any(low.startswith(w) or (" " + w) in low[:40] for w in ACTIVITY_WORDS)):
                findings.append((label, "reads as an activity; rewrite as an observable outcome (GF-2)"))
    cal = doc.get("calendar")
    if cal not in ("not yet set",) and not isinstance(cal, list):
        findings.append(("calendar", "calendar: [GAP] (use a list, or the text 'not yet set')"))
    elif isinstance(cal, list):
        gate_ids = {str(g.get("id")) for g in doc["gates"]}
        for e in cal:
            if str(e.get("gate")) not in gate_ids:
                findings.append(("calendar", "entry for unknown gate %r" % e.get("gate")))
    if not str(doc.get("sponsor") or "").strip():
        findings.append(("sponsor", "sponsor: [GAP] (ratification cannot be recorded)"))
    return findings


def main(argv):
    if len(argv) != 2:
        print("usage: gate_framework_lint.py framework.json", file=sys.stderr)
        return 2
    try:
        findings = lint(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
