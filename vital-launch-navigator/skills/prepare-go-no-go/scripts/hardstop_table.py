#!/usr/bin/env python3
"""Render the hard-stop table and go/no-go memo skeleton from team inputs. Contains no threshold, no default, and no verdict.

Input JSON:
{"decision_question": str, "decider": str,
 "markets": [{"market": str, "options": [str, ...]}],
 "hard_stops": [{"id": str, "text": str, "set_by": str, "state": "triggered"|"clear"|"unknown",
                 "state_evidence": [str, ...], "state_checked_by": str}],
 "plan_b": {"text": str, "named_by": str} | null,
 "pointers": {"pre_mortem": str|null, "red_team": str|null}}
Exit 0: memo rendered, no findings. Exit 1: memo rendered, findings listed on stderr.
Exit 2: refuses (malformed input, or a hard stop with no named setter).
"""
import json
import sys

STATES = ("triggered", "clear", "unknown")


def _s(v):
    return str(v or "").strip()


def validate(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    if not isinstance(doc.get("hard_stops"), list):
        raise ValueError("input needs a 'hard_stops' list (it may be empty; the memo then says no hard stops are defined)")
    ids = set()
    for h in doc["hard_stops"]:
        if not isinstance(h, dict):
            raise ValueError("every hard stop must be an object")
        hid = _s(h.get("id"))
        if not hid or not _s(h.get("text")):
            raise ValueError("every hard stop needs an id and a text")
        if hid in ids:
            raise ValueError("duplicate hard stop id %s" % hid)
        ids.add(hid)
        if not _s(h.get("set_by")):
            raise ValueError("hard stop %s has no named setter. The script does not accept an unattributed hard stop." % hid)
        if h.get("state") not in (None, "") and h.get("state") not in STATES:
            raise ValueError("hard stop %s: state must be one of %s" % (hid, ", ".join(STATES)))
    if doc.get("markets") is not None and not isinstance(doc["markets"], list):
        raise ValueError("'markets' must be a list")


def findings(doc):
    out = []
    if not _s(doc.get("decider")):
        out.append(("decider", "decider: [GAP]"))
    if not _s(doc.get("decision_question")):
        out.append(("decision question", "decision question: [GAP]"))
    hs = doc["hard_stops"]
    if not hs:
        out.append(("hard stops", "no hard stops defined; tell the decider first"))
    for h in hs:
        hid = _s(h.get("id"))
        st = h.get("state")
        if st in (None, ""):
            out.append((hid, "state: [GAP]"))
            continue
        if st in ("triggered", "clear") and not h.get("state_evidence"):
            out.append((hid, "state '%s' has no evidence listed: [GAP]" % st))
        if not _s(h.get("state_checked_by")):
            out.append((hid, "state_checked_by: [GAP]"))
    markets = doc.get("markets") or []
    if not markets:
        out.append(("markets", "no markets listed: [GAP]"))
    for m in markets:
        name = _s(m.get("market")) or "(unnamed market)"
        opts = " | ".join(_s(o).lower() for o in (m.get("options") or []))
        for need in ("hold", "withdraw"):
            if need not in opts:
                out.append((name, "options do not include '%s'" % need))
    pb = doc.get("plan_b")
    if not isinstance(pb, dict) or not _s(pb.get("text")):
        out.append(("plan B", "plan B: [GAP]"))
    elif not _s(pb.get("named_by")):
        out.append(("plan B", "plan B named_by: [GAP]"))
    ptr = doc.get("pointers") or {}
    for k, label in (("pre_mortem", "pre-mortem"), ("red_team", "red team")):
        if not _s(ptr.get(k)):
            out.append((label, "%s pointer: [GAP] (or the team records that it was not required)" % label))
    return out


def render(doc):
    hs = doc["hard_stops"]
    lines = []
    if not hs:
        lines.append("No hard stops defined. The decider is told this before anything else.")
    else:
        trig = sum(1 for h in hs if h.get("state") == "triggered")
        unk = sum(1 for h in hs if h.get("state") in (None, "", "unknown"))
        lines.append("Hard stops: %d defined, %d entered as triggered, %d not yet known." % (len(hs), trig, unk))
    lines += ["", "# Go/no-go memo (prepared for the decider)", "",
              "Decision question: %s" % (_s(doc.get("decision_question")) or "[GAP]"),
              "Decider: %s" % (_s(doc.get("decider")) or "[GAP]"), "", "## Hard stops", "",
              "| Id | Hard stop | Set by | State entered | Evidence | State checked by |", "|---|---|---|---|---|---|"]
    for h in hs:
        ev = "; ".join(_s(e) for e in (h.get("state_evidence") or [])) or "none"
        lines.append("| %s | %s | %s | %s | %s | %s |" % (_s(h["id"]), _s(h["text"]), _s(h["set_by"]),
                     _s(h.get("state")) or "[GAP]", ev, _s(h.get("state_checked_by")) or "[GAP]"))
    lines += ["", "## Options by market", "", "| Market | Options |", "|---|---|"]
    for m in doc.get("markets") or []:
        lines.append("| %s | %s |" % (_s(m.get("market")) or "[GAP]", "; ".join(_s(o) for o in (m.get("options") or [])) or "[GAP]"))
    pb = doc.get("plan_b") if isinstance(doc.get("plan_b"), dict) else {}
    ptr = doc.get("pointers") or {}
    lines += ["", "## Plan B", "", "%s (named by %s)" % (_s(pb.get("text")) or "[GAP]", _s(pb.get("named_by")) or "[GAP]"),
              "", "## Pointers", "", "- Pre-mortem: %s" % (_s(ptr.get("pre_mortem")) or "[GAP]"),
              "- Red team: %s" % (_s(ptr.get("red_team")) or "[GAP]"),
              "", "## Decision slot (left blank for the decider)", "", "Decision: ________    Decided by: ________", "",
              "Prepared, not signed. This memo contains no recommendation."]
    return "\n".join(lines)


def main(argv):
    if len(argv) != 2:
        print("usage: hardstop_table.py memo-input.json", file=sys.stderr)
        return 2
    try:
        doc = json.load(open(argv[1], encoding="utf-8"))
        validate(doc)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print(render(doc))
    f = findings(doc)
    for where, msg in f:
        print("%s: %s" % (where, msg), file=sys.stderr)
    print("findings: %d" % len(f), file=sys.stderr)
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
