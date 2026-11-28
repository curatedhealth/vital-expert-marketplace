#!/usr/bin/env python3
"""Apply team-chosen analog erosion curves to a team baseline. Never supplies a curve, a horizon or a loss-of-exclusivity point.

Input JSON:
{"asset","unit","brand_lead","legal_confirmed_by",
 "baseline":[{"period","value"}],            # team's own period labels, in order
 "loe_period":"<a label from the baseline>", "loe_stated_by":"<name>",
 "curves":[{"name","chosen_by","source","retained":[0.8,0.5]}]}   # retained[k] = share of baseline kept k periods after the loss-of-exclusivity period (k=0 is that period)
Periods past the end of a curve are [GAP]: not extrapolated, not in totals.
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refuses (no baseline, no stated loss-of-exclusivity point, a curve with no chooser, a curve outside 0 to 1, malformed input).
"""
import json
import sys


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def parse(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    base = doc.get("baseline")
    if not isinstance(base, list) or not base:
        raise ValueError("no baseline. The team supplies the baseline; the script does not forecast one.")
    labels = []
    for r in base:
        if not isinstance(r, dict) or not str(r.get("period") or "").strip() or not _num(r.get("value")) or r["value"] < 0:
            raise ValueError("every baseline row needs a period label and a non-negative number")
        labels.append(str(r["period"]))
    if len(set(labels)) != len(labels):
        raise ValueError("baseline period labels must be unique")
    loe = str(doc.get("loe_period") or "").strip()
    if not loe:
        raise ValueError("no loss-of-exclusivity period. Legal states it; the script does not compute or recall it.")
    if loe not in labels:
        raise ValueError("loss-of-exclusivity period %r is not a baseline period label" % loe)
    if not str(doc.get("loe_stated_by") or "").strip():
        raise ValueError("the loss-of-exclusivity period has no named stater. The script does not accept an unattributed point.")
    curves = doc.get("curves")
    if not isinstance(curves, list) or not curves:
        raise ValueError("no erosion curve. The team chooses analog curves; the script supplies none.")
    for c in curves:
        if not isinstance(c, dict) or not str(c.get("name") or "").strip():
            raise ValueError("every curve needs a name")
        if not str(c.get("chosen_by") or "").strip():
            raise ValueError("curve %r: a curve without a named chooser. The script does not accept an unattributed curve." % c.get("name"))
        ret = c.get("retained")
        if not isinstance(ret, list) or not ret or any(not _num(v) or v < 0 or v > 1 for v in ret):
            raise ValueError("curve %r: 'retained' must be a non-empty list of shares between 0 and 1" % c.get("name"))
    return labels, loe


def compute(doc):
    labels, loe = parse(doc)
    start = labels.index(loe)
    out = []
    for c in doc["curves"]:
        series, gaps, lost, total = [], [], 0.0, 0.0
        for i, row in enumerate(doc["baseline"]):
            v = row["value"]
            if i < start:
                series.append((row["period"], v)); total += v
                continue
            k = i - start
            if k < len(c["retained"]):
                e = v * c["retained"][k]
                series.append((row["period"], e)); lost += v - e; total += e
            else:
                series.append((row["period"], None)); gaps.append(row["period"])
        out.append({"name": c["name"], "series": series, "value_lost": lost, "total_covered": total, "gap_periods": gaps})
    return out


def lint(doc):
    parse(doc)
    f = []
    for field in ("brand_lead", "legal_confirmed_by"):
        if not str(doc.get(field) or "").strip():
            f.append((field, "%s: [GAP]" % field))
    for r in compute(doc):
        if r["gap_periods"]:
            f.append((r["name"], "curve ends before the series: periods %s are [GAP] and left out of totals" % ", ".join(r["gap_periods"])))
    for c in doc["curves"]:
        if not str(c.get("source") or "").strip():
            f.append((c["name"], "source: [GAP]"))
    return f


def main(argv):
    if len(argv) != 2:
        print("usage: erosion_apply.py erosion-input.json", file=sys.stderr)
        return 2
    try:
        doc = json.load(open(argv[1], encoding="utf-8"))
        results = compute(doc)
        findings = lint(doc)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print("Loss-of-exclusivity period %s, stated by %s. The script did not compute it." % (doc["loe_period"], doc["loe_stated_by"]))
    for r in results:
        print("Curve %s (an analog the team chose; a scenario, not a prediction):" % r["name"])
        for p, v in r["series"]:
            print("  %s: %s" % (p, "[GAP]" if v is None else round(v, 6)))
        print("  value lost over covered periods: %s" % round(r["value_lost"], 6))
    print("No curve is recommended. The brand lead decides.")
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
