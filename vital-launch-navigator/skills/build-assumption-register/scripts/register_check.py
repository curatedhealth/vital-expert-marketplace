#!/usr/bin/env python3
"""Check an assumption register for completeness. Checks structure only; never writes an assumption, a signpost or a threshold.

Input JSON:
{"min_count": <integer the team set>, "decider": "<name>|null",
 "assumptions": [{"id", "statement", "driver", "evidence_class", "evidence_basis", "important": true|false|null,
                  "vulnerable": true|false|null, "owner", "status",
                  "signposts": [{"text", "threshold", "threshold_set_by", "feed", "rule_ref"}],
                  "shaping_action", "hedging_action"}]}
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refuses (no team-set minimum count, a threshold with no setter, or malformed input).
"""
import json
import sys


def _blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def check(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("assumptions"), list) or not doc["assumptions"]:
        raise ValueError("input needs a non-empty 'assumptions' list")
    mc = doc.get("min_count")
    if not isinstance(mc, int) or isinstance(mc, bool) or mc < 1:
        raise ValueError("min_count is missing. The team sets the minimum number of assumptions; the script has no default.")
    findings, notes = [], []
    seen_ids, seen_stmt = set(), {}
    signpost_owners = {}
    wired = 0
    without_signpost = []
    for a in doc["assumptions"]:
        aid = str(a.get("id") or "").strip()
        if not aid:
            raise ValueError("every assumption needs an id")
        if aid in seen_ids:
            findings.append((aid, "duplicate assumption id"))
        seen_ids.add(aid)
        stmt = str(a.get("statement") or "").strip()
        if not stmt:
            findings.append((aid, "statement: [GAP]"))
        else:
            key = " ".join(stmt.lower().split())
            if key in seen_stmt:
                findings.append((aid, "same statement as %s" % seen_stmt[key]))
            seen_stmt[key] = aid
        for f in ("driver", "owner", "evidence_class", "evidence_basis"):
            if _blank(a.get(f)):
                findings.append((aid, "%s: [GAP]" % f))
        for f in ("important", "vulnerable"):
            if a.get(f) not in (True, False):
                findings.append((aid, "%s flag: [GAP]" % f))
        sps = a.get("signposts") or []
        if not sps:
            without_signpost.append(aid)
            findings.append((aid, "no signpost: cannot be marked monitored"))
        if a.get("status") == "monitored" and not sps:
            findings.append((aid, "status is monitored but no signpost is set"))
        for i, sp in enumerate(sps, 1):
            label = "%s signpost %d" % (aid, i)
            if _blank(sp.get("text")):
                findings.append((label, "text: [GAP]"))
                continue
            if not _blank(sp.get("threshold")) and _blank(sp.get("threshold_set_by")):
                raise ValueError("%s: a threshold with no named setter. The script does not accept an unattributed threshold." % label)
            if _blank(sp.get("threshold")):
                findings.append((label, "threshold: [GAP]"))
            if _blank(sp.get("feed")) or _blank(sp.get("rule_ref")):
                findings.append((label, "not instrumented: needs a feed and a signal rule reference"))
            else:
                if not _blank(sp.get("threshold")):
                    wired += 1
            signpost_owners.setdefault(" ".join(str(sp["text"]).lower().split()), []).append(aid)
        if a.get("important") is True and a.get("vulnerable") is True:
            if _blank(a.get("shaping_action")):
                findings.append((aid, "shaping action: [GAP]"))
            if _blank(a.get("hedging_action")):
                findings.append((aid, "hedging action: [GAP]"))
    for text, ids in signpost_owners.items():
        if len(set(ids)) > 1:
            notes.append("shared signpost %r serves %s" % (text, ", ".join(sorted(set(ids)))))
    if len(doc["assumptions"]) < mc:
        findings.append(("register", "%d assumptions; the team set a minimum of %d" % (len(doc["assumptions"]), mc)))
    if _blank(doc.get("decider")):
        findings.append(("register", "decider: [GAP] (acceptance at the gate cannot be recorded)"))
    counts = {"assumptions": len(doc["assumptions"]), "with_signpost": len(doc["assumptions"]) - len(without_signpost),
              "triggers_wired": wired, "without_signpost": without_signpost}
    return findings, notes, counts


def main(argv):
    if len(argv) != 2:
        print("usage: register_check.py register.json", file=sys.stderr)
        return 2
    try:
        findings, notes, counts = check(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print("%d assumptions; %d with a signpost; %d triggers wired" % (counts["assumptions"], counts["with_signpost"], counts["triggers_wired"]))
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    for n in notes:
        print("note: %s" % n)
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
