#!/usr/bin/env python3
"""Roll up readiness scores that named people entered. Computes only; never scores, never states a verdict.

The team sets the scale, the weights and the bar per dimension. This script supplies none of them: without them it exits 2.

Input JSON:
{"scale": {"min": n, "max": n, "set_by": "<name>"},
 "weights": {"<dimension>": n}, "weights_set_by": "<name>",
 "bars": {"<dimension>": n}, "bars_set_by": "<name>",
 "index_bar": n | null, "index_bar_set_by": "<name>" | null,
 "owners": {"<dimension>": "<name>"},
 "scores_locked_before_discussion": true | false,
 "scores": [{"dimension", "scorer_name", "score", "evidence_class": "M|V|O|H|none"}]}

Exit 0: roll-up printed, no data-quality findings. Exit 1: roll-up printed, findings listed. Exit 2: refused (missing team inputs or malformed input).
A dimension is "below the bar" when its median is lower than the team's bar for it.
"""
import json
import re
import statistics
import sys

EVIDENCE_CLASSES = ("M", "V", "O", "H", "none")
AI_TOKENS = {"ai", "model", "llm", "claude", "gpt", "assistant", "agent", "bot", "automated", "system", "script"}
FACTORS = (0.8, 0.9, 1.0, 1.1, 1.2)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _named(v):
    return isinstance(v, str) and v.strip() != ""


def _refuse_ai(name, where):
    tokens = set(re.split(r"[^a-z0-9]+", name.lower()))
    if tokens & AI_TOKENS:
        raise ValueError("%s: scorer %r looks like a tool or model. People score; AI never scores." % (where, name))


def rollup(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    scale = doc.get("scale")
    if not (isinstance(scale, dict) and _num(scale.get("min")) and _num(scale.get("max")) and scale["min"] < scale["max"] and _named(scale.get("set_by"))):
        raise ValueError("scale (min, max, set_by) is required and must come from the team. No default scale exists.")
    lo, hi = scale["min"], scale["max"]
    weights, bars = doc.get("weights"), doc.get("bars")
    if not isinstance(weights, dict) or not weights or not _named(doc.get("weights_set_by")):
        raise ValueError("weights and weights_set_by are required. No default weights exist.")
    if not isinstance(bars, dict) or not bars or not _named(doc.get("bars_set_by")):
        raise ValueError("bars and bars_set_by are required. No default bar exists.")
    for d, w in weights.items():
        if not _num(w) or w < 0:
            raise ValueError("weight for %r must be a number, zero or more" % d)
    if sum(weights.values()) <= 0:
        raise ValueError("weights sum to zero")
    for d, b in bars.items():
        if not _num(b) or not lo <= b <= hi:
            raise ValueError("bar for %r must be a number inside the team's scale" % d)
    if set(weights) != set(bars):
        raise ValueError("weights and bars must cover the same dimensions: %s" % sorted(set(weights) ^ set(bars)))
    index_bar = doc.get("index_bar")
    if index_bar is not None and (not _num(index_bar) or not _named(doc.get("index_bar_set_by"))):
        raise ValueError("index_bar needs a number and index_bar_set_by")
    scores = doc.get("scores")
    if not isinstance(scores, list) or not scores:
        raise ValueError("scores must be a non-empty list")
    by_dim, seen = {}, set()
    for i, s in enumerate(scores, 1):
        where = "score %d" % i
        if not isinstance(s, dict):
            raise ValueError("%s is not an object" % where)
        dim, who = s.get("dimension"), s.get("scorer_name")
        if dim not in weights:
            raise ValueError("%s: dimension %r has no team weight and bar" % (where, dim))
        if not _named(who):
            raise ValueError("%s: scorer_name must be a named person" % where)
        _refuse_ai(who, where)
        if not _num(s.get("score")) or not lo <= s["score"] <= hi:
            raise ValueError("%s: score must be a number inside the team's scale" % where)
        if s.get("evidence_class") not in EVIDENCE_CLASSES:
            raise ValueError("%s: evidence_class must be one of %s" % (where, ", ".join(EVIDENCE_CLASSES)))
        if (dim, who) in seen:
            raise ValueError("%s: a second score by %r for %r. Run one roll-up per round." % (where, who, dim))
        seen.add((dim, who))
        by_dim.setdefault(dim, []).append(s)

    findings = []
    owners = doc.get("owners") if isinstance(doc.get("owners"), dict) else {}
    if doc.get("scores_locked_before_discussion") is not True:
        findings.append(("scores", "not confirmed locked before discussion (FM-A1); record who confirmed"))
    dims = []
    for d in weights:
        entries = by_dim.get(d, [])
        owner = owners.get(d)
        if not _named(owner):
            findings.append((d, "owner: [GAP]"))
        if not entries:
            findings.append((d, "no score entered"))
            continue
        if _named(owner) and owner not in {e["scorer_name"] for e in entries}:
            findings.append((d, "no score by the named owner %s" % owner))
        for e in entries:
            if _named(owner) and e["scorer_name"] != owner:
                findings.append((d, "score by %s, who is not the named owner" % e["scorer_name"]))
            if e["evidence_class"] == "none":
                findings.append((d, "evidence: none (score by %s)" % e["scorer_name"]))
        vals = [e["score"] for e in entries]
        med = statistics.median(vals)
        dims.append({"dimension": d, "owner": owner if _named(owner) else "[GAP]", "n": len(vals), "median": med, "spread": max(vals) - min(vals),
                     "min": min(vals), "max": max(vals), "bar": bars[d], "weight": weights[d], "below_bar": med < bars[d],
                     "evidence_classes": sorted({e["evidence_class"] for e in entries})})
    if not dims:
        raise ValueError("no dimension has a score")

    def index(ws):
        tot = sum(ws[x["dimension"]] for x in dims)
        return sum(ws[x["dimension"]] * x["median"] for x in dims) / tot if tot > 0 else None

    base = index(weights)
    runs = []
    for x in dims:
        for f in FACTORS:
            ws = {y["dimension"]: weights[y["dimension"]] for y in dims}
            ws[x["dimension"]] = weights[x["dimension"]] * f
            v = index(ws)
            if v is not None:
                runs.append({"dimension": x["dimension"], "factor": f, "index": v})
    idx_vals = [r["index"] for r in runs]
    sens = {"factors": list(FACTORS), "index_min": min(idx_vals), "index_max": max(idx_vals),
            "below_bar_set_changes": False,
            "note": "The below-bar set depends on medians and the team's bars, not on weights. Weights move only the index."}
    if index_bar is not None:
        flags = {v < index_bar for v in idx_vals} | {base < index_bar}
        sens["index_below_team_bar_flips"] = len(flags) > 1
    weakest = min(x["median"] for x in dims)
    report = {"dimensions": dims, "below_bar": [x["dimension"] for x in dims if x["below_bar"]],
              "weakest": [x["dimension"] for x in dims if x["median"] == weakest], "weighted_index": base,
              "sensitivity": sens, "findings": ["%s: %s" % f for f in findings],
              "summary": "%d of %d dimensions below the team's bar; weakest shown on its own: %s" % (
                  sum(1 for x in dims if x["below_bar"]), len(dims), ", ".join(x["dimension"] for x in dims if x["median"] == weakest))}
    return report


def main(argv):
    if len(argv) != 2:
        print("usage: readiness_rollup.py scores.json", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            report = rollup(json.load(fh))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 1 if report["findings"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
