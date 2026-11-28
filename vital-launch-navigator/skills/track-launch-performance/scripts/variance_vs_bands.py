#!/usr/bin/env python3
"""Compare actuals with forecast bands the team froze. Never supplies a band, never pools bands, never classifies a launch.

Input JSON:
{"band_set":{"id","frozen_by","horizon"},
 "bands":[{"metric","period","low","mid","high","band_set_id"(optional)}],
 "actuals":[{"metric","period","value"}],
 "open_signals":["<rule_id>", ...] (optional, listed only),
 "pv_pointers":[{"metric","note"}] (optional, read-only rows, never compared)}
Exit 0: every actual sits inside its band and there are no gaps.
Exit 1: an actual is outside its band, or a band or actual is missing (listed; a person reads them).
Exit 2: refuses (no frozen band set, a band without low/mid/high in order, bands from two sets mixed, a safety metric compared as a commercial KPI).
"""
import json
import sys

SAFETY_WORDS = ("adverse", "safety", "pharmacovigil", "side effect", "icsr", "label evaluation")


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _text(x):
    return str(x or "").strip()


def compare(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be an object")
    bs = doc.get("band_set")
    if not isinstance(bs, dict) or not all(_text(bs.get(k)) for k in ("id", "frozen_by", "horizon")):
        raise ValueError("band_set needs id, frozen_by (a named person) and horizon. The script supplies no band.")
    bands = doc.get("bands")
    if not isinstance(bands, list) or not bands:
        raise ValueError("input needs a non-empty 'bands' list entered by the team")
    index = {}
    for b in bands:
        m, p = _text(b.get("metric")), _text(b.get("period"))
        if not m or not p:
            raise ValueError("every band needs a metric and a period")
        if any(w in m.lower() for w in SAFETY_WORDS):
            raise ValueError("%s: reads as a safety metric; route it to the pharmacovigilance process (read-only pointer), not a commercial band" % m)
        if _text(b.get("band_set_id")) and _text(b.get("band_set_id")) != _text(bs["id"]):
            raise ValueError("%s / %s: band from set %r mixed with set %r. Never pool bands with different thresholds or horizons." % (m, p, b.get("band_set_id"), bs["id"]))
        if not all(_num(b.get(k)) for k in ("low", "mid", "high")) or not (b["low"] <= b["mid"] <= b["high"]):
            raise ValueError("%s / %s: low, mid and high must be numbers entered by the team, in order" % (m, p))
        if (m, p) in index:
            raise ValueError("duplicate band for %s / %s" % (m, p))
        index[(m, p)] = b
    rows, gaps, outside, used = [], [], [], set()
    for a in doc.get("actuals") or []:
        m, p = _text(a.get("metric")), _text(a.get("period"))
        if any(w in m.lower() for w in SAFETY_WORDS):
            raise ValueError("%s: reads as a safety metric; route it to the pharmacovigilance process (read-only pointer)" % m)
        if not _num(a.get("value")):
            gaps.append(("%s / %s" % (m, p), "actual value: [GAP]"))
            continue
        b = index.get((m, p))
        if b is None:
            gaps.append(("%s / %s" % (m, p), "band: [GAP] (no team band for this metric and period; nothing compared)"))
            continue
        used.add((m, p))
        v = a["value"]
        pos = "below band" if v < b["low"] else "above band" if v > b["high"] else "within band"
        pct = round((v - b["mid"]) / b["mid"] * 100, 1) if b["mid"] != 0 else None
        row = {"metric": m, "period": p, "actual": v, "low": b["low"], "mid": b["mid"], "high": b["high"],
               "variance_abs": round(v - b["mid"], 6), "variance_pct": pct, "position": pos}
        if pct is None:
            row["note"] = "variance percent undefined: mid is 0"
        if pos != "within band":
            outside.append("%s / %s" % (m, p))
        rows.append(row)
    for key in index:
        if key not in used:
            gaps.append(("%s / %s" % key, "actual: [GAP]"))
    return {"band_set": bs["id"], "rows": rows, "outside": outside, "gaps": gaps,
            "open_signals": list(doc.get("open_signals") or []), "pv_pointers": list(doc.get("pv_pointers") or [])}


def main(argv):
    if len(argv) != 2:
        print("usage: variance_vs_bands.py performance.json", file=sys.stderr)
        return 2
    try:
        res = compare(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for r in res["rows"]:
        pct = "n/a" if r["variance_pct"] is None else "%s percent" % r["variance_pct"]
        print("%s / %s: actual %s vs mid %s (%s), %s" % (r["metric"], r["period"], r["actual"], r["mid"], pct, r["position"]))
    for where, msg in res["gaps"]:
        print("%s: %s" % (where, msg))
    for s in res["open_signals"]:
        print("open signal: %s" % s)
    for p in res["pv_pointers"]:
        print("pharmacovigilance pointer (not compared): %s" % p.get("metric"))
    print("outside band: %d; gaps: %d" % (len(res["outside"]), len(res["gaps"])))
    return 1 if (res["outside"] or res["gaps"]) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
