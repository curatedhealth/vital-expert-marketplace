#!/usr/bin/env python3
"""Weighted-sum ranking of portfolio options on numbers people entered. Supplies no weight, score, scale, value or sensitivity step; never recommends an option.

Input JSON:
{"decision_name","portfolio_lead","finance_owner",
 "scale":{"min","max","set_by"},
 "sensitivity":{"weight_change_fraction":0..1,"set_by"},
 "criteria":[{"id","weight","weight_set_by","higher_is_better":true}],
 "options":[{"id","scores":{"<criterion id>":{"score","scored_by"}},"value_range":{"p10","p50","p90","set_by"}}]}
Weighted score = sum(weight x score) / sum(weight), per option. Rank 1 = highest weighted score; equal scores share a rank.
Value rank (by the finance P50) is shown beside the score rank and is never blended with it.
Sensitivity: each weight is raised and lowered by the team's fraction, the weights renormalized, and any rank change listed.
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refuses (missing weight, score, scorer, scale, value range or setter; malformed input).
"""
import json
import sys


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _name(x):
    return bool(str(x or "").strip())


def parse(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    sc = doc.get("scale")
    if not isinstance(sc, dict) or not _num(sc.get("min")) or not _num(sc.get("max")) or sc["min"] >= sc["max"]:
        raise ValueError("scale needs numeric min < max, set by the team. The script has no default scale.")
    if not _name(sc.get("set_by")):
        raise ValueError("scale has no named setter")
    sen = doc.get("sensitivity")
    if not isinstance(sen, dict) or not _num(sen.get("weight_change_fraction")) or not (0 < sen["weight_change_fraction"] < 1):
        raise ValueError("sensitivity.weight_change_fraction must be a number between 0 and 1, chosen by the team. The script has no default step.")
    if not _name(sen.get("set_by")):
        raise ValueError("sensitivity step has no named setter")
    crit = doc.get("criteria")
    if not isinstance(crit, list) or len(crit) < 2:
        raise ValueError("at least two criteria, named by the team, are needed")
    ids = []
    for c in crit:
        cid = str(c.get("id") or "").strip()
        if not cid or cid in ids:
            raise ValueError("every criterion needs a unique id")
        ids.append(cid)
        if not _num(c.get("weight")) or c["weight"] <= 0:
            raise ValueError("criterion %r: weight is missing or not above zero. People set every weight; the script sets none." % cid)
        if not _name(c.get("weight_set_by")):
            raise ValueError("criterion %r: weight has no named setter" % cid)
        if c.get("higher_is_better") is not True:
            raise ValueError("criterion %r: the team must state higher_is_better true (re-score so a higher score is more attractive); the script does not invert scales" % cid)
    opts = doc.get("options")
    if not isinstance(opts, list) or len(opts) < 2:
        raise ValueError("at least two options, named by the team, are needed")
    oids = []
    for o in opts:
        oid = str(o.get("id") or "").strip()
        if not oid or oid in oids:
            raise ValueError("every option needs a unique id")
        oids.append(oid)
        for cid in ids:
            cell = (o.get("scores") or {}).get(cid)
            if not isinstance(cell, dict) or not _num(cell.get("score")):
                raise ValueError("option %r, criterion %r: no score. People score; the script scores nothing." % (oid, cid))
            if not (sc["min"] <= cell["score"] <= sc["max"]):
                raise ValueError("option %r, criterion %r: score outside the team's scale" % (oid, cid))
            if not _name(cell.get("scored_by")):
                raise ValueError("option %r, criterion %r: score has no named scorer" % (oid, cid))
        vr = o.get("value_range")
        if not isinstance(vr, dict) or not all(_num(vr.get(k)) for k in ("p10", "p50", "p90")):
            raise ValueError("option %r: value range (p10, p50, p90) missing. Finance supplies it; the script estimates none." % oid)
        if not (vr["p10"] <= vr["p50"] <= vr["p90"]):
            raise ValueError("option %r: needs p10 <= p50 <= p90 as entered by finance" % oid)
        if not _name(vr.get("set_by")):
            raise ValueError("option %r: value range has no named setter" % oid)
    return crit, opts, sc, sen["weight_change_fraction"]


def _scores(crit, opts, weights):
    tot = sum(weights.values())
    return {o["id"]: sum(weights[c["id"]] * o["scores"][c["id"]]["score"] for c in crit) / tot for o in opts}


def _ranks(vals):
    return {k: 1 + sum(1 for w in vals.values() if round(w, 9) > round(v, 9)) for k, v in vals.items()}


def compute(doc):
    crit, opts, sc, frac = parse(doc)
    w = {c["id"]: float(c["weight"]) for c in crit}
    base = _scores(crit, opts, w)
    rank = _ranks(base)
    vrank = _ranks({o["id"]: o["value_range"]["p50"] for o in opts})
    ties = sorted(k for k in rank if sum(1 for r in rank.values() if r == rank[k]) > 1)
    overlaps = []
    for i, a in enumerate(opts):
        for b in opts[i + 1:]:
            ra, rb = a["value_range"], b["value_range"]
            if ra["p10"] <= rb["p90"] and rb["p10"] <= ra["p90"]:
                overlaps.append((a["id"], b["id"]))
    changes = []
    for c in crit:
        for sign, label in ((1, "up"), (-1, "down")):
            w2 = dict(w)
            w2[c["id"]] = w[c["id"]] * (1 + sign * frac)
            r2 = _ranks(_scores(crit, opts, w2))
            moved = sorted(k for k in rank if r2[k] != rank[k])
            if moved:
                changes.append({"criterion": c["id"], "direction": label, "ranks": r2, "moved": moved})
    return {"weights_normalized": {k: v / sum(w.values()) for k, v in w.items()}, "scores": base, "rank": rank, "value_rank_p50": vrank,
            "ties": ties, "range_overlaps": overlaps, "rank_changes": changes}


def lint(doc):
    parse(doc)
    f = []
    if not _name(doc.get("portfolio_lead")):
        f.append(("portfolio_lead", "portfolio_lead: [GAP]"))
    if not _name(doc.get("finance_owner")):
        f.append(("finance_owner", "finance_owner: [GAP] (signs the value ranges)"))
    return f


def main(argv):
    if len(argv) != 2:
        print("usage: mcda_rank.py rank-input.json", file=sys.stderr)
        return 2
    try:
        doc = json.load(open(argv[1], encoding="utf-8"))
        r = compute(doc)
        findings = lint(doc)
    except (ValueError, OSError, json.JSONDecodeError, AttributeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print("Weighted scores on the team's weights and scores (arithmetic, not a recommendation):")
    for o in doc["options"]:
        k = o["id"]
        v = o["value_range"]
        print("  %s: score %s, score rank %s; value P10/P50/P90 %s/%s/%s, value rank (P50) %s" % (k, round(r["scores"][k], 6), r["rank"][k], v["p10"], v["p50"], v["p90"], r["value_rank_p50"][k]))
    if r["ties"]:
        print("Tied on score (both shown, none broken): %s" % ", ".join(r["ties"]))
    for a, b in r["range_overlaps"]:
        print("Value ranges overlap: %s and %s (the point values do not separate them)" % (a, b))
    if r["rank_changes"]:
        for c in r["rank_changes"]:
            print("Rank changes when weight of %s goes %s: %s" % (c["criterion"], c["direction"], ", ".join(c["moved"])))
    else:
        print("No rank changes under the team's weight step.")
    print("No option is recommended. The portfolio lead decides.")
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
