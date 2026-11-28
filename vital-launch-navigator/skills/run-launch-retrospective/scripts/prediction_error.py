#!/usr/bin/env python3
"""Median absolute percentage error of predicted mid versus actual, from decision records. Supplies no limit and scores no person.

Input JSON:
{"limits": {"min_records": <int >= 1>, "tolerance_pct": <number >= 0>, "set_by": "<name>"},
 "records": [{"id", "predicted_mid", "actual", "predicted_low": opt, "predicted_high": opt, "confidence_pct": opt}]}

Absolute percentage error = |predicted_mid - actual| / |actual| x 100 (method standard RR-6, [CHECK]: open gap, no external source).
A record with no actual is open ([GAP]); an actual of zero makes the error undefined ([GAP]). Neither is estimated.
If the usable records are fewer than the team's minimum, no median is reported.
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refuses (limits missing or without a named setter, or malformed input).
"""
import json
import statistics
import sys


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _check_limits(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    lim = doc.get("limits")
    if not isinstance(lim, dict):
        raise ValueError("no limits. The script supplies none; the team sets the minimum number of records and the tolerance.")
    mr = lim.get("min_records")
    if not _num(mr) or mr < 1 or int(mr) != mr:
        raise ValueError("limits.min_records missing or not a whole number of at least 1")
    tp = lim.get("tolerance_pct")
    if not _num(tp) or tp < 0:
        raise ValueError("limits.tolerance_pct missing or negative")
    if not str(lim.get("set_by") or "").strip():
        raise ValueError("limits have no named setter (set_by). The script does not accept unattributed limits.")
    recs = doc.get("records")
    if not isinstance(recs, list) or not recs:
        raise ValueError("input needs a non-empty 'records' list")
    ids = set()
    for r in recs:
        rid = str(r.get("id") or "").strip() if isinstance(r, dict) else ""
        if not rid:
            raise ValueError("every record needs an id")
        if rid in ids:
            raise ValueError("duplicate record id %r" % rid)
        ids.add(rid)
        cp = r.get("confidence_pct")
        if cp is not None and (not _num(cp) or not (0 <= cp <= 100)):
            raise ValueError("%s: confidence_pct must be a percent from 0 to 100" % rid)
    return lim, recs


def compute(doc):
    lim, recs = _check_limits(doc)
    findings, usable = [], []
    for r in recs:
        rid = str(r["id"])
        pm, act = r.get("predicted_mid"), r.get("actual")
        if pm is None:
            findings.append((rid, "predicted_mid: [GAP] no predicted mid on the record"))
        elif act is None:
            findings.append((rid, "actual: [GAP] record is open; close it before it counts"))
        elif not _num(pm) or not _num(act):
            raise ValueError("%s: predicted_mid and actual must be numbers" % rid)
        elif act == 0:
            findings.append((rid, "actual is zero: percentage error undefined, [GAP]"))
        else:
            usable.append((rid, abs(pm - act) / abs(act) * 100.0, r))
    out = {"usable": len(usable), "median_ape_pct": None, "outside_tolerance": [], "interval_hit_rate_pct": None, "mean_stated_confidence_pct": None, "per_record_ape_pct": {rid: round(a, 1) for rid, a, _ in usable}}
    if len(usable) < lim["min_records"]:
        findings.append(("records", "usable records %d is below the team's minimum %d; no median reported" % (len(usable), lim["min_records"])))
        return out, findings
    out["median_ape_pct"] = round(statistics.median(a for _, a, _ in usable), 1)
    out["outside_tolerance"] = [rid for rid, a, _ in usable if a > lim["tolerance_pct"]]
    ranged = [r for _, _, r in usable if _num(r.get("predicted_low")) and _num(r.get("predicted_high"))]
    if ranged:
        hits = sum(1 for r in ranged if r["predicted_low"] <= r["actual"] <= r["predicted_high"])
        out["interval_hit_rate_pct"] = round(100.0 * hits / len(ranged), 1)
        confs = [r["confidence_pct"] for r in ranged if r.get("confidence_pct") is not None]
        if len(confs) == len(ranged):
            out["mean_stated_confidence_pct"] = round(sum(confs) / len(confs), 1)
    return out, findings


def main(argv):
    if len(argv) != 2:
        print("usage: prediction_error.py prediction-input.json", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            out, findings = compute(json.load(fh))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print("usable records: %d" % out["usable"])
    if out["median_ape_pct"] is not None:
        print("median absolute percentage error: %.1f%%" % out["median_ape_pct"])
        print("records outside the team's tolerance: %s" % (", ".join(out["outside_tolerance"]) or "none"))
        if out["interval_hit_rate_pct"] is not None:
            print("recorded ranges that held: %.1f%%" % out["interval_hit_rate_pct"])
        if out["mean_stated_confidence_pct"] is not None:
            print("mean stated confidence on those records: %.1f%%" % out["mean_stated_confidence_pct"])
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
