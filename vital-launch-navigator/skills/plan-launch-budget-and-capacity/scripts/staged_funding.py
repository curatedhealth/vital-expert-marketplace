#!/usr/bin/env python3
"""Build a tranche table from gates and amounts the team entered. Sets no amount, releases nothing.

Input JSON:
{"sponsor": "<name>", "finance_owner": "<name>", "currency": "<team-stated>",
 "total_budget": <number, optional>,
 "gates": [{"id": "...", "name": "..."}],
 "tranches": [{"gate": "<gate id>", "amount": <number>, "release_rule": "<text>", "rule_set_by": "<name>"}]}
Exit 0: no findings. Exit 1: findings. Exit 2: refuses.
"""
import json
import sys

OUT_OF_SCOPE = ("field force", "territory", "territories", "msl")
AI_NAMES = ("ai", "agent", "model", "claude", "skill", "assistant", "bot", "script", "tool")


def _s(v):
    return str(v).strip() if v is not None else ""


def _named(who):
    return bool(_s(who)) and _s(who).lower() not in AI_NAMES


def check(doc):
    """Return (findings, table). Raises ValueError to refuse."""
    if not isinstance(doc, dict):
        raise ValueError("input must be an object")
    if not _named(doc.get("sponsor")) or not _named(doc.get("finance_owner")):
        raise ValueError("sponsor and finance_owner must be named people. No default is supplied.")
    if not _s(doc.get("currency")):
        raise ValueError("currency missing: the team states it. No default is supplied.")
    if doc.get("released") or doc.get("approved") or _s(doc.get("status")).lower() in ("released", "approved"):
        raise ValueError("the table claims a release or approval. The sponsor releases tranches; this skill prepares.")
    gates = doc.get("gates")
    tr = doc.get("tranches")
    if not isinstance(gates, list) or not gates:
        raise ValueError("gates missing: the team's gate list is required. The script adds none.")
    if not isinstance(tr, list) or not tr:
        raise ValueError("tranches missing: the team's amounts are required. The script adds none.")
    gate_ids = []
    for g in gates:
        gid = _s(g.get("id"))
        if not gid:
            raise ValueError("every gate needs an id")
        gate_ids.append(gid)
    findings = []
    table = []
    run = 0.0
    seen = set()
    for i, t in enumerate(tr, 1):
        label = "tranche %d" % i
        gid = _s(t.get("gate"))
        amt = t.get("amount")
        if isinstance(amt, bool) or not isinstance(amt, (int, float)) or amt < 0:
            raise ValueError("%s: amount must be a non-negative number the team entered" % label)
        if any(w in _s(t.get("release_rule")).lower() or w in gid.lower() for w in OUT_OF_SCOPE):
            raise ValueError("%s: field force sizing, territory design and MSL deployment are out of scope." % label)
        if gid not in gate_ids:
            findings.append((label, "gate %r is not in the gate list" % gid))
        if gid in seen:
            findings.append((label, "second tranche on gate %r (allowed only if the team intends it)" % gid))
        seen.add(gid)
        if not _s(t.get("release_rule")):
            findings.append((label, "release_rule: [GAP]"))
        if not _named(t.get("rule_set_by")):
            findings.append((label, "rule_set_by: [GAP] (a named person sets the release rule)"))
        run += float(amt)
        table.append({"gate": gid, "amount": amt, "cumulative": run})
    for gid in gate_ids:
        if gid not in seen:
            findings.append((gid, "no tranche: [GAP] (the team states a tranche, or states that none is planned)"))
    total = doc.get("total_budget")
    if total is not None:
        if isinstance(total, bool) or not isinstance(total, (int, float)) or total < 0:
            raise ValueError("total_budget must be a non-negative number the team entered")
        if abs(run - float(total)) > 1e-9:
            findings.append(("total", "tranches sum to %g but total_budget is %g" % (run, total)))
    return findings, table


def main(argv):
    if len(argv) != 2:
        print("usage: staged_funding.py funding.json", file=sys.stderr)
        return 2
    try:
        findings, table = check(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError, AttributeError, TypeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for row in table:
        print("gate %s: tranche %g, cumulative %g" % (row["gate"], row["amount"], row["cumulative"]))
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
