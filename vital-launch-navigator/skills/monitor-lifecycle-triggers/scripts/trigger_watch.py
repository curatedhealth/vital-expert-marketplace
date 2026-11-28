#!/usr/bin/env python3
"""Evaluate a lifecycle trigger watch list against limits the team set.

The script never supplies a limit, a window or a severity. It states whether a team-set limit is crossed; a person decides what to do.
Rows use the one signal rule grammar (rule_id, metric, detector, limit, window, severity, response, arc, route, assumption_link).

Input JSON:
{"triggers":[{"rule_id","asset","metric","detector":"threshold_above|threshold_below|event","limit","limit_set_by","window",
              "severity":"watch|act|escalate","response":{"owner","forum"},"arc","route":"commercial|pv","source","assumption_link"}],
 "readings":{"<rule_id>":[v1, v2, ...]}            threshold rules, oldest first
          or {"<rule_id>":{"occurred":true|false}}  event rules}
Exit 0: every trigger evaluated, none crossed, no gaps.
Exit 1: at least one trigger crossed or a gap is listed (a person looks at it).
Exit 2: refuses (a limit, window or setter missing; unknown detector or route; a safety metric on the commercial route; malformed input).
"""
import json
import sys

DETECTORS = ("threshold_above", "threshold_below", "event")
ROUTES = ("commercial", "pv")
SEVERITIES = ("watch", "act", "escalate")
SAFETY_WORDS = ("adverse", "safety", "pharmacovigil", "side effect", "icsr", "label evaluation")


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _text(x):
    return str(x or "").strip()


def evaluate(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("triggers"), list) or not doc["triggers"]:
        raise ValueError("input needs a non-empty 'triggers' list")
    readings = doc.get("readings") or {}
    if not isinstance(readings, dict):
        raise ValueError("'readings' must be an object keyed by rule_id")
    rows, crossed, gaps, pointers = [], [], [], []
    seen = set()
    for t in doc["triggers"]:
        rid = _text(t.get("rule_id"))
        if not rid:
            raise ValueError("every trigger needs a rule_id")
        if rid in seen:
            raise ValueError("duplicate rule_id %r" % rid)
        seen.add(rid)
        route = _text(t.get("route"))
        if route not in ROUTES:
            raise ValueError("%s: route must be one of %s; a missing route is not defaulted" % (rid, ", ".join(ROUTES)))
        metric = _text(t.get("metric"))
        if not metric:
            raise ValueError("%s: metric missing" % rid)
        asset = _text(t.get("asset")) or "[GAP]"
        if route == "pv":
            extras = [k for k in ("limit", "window", "severity", "response", "detector") if t.get(k) not in (None, "", {})]
            if extras:
                raise ValueError("%s: a pv pointer row carries no commercial %s; safety signals belong to the pharmacovigilance process" % (rid, "/".join(extras)))
            pointers.append(rid)
            rows.append({"rule_id": rid, "asset": asset, "metric": metric, "state": "pointer only (pharmacovigilance process)"})
            continue
        low = metric.lower()
        if any(w in low for w in SAFETY_WORDS):
            raise ValueError("%s: metric %r reads as a safety signal; route it to pv as a read-only pointer" % (rid, metric))
        det = _text(t.get("detector"))
        if det not in DETECTORS:
            raise ValueError("%s: detector must be one of %s" % (rid, ", ".join(DETECTORS)))
        row = {"rule_id": rid, "asset": asset, "metric": metric, "detector": det}
        if det != "event":
            if not _num(t.get("limit")):
                raise ValueError("%s: no limit entered. The script supplies no default limit." % rid)
            if not _text(t.get("limit_set_by")):
                raise ValueError("%s: a limit without a named setter. The script does not accept an unattributed limit." % rid)
            w = t.get("window")
            if not isinstance(w, int) or isinstance(w, bool) or w < 1:
                raise ValueError("%s: window (consecutive periods, whole number of at least 1) must be entered by the team" % rid)
            row.update(limit=t["limit"], limit_set_by=_text(t["limit_set_by"]), window=w)
        sev = _text(t.get("severity"))
        if sev not in SEVERITIES:
            gaps.append((rid, "severity: [GAP] (team sets watch, act or escalate)"))
        resp = t.get("response") or {}
        if not _text(resp.get("owner")):
            gaps.append((rid, "response owner: [GAP]"))
        if not _text(t.get("source")):
            gaps.append((rid, "source of the feed or rule: [GAP]"))
        row.update(severity=sev or "[GAP]", owner=_text(resp.get("owner")) or "[GAP]")
        rd = readings.get(rid)
        if det == "event":
            if not isinstance(rd, dict) or not isinstance(rd.get("occurred"), bool):
                gaps.append((rid, "reading: [GAP] (event rows need occurred true or false)"))
                row["state"] = "not evaluated"
            else:
                row["state"] = "crossed" if rd["occurred"] else "not crossed"
        else:
            if not isinstance(rd, list) or not rd or not all(_num(v) for v in rd):
                gaps.append((rid, "reading: [GAP]"))
                row["state"] = "not evaluated"
            elif len(rd) < row["window"]:
                gaps.append((rid, "fewer readings than the team window: [GAP]"))
                row["state"] = "not evaluated"
            else:
                tail = rd[-row["window"]:]
                hit = all(v > row["limit"] for v in tail) if det == "threshold_above" else all(v < row["limit"] for v in tail)
                row["state"] = "crossed" if hit else "not crossed"
                row["latest"] = rd[-1]
        if row["state"] == "crossed":
            crossed.append(rid)
        rows.append(row)
    return {"rows": rows, "crossed": crossed, "gaps": gaps, "pointers": pointers}


def main(argv):
    if len(argv) != 2:
        print("usage: trigger_watch.py watchlist.json", file=sys.stderr)
        return 2
    try:
        res = evaluate(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for r in res["rows"]:
        print("%s (%s): %s" % (r["rule_id"], r["asset"], r["state"]))
    for where, msg in res["gaps"]:
        print("%s: %s" % (where, msg))
    print("crossed: %d; gaps: %d; pointers: %d" % (len(res["crossed"]), len(res["gaps"]), len(res["pointers"])))
    return 1 if (res["crossed"] or res["gaps"]) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
