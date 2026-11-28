#!/usr/bin/env python3
"""Evaluate a team's signal rules on a team-supplied series. Never proposes a detector, limit, window or severity.

Input JSON:
{"safety_feeds": ["<feed names the team marks as safety>"],
 "rules": [{"rule_id","feed","kind":"series"|"event","detector":"point_beyond"|"m_of_n_beyond"|"run_same_side",
            "params":{"k":..,"m":..,"n":..},"limits":{"center":..,"sigma":..,"set_by":"<name>"},
            "severity":"watch"|"act"|"escalate","route":"commercial"|"pv","owner","response","arc":"arc1"|"arc2"|"none","assumption_link"}],
 "series": {"<feed>": [numbers]}, "baseline": {"<feed>": [numbers]}}
Detectors: point_beyond (k): a point more than k sigma from the center. m_of_n_beyond (m,n,k): m of the last n points more than k sigma
beyond the center on the same side. run_same_side (n): the last n points all on one side of the center.
Exit 0: no findings. Exit 1: findings. Exit 2: refuses (missing limits, parameters or setter; unknown detector; malformed input).
"""
import json
import sys

DETECTORS = {"point_beyond": ("k",), "m_of_n_beyond": ("m", "n", "k"), "run_same_side": ("n",)}
SEVERITIES = ("watch", "act", "escalate")


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def hits(rule, xs):
    c, s = rule["limits"]["center"], rule["limits"]["sigma"]
    p, d = rule["params"], rule["detector"]
    out = []
    for t in range(len(xs)):
        if d == "point_beyond":
            ok = abs(xs[t] - c) > p["k"] * s
        elif d == "m_of_n_beyond":
            if t + 1 < p["n"]:
                continue
            w = xs[t + 1 - p["n"]:t + 1]
            ok = sum(1 for x in w if x > c + p["k"] * s) >= p["m"] or sum(1 for x in w if x < c - p["k"] * s) >= p["m"]
        else:
            if t + 1 < p["n"]:
                continue
            w = xs[t + 1 - p["n"]:t + 1]
            ok = all(x > c for x in w) or all(x < c for x in w)
        if ok:
            out.append(t)
    return out


def validate(rule):
    rid = str(rule.get("rule_id") or "").strip()
    if not rid:
        raise ValueError("every rule needs a rule_id")
    kind = rule.get("kind")
    if kind not in ("series", "event"):
        raise ValueError("%s: kind must be 'series' or 'event'" % rid)
    if kind == "series":
        d = rule.get("detector")
        if d not in DETECTORS:
            raise ValueError("%s: detector %r is not one of %s; the team picks one, there is no default" % (rid, d, sorted(DETECTORS)))
        p = rule.get("params") or {}
        for k in DETECTORS[d]:
            if not _num(p.get(k)) or p[k] <= 0:
                raise ValueError("%s: parameter %r is missing; the team sets it, there is no default" % (rid, k))
        lim = rule.get("limits") or {}
        if not _num(lim.get("center")) or not _num(lim.get("sigma")) or lim["sigma"] <= 0:
            raise ValueError("%s: limits (center, sigma) are missing; the team supplies them from its own baseline, there is no default" % rid)
        if not str(lim.get("set_by") or "").strip():
            raise ValueError("%s: limits have no named setter" % rid)
    return rid


def evaluate(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("rules"), list) or not doc["rules"]:
        raise ValueError("input needs a non-empty 'rules' list")
    seen, findings, res = set(), [], {"hits": {}, "false_alarms": {}, "logged_by_hand": []}
    safety = {str(f).lower() for f in doc.get("safety_feeds") or []}
    series, base = doc.get("series") or {}, doc.get("baseline") or {}
    for r in doc["rules"]:
        rid = validate(r)
        if rid in seen:
            raise ValueError("duplicate rule_id %s" % rid)
        seen.add(rid)
        route = r.get("route")
        if route not in ("commercial", "pv"):
            findings.append((rid, "route must be 'commercial' or 'pv'"))
        is_safety = str(r.get("feed") or "").lower() in safety
        if is_safety and route != "pv":
            findings.append((rid, "safety feed %r must be routed to pv (read-only pointer), not given a commercial rule" % r.get("feed")))
        if route == "pv":
            if r.get("severity") or r.get("response") or r.get("arc") not in (None, "", "none"):
                findings.append((rid, "pv pointer row carries no commercial severity, response or arc"))
            continue
        if r.get("severity") not in SEVERITIES:
            findings.append((rid, "severity must be one of %s" % ", ".join(SEVERITIES)))
        for f in ("owner", "response"):
            if not str(r.get(f) or "").strip():
                findings.append((rid, "%s: [GAP]" % f))
        if r.get("arc") not in ("arc1", "arc2", "none"):
            findings.append((rid, "arc must be arc1, arc2 or none"))
        if r["kind"] == "event":
            res["logged_by_hand"].append(rid)
            continue
        feed = r.get("feed")
        if feed not in series:
            findings.append((rid, "no series supplied for feed %r" % feed))
        else:
            res["hits"][rid] = hits(r, series[feed])
        if feed not in base:
            findings.append((rid, "no baseline supplied for feed %r: false-alarm count not computed" % feed))
        else:
            res["false_alarms"][rid] = len(hits(r, base[feed]))
    res["findings"] = findings
    return res


def main(argv):
    if len(argv) != 2:
        print("usage: signal_rules_eval.py rules.json", file=sys.stderr)
        return 2
    try:
        res = evaluate(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for rid, h in res["hits"].items():
        print("%s hits at periods: %s; false alarms on baseline: %s" % (rid, h, res["false_alarms"].get(rid, "n/a")))
    for rid in res["logged_by_hand"]:
        print("%s: event rule, logged by hand with the signal log entry" % rid)
    for w, m in res["findings"]:
        print("%s: %s" % (w, m))
    print("findings: %d" % len(res["findings"]))
    return 1 if res["findings"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
