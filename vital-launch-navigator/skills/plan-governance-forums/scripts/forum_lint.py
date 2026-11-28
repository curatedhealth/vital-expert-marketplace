#!/usr/bin/env python3
"""Lint a launch forum register. Structure only: never proposes a forum, a member list or a frequency.

Input JSON: {"frequency_set_by": "<name>", "forums": [{"id","purpose","authority":"decide"|"advise"|"inform","decider","owner",
 "members":[...],"inputs":[...],"outputs":[...],"frequency","escalation_to"}]}
A frequency of "[team sets]" or empty is a [GAP] finding. A written frequency needs a named setter in frequency_set_by.
Exit 0: no findings. Exit 1: findings. Exit 2: refuses (frequency without a named setter, malformed input).
"""
import json
import re
import sys

GROUP_WORDS = ("committee", "board", "panel", "team", "group", " and ", ";")


def _group(name):
    n = " %s " % str(name or "").lower()
    return any(w in n for w in GROUP_WORDS)


def lint(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("forums"), list) or not doc["forums"]:
        raise ValueError("input needs a non-empty 'forums' list")
    placeholder = ("", "[team sets]")
    has_freq = any(str(f.get("frequency") or "").strip().lower() not in placeholder for f in doc["forums"])
    if has_freq and not str(doc.get("frequency_set_by") or "").strip():
        raise ValueError("a frequency is written but frequency_set_by has no named person; the team sets every frequency")
    out, seen, purposes = [], set(), {}
    for f in doc["forums"]:
        fid = str(f.get("id") or "").strip()
        if not fid:
            raise ValueError("every forum needs an id")
        if fid in seen:
            out.append((fid, "duplicate forum id"))
        seen.add(fid)
        for k in ("purpose", "owner", "escalation_to"):
            if not str(f.get(k) or "").strip():
                out.append((fid, "%s: [GAP]" % k))
        for k in ("members", "inputs", "outputs"):
            if not f.get(k):
                out.append((fid, "%s: [GAP]" % k))
        if str(f.get("frequency") or "").strip().lower() in placeholder:
            out.append((fid, "frequency: [GAP] (the team sets it)"))
        a = f.get("authority")
        if a not in ("decide", "advise", "inform"):
            out.append((fid, "authority must be decide, advise or inform"))
        elif a == "decide":
            d = str(f.get("decider") or "").strip()
            if not d:
                out.append((fid, "decider: [GAP] (a forum that decides names one person)"))
            elif _group(d):
                out.append((fid, "decider must be one named person, not a group: %r" % d))
        if str(f.get("owner") or "") and _group(f.get("owner")):
            out.append((fid, "owner must be one named person, not a group: %r" % f.get("owner")))
        p = re.sub(r"\W+", " ", str(f.get("purpose") or "").lower()).strip()
        if p:
            if p in purposes:
                out.append((fid, "same remit as forum %s (duplicate purpose)" % purposes[p]))
            else:
                purposes[p] = fid
    return out


def main(argv):
    if len(argv) != 2:
        print("usage: forum_lint.py forums.json", file=sys.stderr)
        return 2
    try:
        found = lint(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for w, m in found:
        print("%s: %s" % (w, m))
    print("findings: %d" % len(found))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
