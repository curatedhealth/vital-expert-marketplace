#!/usr/bin/env python3
"""Compare demand with capacity per function and step, from numbers the team entered.

Checks arithmetic and completeness only. It sets no number, ranks nothing, approves nothing.

Input JSON:
{"sponsor": "<name>", "finance_owner": "<name>", "unit": "<team-chosen unit, e.g. person-weeks>",
 "functions": [{"name": "...", "head": "<named person who states capacity>"}],
 "steps": [{"id": "...", "depends_on": ["..."], "demand": {"<function>": <number>},
            "capacity": {"<function>": <number>}}]}
Exit 0: no findings. Exit 1: findings listed ([GAP] or over-allocation). Exit 2: refuses.
Optional second argument: path to write the step list for the Navigator sequence_check
as [{"id","depends_on","capacity"}]. It is written only when every step carries a capacity.
"""
import json
import sys

OUT_OF_SCOPE = ("field force", "territory", "territories", "msl")
AI_NAMES = ("ai", "agent", "model", "claude", "skill", "assistant", "bot", "script", "tool")


def _s(v):
    return str(v).strip() if v is not None else ""


def _num(v, label):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError("%s: a number the team entered is required, got %r" % (label, v))
    if v < 0:
        raise ValueError("%s: a negative number is not accepted" % label)
    return float(v)


def _named(who):
    return bool(_s(who)) and _s(who).lower() not in AI_NAMES


def check(doc):
    """Return (findings, export_rows_or_None). Raises ValueError to refuse."""
    if not isinstance(doc, dict):
        raise ValueError("input must be an object")
    if not _named(doc.get("sponsor")) or not _named(doc.get("finance_owner")):
        raise ValueError("sponsor and finance_owner must be named people. No default is supplied.")
    if _s(doc.get("status")).lower() in ("approved", "released", "ratified") or doc.get("approved") or doc.get("released"):
        raise ValueError("the plan claims to be approved or released. This skill prepares; the finance owner and sponsor decide.")
    if not _s(doc.get("unit")):
        raise ValueError("unit missing: the team chooses the unit of demand and capacity. No default is supplied.")
    funcs = doc.get("functions")
    steps = doc.get("steps")
    if not isinstance(funcs, list) or not funcs:
        raise ValueError("functions missing: the team lists the functions and who states each one's capacity")
    if not isinstance(steps, list) or not steps:
        raise ValueError("steps missing: the team's step list from the wave plan is required. The script adds none.")
    names = []
    findings = []
    for f in funcs:
        n = _s(f.get("name"))
        if not n:
            raise ValueError("every function needs a name")
        if any(w in n.lower() for w in OUT_OF_SCOPE):
            raise ValueError("%s: field force sizing, territory design and MSL deployment are out of scope. Use the commercial or medical function plugin (not installed today)." % n)
        if not _named(f.get("head")):
            findings.append((n, "head: [GAP] (a named person states this function's capacity)"))
        names.append(n)
    ids = set()
    export = []
    complete = True
    for st in steps:
        sid = _s(st.get("id"))
        if not sid:
            raise ValueError("every step needs an id")
        if any(w in sid.lower() for w in OUT_OF_SCOPE):
            raise ValueError("%s: field force sizing, territory design and MSL deployment are out of scope." % sid)
        if sid in ids:
            findings.append((sid, "duplicate step id"))
        ids.add(sid)
        demand = st.get("demand") or {}
        cap = st.get("capacity") or {}
        for fn in list(demand) + list(cap):
            if fn not in names:
                findings.append((sid, "function %r is not in the function list" % fn))
        for fn in names:
            if fn in demand:
                d = _num(demand[fn], "%s demand %s" % (sid, fn))
                if fn not in cap or cap[fn] is None:
                    findings.append((sid, "%s: capacity: [GAP] (demand %g %s has no stated capacity)" % (fn, d, doc["unit"])))
                    complete = False
                else:
                    c = _num(cap[fn], "%s capacity %s" % (sid, fn))
                    if d > c:
                        findings.append((sid, "%s: over-allocated, demand %g exceeds capacity %g %s" % (fn, d, c, doc["unit"])))
            elif fn in cap and cap[fn] is not None:
                _num(cap[fn], "%s capacity %s" % (sid, fn))
        if not cap:
            findings.append((sid, "capacity: [GAP] (the Navigator sequence check stores nothing without one)"))
            complete = False
        deps = st.get("depends_on") or []
        export.append({"id": sid, "depends_on": list(deps), "capacity": cap})
    for st in steps:
        for d in st.get("depends_on") or []:
            if _s(d) not in ids:
                findings.append((_s(st.get("id")), "depends_on %r is not a step in the plan" % d))
    return findings, (export if complete else None)


def main(argv):
    if len(argv) not in (2, 3):
        print("usage: capacity_plan.py plan.json [sequence_export.json]", file=sys.stderr)
        return 2
    try:
        findings, export = check(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError, AttributeError, TypeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    if len(argv) == 3:
        if export is None:
            print("export: not written; at least one step has no capacity [GAP]")
        else:
            json.dump({"steps": export}, open(argv[2], "w", encoding="utf-8"), indent=2)
            print("export: written for sequence_check")
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
