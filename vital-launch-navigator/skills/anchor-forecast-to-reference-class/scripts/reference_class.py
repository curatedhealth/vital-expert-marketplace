#!/usr/bin/env python3
"""Show where a value sits against a set of analog outcomes that people chose. Arithmetic only.

The script never selects analogs, never fetches data, and holds no uplift constant.

Input JSON:
{"min_n": <integer the team set>, "metric": "...", "value": <number under test, for example a P50>,
 "criteria_set_by": "<name>", "analogs_chosen_by": "<name>",
 "percentile_levels": [<optional, numbers 1 to 99 the team chose>],
 "analogs": [{"id", "forecast", "actual", "timepoint", "source"}]}
Ratio is actual / forecast. Error in percent is (actual / forecast - 1) * 100.
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refuses (no team-set minimum n, fewer analogs than that minimum, an analog with no source, or bad numbers).
"""
import json
import sys


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def pct(sorted_vals, p):
    """Linear-interpolation percentile (p in 0..100) of a sorted list."""
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * p / 100.0
    lo = int(k)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def rank_percent(sorted_vals, x):
    """Share of analog values at or below x, in percent."""
    return 100.0 * sum(1 for v in sorted_vals if v <= x) / len(sorted_vals)


def analyze(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("analogs"), list):
        raise ValueError("input needs an 'analogs' list")
    mn = doc.get("min_n")
    if not isinstance(mn, int) or isinstance(mn, bool) or mn < 1:
        raise ValueError("min_n is missing. The team sets the minimum number of analogs; the script has no default.")
    if len(doc["analogs"]) < mn:
        raise ValueError("%d analogs; the team set a minimum of %d. The script refuses a smaller set. It does not fetch or invent analogs." % (len(doc["analogs"]), mn))
    if not _is_num(doc.get("value")):
        raise ValueError("value (the number under test) is missing or not a number")
    findings = []
    ids, ratios, actuals = set(), [], []
    for a in doc["analogs"]:
        aid = str(a.get("id") or "").strip()
        if not aid:
            raise ValueError("every analog needs an id")
        if aid in ids:
            raise ValueError("duplicate analog id %r" % aid)
        ids.add(aid)
        if not str(a.get("source") or "").strip():
            raise ValueError("analog %s has no source. The script refuses an analog with no source." % aid)
        if not (_is_num(a.get("forecast")) and _is_num(a.get("actual"))):
            raise ValueError("analog %s: forecast and actual must be numbers" % aid)
        if a["forecast"] == 0:
            raise ValueError("analog %s: forecast is zero, so no ratio exists" % aid)
        if not str(a.get("timepoint") or "").strip():
            findings.append((aid, "timepoint: [GAP] (forecast error is only comparable at a stated timepoint)"))
        ratios.append(a["actual"] / a["forecast"])
        actuals.append(a["actual"])
    for f in ("criteria_set_by", "analogs_chosen_by", "metric"):
        if not str(doc.get(f) or "").strip():
            findings.append(("set", "%s: [GAP]" % f))
    tps = {str(a.get("timepoint") or "").strip() for a in doc["analogs"]}
    if len(tps - {""}) > 1:
        findings.append(("set", "analogs mix timepoints %s; do not pool them" % sorted(tps - {""})))
    rs, acts = sorted(ratios), sorted(actuals)
    out = {
        "n": len(rs),
        "ratio": {"min": rs[0], "p25": pct(rs, 25), "median": pct(rs, 50), "p75": pct(rs, 75), "max": rs[-1]},
        "error_percent": {"min": (rs[0] - 1) * 100, "median": (pct(rs, 50) - 1) * 100, "max": (rs[-1] - 1) * 100},
        "share_below_forecast_percent": 100.0 * sum(1 for r in rs if r < 1) / len(rs),
        "value_under_test": doc["value"],
        "value_percent_rank_among_analog_actuals": rank_percent(acts, doc["value"]),
    }
    lv = doc.get("percentile_levels")
    if lv:
        if not all(_is_num(p) and 0 < p < 100 for p in lv):
            raise ValueError("percentile_levels must be numbers between 1 and 99 that the team chose")
        out["ratio_at_team_levels"] = {str(p): pct(rs, p) for p in lv}
        out["value_times_ratio_at_team_levels"] = {str(p): doc["value"] * pct(rs, p) for p in lv}
        out["level_note"] = "Arithmetic at levels the team chose. It is not a recommended adjustment; people decide whether to apply any uplift."
    out["base_rate_words"] = ("Among %d analogs the team chose, %.0f%% finished below their own forecast; the median ratio of actual to forecast was %.2f."
                              % (out["n"], out["share_below_forecast_percent"], out["ratio"]["median"]))
    return out, findings


def main(argv):
    if len(argv) != 2:
        print("usage: reference_class.py analogs.json", file=sys.stderr)
        return 2
    try:
        out, findings = analyze(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print(out["base_rate_words"])
    print(json.dumps(out, indent=2))
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
