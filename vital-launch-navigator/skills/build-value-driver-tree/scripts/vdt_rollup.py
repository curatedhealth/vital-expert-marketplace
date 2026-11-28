#!/usr/bin/env python3
"""Roll up a value driver tree from numbers that named owners entered, and rank leaves by one-way swing.

The script computes arithmetic only. It never scores, never assigns a priority, never fills a missing number.

Input JSON:
{"value_target": {"name": "...", "unit": "..."},
 "strategy_lead": "<name>|null", "finance_owner": "<name>|null",
 "leaves": [{"id", "dimension", "lever", "name", "owner", "baseline", "target", "unit_impact",
             "low", "high", "source", "evidence_class"}]}
Impact of a leaf at a metric value v is (v - baseline) * unit_impact.
low and high are the metric values the team set for the low and high ends of the target.
Exit 0: no gaps. Exit 1: gaps listed. Exit 2: refuses (no ranges, bad numbers, or a priority/score field).
"""
import json
import sys

FORBIDDEN_KEYS = ("priority", "priority_score", "score", "rank", "weight")
NUM_FIELDS = ("baseline", "target", "unit_impact", "low", "high")


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def analyze(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("leaves"), list) or not doc["leaves"]:
        raise ValueError("input needs a non-empty 'leaves' list")
    seen = set()
    quantified = []
    gaps = []
    for leaf in doc["leaves"]:
        lid = str(leaf.get("id") or "").strip()
        if not lid:
            raise ValueError("every leaf needs an id")
        if lid in seen:
            raise ValueError("duplicate leaf id %r" % lid)
        seen.add(lid)
        for k in FORBIDDEN_KEYS:
            if k in leaf:
                raise ValueError("leaf %s carries %r. The script does not accept a priority or score; people decide priority." % (lid, k))
        for k in NUM_FIELDS:
            if not _blank(leaf.get(k)) and not _is_num(leaf.get(k)):
                raise ValueError("leaf %s: %s is not a number" % (lid, k))
        for k in ("owner", "source", "evidence_class", "dimension"):
            if _blank(leaf.get(k)):
                gaps.append((lid, "%s: [GAP]" % k))
        has_core = all(_is_num(leaf.get(k)) for k in ("baseline", "target", "unit_impact"))
        if not has_core:
            missing = [k for k in ("baseline", "target", "unit_impact") if not _is_num(leaf.get(k))]
            gaps.append((lid, "impact: [GAP] (missing %s)" % ", ".join(missing)))
            continue
        if not (_is_num(leaf.get("low")) and _is_num(leaf.get("high"))):
            raise ValueError("leaf %s has an impact but no team-set low and high. The script refuses to run without ranges." % lid)
        if leaf["low"] > leaf["high"]:
            raise ValueError("leaf %s: low is above high" % lid)
        u, b = leaf["unit_impact"], leaf["baseline"]
        at = lambda v: (v - b) * u
        i_low, i_high = at(leaf["low"]), at(leaf["high"])
        quantified.append({
            "id": lid, "dimension": leaf.get("dimension"), "lever": leaf.get("lever"), "owner": leaf.get("owner"),
            "impact": at(leaf["target"]), "impact_low": min(i_low, i_high), "impact_high": max(i_low, i_high),
            "swing": abs(i_high - i_low),
        })
    if not quantified:
        raise ValueError("no leaf is quantified with a range. The script refuses to run without team-set low and high.")
    branches = {}
    for q in quantified:
        key = q["dimension"] or "[GAP] dimension"
        b = branches.setdefault(key, {"impact": 0.0, "impact_low": 0.0, "impact_high": 0.0, "leaves": 0})
        b["impact"] += q["impact"]; b["impact_low"] += q["impact_low"]; b["impact_high"] += q["impact_high"]; b["leaves"] += 1
    ranked = sorted(quantified, key=lambda q: (-q["swing"], q["id"]))
    for n, q in enumerate(ranked, 1):
        q["swing_order"] = n
    if not str(doc.get("finance_owner") or "").strip():
        gaps.append(("tree", "finance_owner: [GAP] (dollar logic cannot be signed)"))
    if not str(doc.get("strategy_lead") or "").strip():
        gaps.append(("tree", "strategy_lead: [GAP] (structure cannot be validated)"))
    total = len(doc["leaves"])
    top = ranked[0]
    summary = "%d leaves quantified of %d; largest swing: %s (%.2f). Ordering by swing is arithmetic; people decide priority." % (len(quantified), total, top["id"], top["swing"])
    return {"summary": summary, "quantified": len(quantified), "total": total, "branches": branches,
            "swing_ranking": ranked, "gaps": gaps,
            "note": "Branch totals add leaf impacts as entered. The finance owner confirms the leaves are additive."}


def main(argv):
    if len(argv) != 2:
        print("usage: vdt_rollup.py tree.json", file=sys.stderr)
        return 2
    try:
        res = analyze(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print(res["summary"])
    print(json.dumps({k: res[k] for k in ("branches", "swing_ranking", "note")}, indent=2))
    for where, msg in res["gaps"]:
        print("%s: %s" % (where, msg))
    print("gaps: %d" % len(res["gaps"]))
    return 1 if res["gaps"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
