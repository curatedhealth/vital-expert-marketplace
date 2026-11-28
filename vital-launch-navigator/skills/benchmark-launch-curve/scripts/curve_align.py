#!/usr/bin/env python3
"""Time-align a launch's actuals with the analog curves the team chose, and report percent of peak and the gap.

The script never picks analogs, never supplies a minimum analog count, and never says why a launch is off its analogs.

Input JSON:
{"analog_set":{"selected_by","min_analogs"},
 "analogs":[{"id","selection_rationale","launch_t","peak_reached":true|false,"series":[{"t","value"}]}],
 "actual":{"launch_t","series":[{"t","value"}]}}
t is any whole-number period counter; the aligned period is t minus launch_t, so series that launched in different calendar periods line up.
Exit 0: every compared period sits inside the analog range and nothing is listed as a gap.
Exit 1: a period is outside the analog range or not compared (listed; a person reads them).
Exit 2: refuses (no named selector, no team minimum, an analog without a rationale, malformed series).
"""
import json
import statistics
import sys


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _text(x):
    return str(x or "").strip()


def _aligned(series, launch_t, label):
    if not _int(launch_t):
        raise ValueError("%s: launch_t must be a whole number entered by the team" % label)
    if not isinstance(series, list) or not series:
        raise ValueError("%s: series is empty" % label)
    out = {}
    for pt in series:
        if not _int(pt.get("t")) or not _num(pt.get("value")):
            raise ValueError("%s: every point needs a whole-number t and a numeric value" % label)
        a = pt["t"] - launch_t
        if a < 0:
            raise ValueError("%s: a point falls before launch (t %s, launch_t %s)" % (label, pt["t"], launch_t))
        if a in out:
            raise ValueError("%s: two points at aligned period %d" % (label, a))
        out[a] = pt["value"]
    return out


def align(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be an object")
    aset = doc.get("analog_set")
    if not isinstance(aset, dict) or not _text(aset.get("selected_by")):
        raise ValueError("analog_set.selected_by (a named person) is missing. The script does not pick analogs.")
    mn = aset.get("min_analogs")
    if not _int(mn) or mn < 1:
        raise ValueError("analog_set.min_analogs (whole number of at least 1) must be entered by the team. The script supplies no default.")
    analogs = doc.get("analogs")
    if not isinstance(analogs, list) or not analogs:
        raise ValueError("input needs a non-empty 'analogs' list chosen by the team")
    ids, series = set(), {}
    for a in analogs:
        aid = _text(a.get("id"))
        if not aid or aid in ids:
            raise ValueError("every analog needs a unique id")
        ids.add(aid)
        if not _text(a.get("selection_rationale")):
            raise ValueError("%s: selection_rationale missing. An analog enters only with a stated reason." % aid)
        if not isinstance(a.get("peak_reached"), bool):
            raise ValueError("%s: peak_reached must be true or false, stated by the team" % aid)
        series[aid] = _aligned(a.get("series"), a.get("launch_t"), aid)
    act = doc.get("actual")
    if not isinstance(act, dict):
        raise ValueError("input needs an 'actual' object")
    actual = _aligned(act.get("series"), act.get("launch_t"), "actual")
    peak = {a["id"]: max(series[a["id"]].values()) for a in analogs}
    reached = {a["id"]: a["peak_reached"] for a in analogs}
    rows, gaps, outside = [], [], []
    for p in sorted(actual):
        have = {aid: s[p] for aid, s in series.items() if p in s}
        censored = sorted(aid for aid, s in series.items() if p not in s and max(s) < p)
        row = {"aligned_period": p, "actual": actual[p], "n_analogs": len(have), "censored": censored}
        if len(have) < mn:
            row["state"] = "not compared"
            gaps.append(("period %d" % p, "fewer analogs (%d) than the team minimum (%d): not compared [GAP]" % (len(have), mn)))
            rows.append(row)
            continue
        vals = list(have.values())
        lo, hi, med = min(vals), max(vals), statistics.median(vals)
        row.update(analog_min=lo, analog_median=med, analog_max=hi, gap_abs=round(actual[p] - med, 6),
                   gap_pct=round((actual[p] - med) / med * 100, 1) if med != 0 else None)
        row["position"] = "below analog range" if actual[p] < lo else "above analog range" if actual[p] > hi else "within analog range"
        row["state"] = "compared"
        row["pct_of_peak"] = {aid: (round(v / peak[aid] * 100, 1) if peak[aid] != 0 else None) for aid, v in have.items()}
        row["peak_not_reached"] = sorted(aid for aid in have if not reached[aid])
        if row["position"] != "within analog range":
            outside.append("period %d" % p)
        rows.append(row)
    return {"rows": rows, "outside": outside, "gaps": gaps}


def main(argv):
    if len(argv) != 2:
        print("usage: curve_align.py curves.json", file=sys.stderr)
        return 2
    try:
        res = align(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError, AttributeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for r in res["rows"]:
        if r["state"] != "compared":
            print("period %d: actual %s, not compared (%d analogs)" % (r["aligned_period"], r["actual"], r["n_analogs"]))
            continue
        pct = "n/a" if r["gap_pct"] is None else "%s percent" % r["gap_pct"]
        print("period %d: actual %s vs analog median %s (gap %s), %s; n=%d; censored: %s" %
              (r["aligned_period"], r["actual"], r["analog_median"], pct, r["position"], r["n_analogs"], ", ".join(r["censored"]) or "none"))
    for where, msg in res["gaps"]:
        print("%s: %s" % (where, msg))
    print("outside analog range: %d; gaps: %d" % (len(res["outside"]), len(res["gaps"])))
    return 1 if (res["outside"] or res["gaps"]) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
