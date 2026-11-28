#!/usr/bin/env python3
"""Check a readiness gap register. Checks structure and consistency only; never ranks, picks an option, names an owner or sets a bar.

Input JSON:
{"bars": {"<dimension>": n}, "bars_set_by": "<name>",
 "gaps": [{"id", "dimension", "score": n, "scored_by", "outcome_when_closed", "options": [...],
           "chosen_option", "chosen_by", "owner", "status": "open|assigned|accepted|closed",
           "closure_evidence", "critical_path": true|false, "escalated_to", "accepted_by"}]}
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refused: no team-set bars, a gap on a dimension with no bar, or malformed input.
"""
import json
import sys

STATUSES = ("open", "assigned", "accepted", "closed")
ACTIVITY_WORDS = ("approved", "completed", "delivered", "prepared", "reviewed", "submitted", "signed off", "finalized", "finalised", "done")


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _named(v):
    return isinstance(v, str) and v.strip() != ""


def check(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    bars = doc.get("bars")
    if not isinstance(bars, dict) or not bars or not _named(doc.get("bars_set_by")):
        raise ValueError("bars and bars_set_by are required. The team's bar comes from the team; the script supplies none.")
    for d, b in bars.items():
        if not _num(b):
            raise ValueError("bar for %r must be a number" % d)
    gaps = doc.get("gaps")
    if not isinstance(gaps, list) or not gaps:
        raise ValueError("gaps must be a non-empty list")
    findings, ids = [], set()
    for i, g in enumerate(gaps, 1):
        if not isinstance(g, dict):
            raise ValueError("gap %d is not an object" % i)
        gid = str(g.get("id") or "").strip()
        if not gid:
            raise ValueError("gap %d needs an id" % i)
        if g.get("dimension") not in bars:
            raise ValueError("%s: dimension %r has no team bar" % (gid, g.get("dimension")))
        if not _num(g.get("score")):
            raise ValueError("%s: score must be a number a named person entered" % gid)
        if g.get("status") not in STATUSES:
            raise ValueError("%s: status must be one of %s" % (gid, ", ".join(STATUSES)))
        if gid in ids:
            findings.append((gid, "duplicate gap id"))
        ids.add(gid)
        if not _named(g.get("scored_by")):
            findings.append((gid, "scored_by: [GAP]"))
        if g["score"] >= bars[g["dimension"]]:
            findings.append((gid, "score is not below the team's bar for %s; this is not a gap by the team's own rule" % g["dimension"]))
        text = str(g.get("outcome_when_closed") or "").strip()
        if not text:
            findings.append((gid, "outcome when closed: [GAP]"))
        elif any(text.lower().startswith(w) or (" " + w) in text.lower()[:40] for w in ACTIVITY_WORDS):
            findings.append((gid, "closure reads as an activity; state what will be observably true (FM-G2)"))
        opts = [str(o).lower() for o in (g.get("options") or [])]
        if not opts:
            findings.append((gid, "options: [GAP]"))
        else:
            if not any("accept" in o for o in opts):
                findings.append((gid, "option set lacks 'accept the gap'"))
            if not any("delay" in o for o in opts):
                findings.append((gid, "option set lacks 'delay'"))
        chosen = g.get("chosen_option")
        if _named(chosen):
            if chosen not in (g.get("options") or []):
                findings.append((gid, "chosen option is not in the option set"))
            if not _named(g.get("chosen_by")):
                findings.append((gid, "chosen_by: [GAP] (a person chooses, not the tool)"))
        elif g["status"] != "open":
            findings.append((gid, "status %s but no chosen option" % g["status"]))
        if g["status"] in ("assigned", "closed") and not _named(g.get("owner")):
            findings.append((gid, "cannot be marked %s without a named owner" % g["status"]))
        elif not _named(g.get("owner")):
            findings.append((gid, "owner: [GAP]"))
        if g["status"] == "accepted" and not _named(g.get("accepted_by")):
            findings.append((gid, "acceptance of the gap needs a recorded decision with a named person (FM-G3)"))
        if g["status"] == "closed" and not g.get("closure_evidence"):
            findings.append((gid, "closed without closure evidence: [GAP]"))
        if g.get("critical_path") is True and not _named(g.get("escalated_to")):
            findings.append((gid, "critical-path blocker with no named escalation forum: [GAP]"))
    return {"gaps": len(gaps), "with_named_owner": sum(1 for g in gaps if _named(g.get("owner"))), "findings": findings}


def main(argv):
    if len(argv) != 2:
        print("usage: gap_register_check.py gaps.json", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            res = check(json.load(fh))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print("%d gaps, %d with a named owner, %d findings" % (res["gaps"], res["with_named_owner"], len(res["findings"])))
    for where, msg in res["findings"]:
        print("%s: %s" % (where, msg))
    return 1 if res["findings"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
