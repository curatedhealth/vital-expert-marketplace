#!/usr/bin/env python3
"""Lint a readiness scorecard definition. Checks structure only; never writes, suggests or defaults a weight, bar or level.

Input JSON:
{"launch_lead": "<name>|null", "accepted_by": "<name>|null", "cadence": "<text>|null",
 "scale": {"set_by": "<name>", "levels": [{"level": n, "label", "meaning", "source"}]},
 "dimensions": [{"id", "name", "owner", "owner_accepted": true|false, "outcome", "evidence": [...],
                 "weight": n, "weight_set_by", "bar": n, "bar_set_by", "gate": "<checkpoint>"}]}
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refused: no team-set scale, weights and bars to check against,
or a weight or bar with no named setter, or malformed input.
"""
import json
import sys

ACTIVITY_WORDS = ("approved", "completed", "delivered", "prepared", "reviewed", "submitted", "signed off", "finalized", "finalised", "started", "launched")


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _named(v):
    return isinstance(v, str) and v.strip() != ""


def lint(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("dimensions"), list) or not doc["dimensions"]:
        raise ValueError("input needs a non-empty 'dimensions' list")
    scale = doc.get("scale")
    if not (isinstance(scale, dict) and _named(scale.get("set_by")) and isinstance(scale.get("levels"), list) and scale["levels"]):
        raise ValueError("a team-set maturity scale (set_by, levels) is required. The script supplies no scale and no thresholds.")
    team_set = 0
    for i, d in enumerate(doc["dimensions"], 1):
        if not isinstance(d, dict):
            raise ValueError("dimension %d is not an object" % i)
        for f in ("weight", "bar"):
            if d.get(f) not in (None, ""):
                if not _num(d[f]):
                    raise ValueError("dimension %d: %s must be a number" % (i, f))
                if not _named(d.get(f + "_set_by")):
                    raise ValueError("dimension %d: a %s without a named setter. The script does not accept an unattributed %s." % (i, f, f))
        if d.get("weight") not in (None, "") and d.get("bar") not in (None, ""):
            team_set += 1
    if team_set == 0:
        raise ValueError("no dimension carries a team-set weight and bar. Nothing to check against; the script supplies none.")

    findings = []
    seen = set()
    for i, lv in enumerate(scale["levels"], 1):
        label = "scale level %d" % i
        if not _num(lv.get("level")):
            findings.append((label, "level number: [GAP]"))
        for f in ("label", "meaning"):
            if not _named(lv.get(f)):
                findings.append((label, "%s: [GAP]" % f))
        if not _named(lv.get("source")):
            findings.append((label, "source: [GAP] (which standard does this level come from?)"))
    nums = [lv.get("level") for lv in scale["levels"] if _num(lv.get("level"))]
    if len(set(nums)) != len(nums):
        findings.append(("scale", "duplicate level numbers"))
    for d in doc["dimensions"]:
        did = str(d.get("id") or "").strip()
        if not did:
            raise ValueError("every dimension needs an id")
        if did in seen:
            findings.append((did, "duplicate dimension id"))
        seen.add(did)
        if not _named(d.get("owner")):
            findings.append((did, "owner: [GAP]"))
        elif d.get("owner_accepted") is not True:
            findings.append((did, "owner has not accepted ownership (step 4)"))
        text = str(d.get("outcome") or "").strip()
        if not text:
            findings.append((did, "outcome statement: [GAP]"))
        else:
            low = text.lower()
            if any(low.startswith(w) or (" " + w) in low[:40] for w in ACTIVITY_WORDS):
                findings.append((did, "'ready' statement reads as an activity; rewrite as an observable outcome"))
        if not d.get("evidence"):
            findings.append((did, "evidence list: [GAP]"))
        if d.get("weight") in (None, ""):
            findings.append((did, "weight: [GAP]"))
        if d.get("bar") in (None, ""):
            findings.append((did, "bar: [GAP]"))
        if not _named(d.get("gate")):
            findings.append((did, "gate checkpoint: [GAP]"))
    ws = [d["weight"] for d in doc["dimensions"] if _num(d.get("weight"))]
    if len(ws) > 1 and len(set(ws)) == 1:
        findings.append(("weights", "all weights are equal; confirm in writing that the team chose equal weights on purpose (FM-D1)"))
    if not _named(doc.get("cadence")):
        findings.append(("cadence", "review cadence: [GAP]"))
    if not _named(doc.get("launch_lead")):
        findings.append(("launch_lead", "launch lead: [GAP]"))
    if not _named(doc.get("accepted_by")):
        findings.append(("accepted_by", "acceptance by the launch lead not recorded; the scorecard stays prepared, not accepted"))
    return findings


def main(argv):
    if len(argv) != 2:
        print("usage: scorecard_lint.py scorecard.json", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            findings = lint(json.load(fh))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
