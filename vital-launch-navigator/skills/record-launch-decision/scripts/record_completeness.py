#!/usr/bin/env python3
"""Check a launch decision record for completeness against the field table of the shared decision record standard (02).

Checks presence and shape only. It never evaluates content, never supplies a value, never marks a record signed.

Input JSON:
{"settings": {"set_by": "<name>", "premortem_gates": ["<gate code>", ...], "red_team_gates": ["<gate code>", ...]},
 "record": {...see templates/record-input.json...}}

The settings are the team's. The script refuses (exit 2) without them, and refuses a weight with no named setter or a record that claims to be signed.
Exit 0: no findings (status: prepared for signature). Exit 1: findings listed (status: blocked). Exit 2: refuses.
"""
import json
import sys

GATE_WORDS = ("Pass", "Conditional", "Hold", "Escalate")
NAV_WORDS = ("Proceed", "Investigate first", "Handle it internally")
TYPES = ("gate decision", "strategy revision", "war room decision")
OPTION_KINDS = ("chosen", "alternative", "do nothing", "defer")
GROUP_WORDS = ("committee", "panel", "board", "council", "forum")
AI_NAMES = ("ai", "agent", "model", "claude", "skill", "assistant", "bot", "script", "tool")


def _s(v):
    return str(v).strip() if v is not None else ""


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _is_group(name):
    low = _s(name).lower().replace("/", " ").replace(",", " ")
    tokens = set(low.split())
    return ";" in _s(name) or "and" in tokens or any(w in tokens for w in GROUP_WORDS)


def _is_ai(name):
    return _s(name).lower() in AI_NAMES


def _need(rec, where, field, out):
    if not _s(rec.get(field)):
        out.append((where, "%s: [GAP]" % field))


def check_settings(doc):
    st = doc.get("settings") if isinstance(doc, dict) else None
    if not isinstance(st, dict):
        raise ValueError("settings missing: the team's gates for a pre-mortem and a red team, and who set them, are required. No defaults are supplied.")
    if not _s(st.get("set_by")):
        raise ValueError("settings.set_by missing: a named person must have set the pre-mortem and red-team gate lists.")
    for k in ("premortem_gates", "red_team_gates"):
        v = st.get(k)
        if not isinstance(v, list) or any(not _s(x) for x in v):
            raise ValueError("settings.%s must be a list the team entered (an explicitly empty list is allowed). No default is supplied." % k)
    return st


def check(doc):
    """Return a list of (where, message). Raises ValueError to refuse."""
    st = check_settings(doc)
    rec = doc.get("record")
    if not isinstance(rec, dict):
        raise ValueError("input needs a 'record' object")
    if rec.get("signed") or _s(rec.get("signature_status")).lower() == "signed":
        raise ValueError("the record claims to be signed. This skill prepares for signature and never records a signature.")
    out = []

    ident = rec.get("identity") or {}
    for f in ("decision_id", "version"):
        _need(ident, "identity", f, out)
    dtype = _s(ident.get("decision_type"))
    if dtype not in TYPES:
        out.append(("identity", "decision_type: [GAP] (one of %s)" % ", ".join(TYPES)))
    is_gate = dtype == "gate decision"
    gate = _s(ident.get("gate_code"))
    if is_gate and not gate:
        out.append(("identity", "gate_code: [GAP] (required for a gate decision)"))

    frame = rec.get("frame") or {}
    for f in ("statement", "scope", "out_of_scope", "why_now"):
        _need(frame, "frame", f, out)

    dr = rec.get("decision_rights") or {}
    decide = dr.get("decide")
    if isinstance(decide, list):
        out.append(("decision rights", "decide must be exactly one named person, not a list"))
        decide = None
    if not _s(decide):
        out.append(("decision rights", "decide: [GAP]"))
    elif _is_group(decide) or _is_ai(decide):
        out.append(("decision rights", "decide must be one named person, not a group or a tool: %r" % decide))
    for f in ("advise", "inform", "implement"):
        if not dr.get(f):
            out.append(("decision rights", "%s: [GAP]" % f))
    _need(dr, "decision rights", "reversibility", out)

    opts = rec.get("options") or []
    kinds = {_s(o.get("kind")) for o in opts if isinstance(o, dict)}
    for k in OPTION_KINDS:
        if k not in kinds:
            out.append(("options", "no option of kind %r" % k))

    crit = rec.get("criteria") or []
    if not crit:
        out.append(("criteria", "criteria: [GAP]"))
    names = set()
    for i, c in enumerate(crit, 1):
        label = "criterion %d" % i
        if not _s(c.get("name")):
            out.append((label, "name: [GAP]"))
            continue
        names.add(_s(c["name"]))
        if c.get("weight") not in (None, "") and not _s(c.get("weight_set_by")):
            raise ValueError("%s: a weight without a named setter. The weight is the team's; the script does not accept an unattributed weight." % label)
        if c.get("weight") in (None, ""):
            out.append((label, "weight: [GAP]"))
    scores = rec.get("scores") or []
    if not scores:
        out.append(("scores", "scores: [GAP]"))
    scored = set()
    for i, s in enumerate(scores, 1):
        label = "score %d" % i
        v = s.get("value")
        if not _s(s.get("by")):
            out.append((label, "scored by: [GAP] (a named person scores)"))
        elif _is_ai(s.get("by")):
            out.append((label, "scored by a tool; people score, AI never scores"))
        if not (isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 10):
            out.append((label, "value must be a whole number from 1 to 10"))
        scored.add(_s(s.get("criterion")))
    for n in sorted(names - scored):
        out.append(("scores", "no score for criterion %r" % n))
    ev = rec.get("evidence") or []
    if not ev:
        out.append(("evidence", "evidence: [GAP]"))
    for i, e in enumerate(ev, 1):
        if not _s(e.get("source")):
            out.append(("evidence %d" % i, "source: [GAP]"))

    for f in ("choice", "rationale"):
        _need(rec, "choice", f, out)
    verdict = _s(rec.get("verdict"))
    if is_gate:
        if verdict not in GATE_WORDS:
            out.append(("verdict", "gate_verdict: [GAP] (one of %s)" % ", ".join(GATE_WORDS)))
    elif dtype in TYPES:
        if verdict not in NAV_WORDS:
            out.append(("verdict", "result: [GAP] (one of %s)" % ", ".join(NAV_WORDS)))
    if _s(rec.get("verdict_by")) and decide and _s(rec.get("verdict_by")) != _s(decide):
        out.append(("verdict", "verdict_by %r is not the Decide %r" % (rec.get("verdict_by"), decide)))
    if not _s(rec.get("verdict_by")):
        out.append(("verdict", "verdict_by: [GAP]"))

    p = rec.get("predicted") or {}
    lo, mid, hi = p.get("low"), p.get("mid"), p.get("high")
    if not (_num(lo) and _num(mid) and _num(hi)):
        out.append(("prediction", "range low, mid, high: [GAP] (numbers a person entered)"))
    elif not lo <= mid <= hi:
        out.append(("prediction", "range must satisfy low <= mid <= high"))
    for f in ("metric", "date"):
        _need(p, "prediction", f, out)
    cp = rec.get("confidence_pct")
    if not _num(cp):
        out.append(("confidence", "confidence_pct: [GAP]"))
    elif not 0 <= cp <= 100:
        out.append(("confidence", "confidence_pct must be a percent from 0 to 100"))

    if verdict == "Conditional":
        conds = rec.get("conditions") or []
        if not conds:
            out.append(("conditions", "a Conditional verdict needs conditions: [GAP]"))
        for i, c in enumerate(conds, 1):
            if not _s(c.get("text")) or not _s(c.get("owner")):
                out.append(("condition %d" % i, "text and owner: [GAP]"))

    ass = rec.get("assumptions") or []
    if not ass:
        out.append(("assumptions", "assumptions: [GAP]"))
    for i, a in enumerate(ass, 1):
        for f in ("text", "signal", "threshold", "owner"):
            if not _s(a.get(f)):
                out.append(("assumption %d" % i, "%s: [GAP]" % f))

    pm = rec.get("premortem") or []
    if gate and gate in st["premortem_gates"] and not pm:
        out.append(("premortem", "required at gate %s by the team's settings: [GAP]" % gate))
    for i, r in enumerate(pm, 1):
        for f in ("failure", "early_signal", "mitigation", "owner", "raised_by"):
            if not _s(r.get(f)):
                out.append(("premortem %d" % i, "%s: [GAP]" % f))
    rt = rec.get("red_team") or {}
    if gate and gate in st["red_team_gates"] and not rt:
        out.append(("red team", "required at gate %s by the team's settings: [GAP]" % gate))
    if rt:
        for f in ("team", "view", "response_by_decider"):
            _need(rt, "red team", f, out)

    bc = rec.get("bias_check") or {}
    if not _s(bc.get("result")):
        out.append(("bias check", "result: [GAP]"))
    elif _s(bc.get("result")).lower() == "clean":
        out.append(("bias check", "a bias check is never recorded as 'clean'; record what was found or not found"))

    diss = rec.get("dissent") or []
    if not diss:
        out.append(("dissent", "dissent: [GAP] (a name with a text, or a named 'none')"))
    for i, d in enumerate(diss, 1):
        if not _s(d.get("person_name")) or not _s(d.get("text")):
            out.append(("dissent %d" % i, "person_name and text: [GAP]"))

    j = rec.get("journal") or {}
    for f in ("most_confident", "most_worried", "chose_to_ignore", "would_change_mind"):
        _need(j, "journal", f, out)

    sg = rec.get("signers") or []
    names = [_s(x) for x in sg]
    if len(names) != 2 or any(not n for n in names):
        out.append(("signers", "exactly two named signers: [GAP]"))
    else:
        if names[0].lower() == names[1].lower():
            out.append(("signers", "the two signers must be distinct people"))
        if decide and _s(decide).lower() not in (n.lower() for n in names):
            out.append(("signers", "one signer must be the Decide %r" % decide))
        if any(_is_group(n) or _is_ai(n) for n in names):
            out.append(("signers", "a signer is a named person, not a committee or a tool"))
    return out


def main(argv):
    if len(argv) != 2:
        print("usage: record_completeness.py record.json", file=sys.stderr)
        return 2
    try:
        findings = check(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError, AttributeError, TypeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    print("signature_status: %s" % ("blocked" if findings else "prepared for signature"))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
