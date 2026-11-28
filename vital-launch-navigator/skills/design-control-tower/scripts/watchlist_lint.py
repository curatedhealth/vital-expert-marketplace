#!/usr/bin/env python3
"""Lint a control tower watch list. Structure only: never proposes a feed, cadence or limit.

Input JSON: {"watch_list_limit": <int, team-set>, "limit_set_by": "<name>", "rules_known": ["R1", ...],
 "rows": [{"id","feed","source","owner","cadence","rule_ids":[...],"route":"commercial"|"pv"}]}
Exit 0: no findings. Exit 1: findings. Exit 2: refuses (no team-set limit or setter, malformed input).
"""
import json
import sys

PV_WORDS = ("adverse", "safety", "pharmacovigilance", "label evaluation", "icsr")


def lint(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("rows"), list) or not doc["rows"]:
        raise ValueError("input needs a non-empty 'rows' list")
    lim = doc.get("watch_list_limit")
    if isinstance(lim, bool) or not isinstance(lim, int) or lim <= 0:
        raise ValueError("watch_list_limit must be a positive integer set by the team; there is no default")
    if not str(doc.get("limit_set_by") or "").strip():
        raise ValueError("limit_set_by: a named person must have set the limit")
    known = set(doc.get("rules_known") or [])
    out = []
    seen = set()
    if len(doc["rows"]) > lim:
        out.append(("list", "%d rows exceed the accepted limit of %d" % (len(doc["rows"]), lim)))
    for r in doc["rows"]:
        rid = str(r.get("id") or "").strip()
        if not rid:
            raise ValueError("every row needs an id")
        if rid in seen:
            out.append((rid, "duplicate row id"))
        seen.add(rid)
        route = r.get("route")
        if route not in ("commercial", "pv"):
            out.append((rid, "route must be 'commercial' or 'pv'"))
        for f in ("feed", "source", "owner", "cadence"):
            if not str(r.get(f) or "").strip():
                out.append((rid, "%s: [GAP]" % f))
        text = (str(r.get("feed") or "") + " " + str(r.get("source") or "")).lower()
        if route == "pv":
            if r.get("rule_ids"):
                out.append((rid, "pv pointer row must carry no commercial rule"))
        else:
            if any(w in text for w in PV_WORDS):
                out.append((rid, "looks like a safety metric; route it to pv as a read-only pointer"))
            ids = r.get("rule_ids") or []
            if not ids:
                out.append((rid, "no linked rule: [GAP]"))
            for x in ids:
                if known and x not in known:
                    out.append((rid, "linked rule %r is not in rules_known" % x))
    return out


def main(argv):
    if len(argv) != 2:
        print("usage: watchlist_lint.py watchlist.json", file=sys.stderr)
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
