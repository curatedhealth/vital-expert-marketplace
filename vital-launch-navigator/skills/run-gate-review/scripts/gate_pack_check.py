#!/usr/bin/env python3
"""Check that a gate pack has every item the team listed. Checks presence only; never evaluates content, scores, or gives a verdict.

Input JSON:
{"settings": {"set_by": "<name>", "required_items": ["criteria", "scorecard", ...], "premortem_gates": [...], "red_team_gates": [...]},
 "gate": {"code", "decision_on_the_table", "decider", "panel": [...], "framework_ref",
          "pack": {"<item>": {"present": true, "ref": "<where it lives>"}},
          "scores_locked_before_discussion": true|false|null,
          "verdict": null|"Pass"|"Conditional"|"Hold"|"Escalate", "verdict_by": "<name>",
          "dissent": {"person_name", "text"},
          "conditions": [{"action", "owner", "closure_evidence", "deadline_set_by_team"}]}}

The settings are the team's. The script refuses (exit 2) without them, and refuses a verdict attributed to a tool.
Exit 0: no findings. Exit 1: findings listed. Exit 2: refuses.
"""
import json
import sys

VERDICTS = ("Pass", "Conditional", "Hold", "Escalate")
GROUP_WORDS = ("committee", "panel", "board", "council", "forum")
AI_NAMES = ("ai", "agent", "model", "claude", "skill", "assistant", "bot", "script", "tool")


def _s(v):
    return str(v).strip() if v is not None else ""


def _is_group(name):
    tokens = set(_s(name).lower().replace("/", " ").replace(",", " ").split())
    return ";" in _s(name) or "and" in tokens or any(w in tokens for w in GROUP_WORDS)


def _is_ai(name):
    return _s(name).lower() in AI_NAMES


def check_settings(doc):
    st = doc.get("settings") if isinstance(doc, dict) else None
    if not isinstance(st, dict):
        raise ValueError("settings missing: the team's pack items, its pre-mortem and red-team gates, and who set them are required. No defaults are supplied.")
    if not _s(st.get("set_by")):
        raise ValueError("settings.set_by missing: a named person must have set the team's lists.")
    items = st.get("required_items")
    if not isinstance(items, list) or not items or any(not _s(x) for x in items):
        raise ValueError("settings.required_items must be the non-empty list of pack items the team requires. The script does not supply a list.")
    for k in ("premortem_gates", "red_team_gates"):
        v = st.get(k)
        if not isinstance(v, list) or any(not _s(x) for x in v):
            raise ValueError("settings.%s must be a list the team entered (an explicitly empty list is allowed). No default is supplied." % k)
    return st


def check(doc):
    """Return (findings, summary). Raises ValueError to refuse."""
    st = check_settings(doc)
    g = doc.get("gate")
    if not isinstance(g, dict):
        raise ValueError("input needs a 'gate' object")
    if _s(g.get("verdict_by")) and _is_ai(g.get("verdict_by")):
        raise ValueError("a verdict is attributed to a tool. The decider gives the verdict; the skill never does.")
    out = []
    code = _s(g.get("code"))
    if not code:
        out.append(("gate", "code: [GAP]"))
    if not _s(g.get("decision_on_the_table")):
        out.append(("gate", "decision on the table: [GAP] (a gate with no decision is a status meeting)"))
    decider = g.get("decider")
    if isinstance(decider, list) or not _s(decider):
        out.append(("gate", "decider: [GAP] (one named person)"))
        decider = None
    elif _is_group(decider) or _is_ai(decider):
        out.append(("gate", "decider must be one named person, not a group or a tool: %r" % decider))
    panel = g.get("panel") or []
    if not panel or any(not _s(p) for p in panel):
        out.append(("gate", "named panel: [GAP]"))
    if not _s(g.get("framework_ref")):
        out.append(("gate", "gate framework reference: [GAP] (design-gate-framework output)"))

    required = list(dict.fromkeys(_s(x) for x in st["required_items"]))
    if code and code in st["premortem_gates"] and "premortem" not in required:
        required.append("premortem")
    if code and code in st["red_team_gates"] and "red_team" not in required:
        required.append("red_team")
    pack = g.get("pack") if isinstance(g.get("pack"), dict) else {}
    for item in required:
        entry = pack.get(item)
        if not isinstance(entry, dict) or entry.get("present") is not True:
            out.append(("pack", "%s: [GAP] (listed by the team, not present)" % item))
        elif not _s(entry.get("ref")):
            out.append(("pack", "%s: present but no pointer to where it lives: [GAP]" % item))

    locked = g.get("scores_locked_before_discussion")
    if locked is None:
        out.append(("scores", "independent scores locked before discussion: [GAP]"))
    elif locked is not True:
        out.append(("scores", "independent scores locked before discussion: no"))

    verdict = g.get("verdict")
    if verdict not in (None, ""):
        if verdict not in VERDICTS:
            out.append(("verdict", "verdict must be one of %s" % ", ".join(VERDICTS)))
        if not _s(g.get("verdict_by")):
            out.append(("verdict", "verdict_by: [GAP]"))
        elif decider and _s(g.get("verdict_by")) != _s(decider):
            out.append(("verdict", "verdict_by %r is not the decider %r" % (g.get("verdict_by"), decider)))
        if locked is not True:
            out.append(("verdict", "a verdict was entered before scores were locked"))
        d = g.get("dissent") or {}
        if not _s(d.get("person_name")) or not _s(d.get("text")):
            out.append(("dissent", "dissent line: [GAP] (a name with a text, or a named 'none')"))
        if verdict == "Conditional":
            conds = g.get("conditions") or []
            if not conds:
                out.append(("conditions", "a Conditional verdict needs a remediation register: [GAP]"))
            for i, c in enumerate(conds, 1):
                for f in ("action", "owner", "closure_evidence", "deadline_set_by_team"):
                    if not _s(c.get(f)):
                        out.append(("condition %d" % i, "%s: [GAP]" % f))
    n_open = len(g.get("conditions") or [])
    summary = "gate %s decision on the table: %s; independent scores locked: %s; open conditions: %d" % (
        code or "[GAP]", _s(g.get("decision_on_the_table")) or "[GAP]", "yes" if locked is True else "no", n_open)
    return out, summary


def main(argv):
    if len(argv) != 2:
        print("usage: gate_pack_check.py gate.json", file=sys.stderr)
        return 2
    try:
        findings, summary = check(json.load(open(argv[1], encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError, AttributeError, TypeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print(summary)
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
