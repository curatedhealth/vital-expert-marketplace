#!/usr/bin/env python3
"""Lint a launch organization charter. Checks structure only; never names a lead, picks an option or supplies a required-function list.

Input JSON:
{"sponsor": "<name>",
 "required_functions": ["<function>", ...], "required_functions_set_by": "<name>",
 "criteria": {"items": [...], "set_by": "<name>"},
 "chosen_option": {"option": "<text>", "decided_by": "<name>"},
 "mandate": "<text>",
 "lead": {"name": "<name>", "reports_to": "<name>"},
 "decision_rights": {"strategy": "decide|recommend|none", "resourcing": "...", "staffing": "..."},
 "decision_rights_note": {"text": "<reason>", "by": "<name>"} | null,
 "roster": [{"function": "<function>", "person": "<name>", "prior_launch_experience": true|false|null}],
 "global_local_split": "<text>",
 "links": {"decision_rights_matrix": "<pointer>", "forum_calendar": "<pointer>"},
 "exclusions": "<free text, not scanned>"}

Exit 0: no findings. Exit 1: findings (listed, each a [GAP] or a mismatch).
Exit 2: refuses (no sponsor, no team-set required-function list with a setter, or content on field force sizing, territory design or MSL deployment).
"""
import json
import re
import sys

EXCLUDED = (
    (re.compile(r"field[- ]?force", re.I), "field force sizing"),
    (re.compile(r"territor(?:y|ies)", re.I), "territory design"),
    (re.compile(r"\bmsls?\b|medical science liaison", re.I), "MSL deployment"),
)
RIGHTS = ("decide", "recommend", "none")
GROUP_WORDS = (";", " and ", "committee", "panel", "team")


def _strings(node, skip=()):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in skip:
                continue
            yield from _strings(v, skip)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v, skip)
    elif isinstance(node, str):
        yield node


def _blank(v):
    return not str(v or "").strip()


def lint(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    if _blank(doc.get("sponsor")):
        raise ValueError("no sponsor. The skill stops without a named executive sponsor.")
    rf = doc.get("required_functions")
    if not isinstance(rf, list) or not rf or any(_blank(f) for f in rf):
        raise ValueError("no required_functions list. The script supplies none; the team sets which functions the core team needs.")
    if _blank(doc.get("required_functions_set_by")):
        raise ValueError("required_functions has no named setter (required_functions_set_by).")
    for text in _strings(doc, skip=("exclusions",)):
        for pat, label in EXCLUDED:
            if pat.search(text):
                raise ValueError("out of scope: %s. This plugin does not cover field force sizing, territory design or MSL deployment; ask the commercial or medical function plugin." % label)
    findings = []
    crit = doc.get("criteria") or {}
    if not crit.get("items"):
        findings.append(("criteria", "criteria: [GAP] the team has not set criteria"))
    if _blank(crit.get("set_by")):
        findings.append(("criteria", "criteria setter: [GAP]"))
    ch = doc.get("chosen_option") or {}
    if _blank(ch.get("option")):
        findings.append(("decision", "chosen option: [GAP] the sponsor has not decided"))
    if _blank(ch.get("decided_by")):
        findings.append(("decision", "decided by: [GAP]"))
    elif str(ch["decided_by"]).strip() != str(doc["sponsor"]).strip():
        findings.append(("decision", "decided by %r is not the sponsor %r" % (ch["decided_by"], doc["sponsor"])))
    if _blank(doc.get("mandate")):
        findings.append(("mandate", "mandate: [GAP]"))
    lead = doc.get("lead") or {}
    for f in ("name", "reports_to"):
        if _blank(lead.get(f)):
            findings.append(("lead", "lead %s: [GAP]" % f))
    rights = doc.get("decision_rights") or {}
    for area in ("strategy", "resourcing", "staffing"):
        v = rights.get(area)
        if _blank(v):
            findings.append(("decision rights", "%s: [GAP]" % area))
        elif v not in RIGHTS:
            findings.append(("decision rights", "%s: %r is not one of %s" % (area, v, ", ".join(RIGHTS))))
    note = doc.get("decision_rights_note")
    note_ok = isinstance(note, dict) and not _blank(note.get("text")) and not _blank(note.get("by"))
    for area in ("resourcing", "staffing"):
        if rights.get(area) in ("recommend", "none") and not note_ok:
            findings.append(("decision rights", "launch lead does not decide %s and no reason is recorded by a named person (FM-OG-1)" % area))
    roster = doc.get("roster") or []
    by_fn = {}
    for r in roster:
        by_fn.setdefault(str(r.get("function") or "").strip().lower(), []).append(r)
    for fn in rf:
        rows = by_fn.get(str(fn).strip().lower())
        if not rows:
            findings.append(("roster", "%s: [GAP] no roster row" % fn))
            continue
        for r in rows:
            person = str(r.get("person") or "").strip()
            if not person:
                findings.append(("roster", "%s: person [GAP]" % fn))
            elif any(w in person.lower() for w in GROUP_WORDS):
                findings.append(("roster", "%s: one named person required, not a group: %r" % (fn, person)))
            if r.get("prior_launch_experience") is None:
                findings.append(("roster", "%s: prior-launch experience [GAP]" % fn))
    if _blank(doc.get("global_local_split")):
        findings.append(("global-local split", "global-local split: [GAP]"))
    links = doc.get("links") or {}
    for k in ("decision_rights_matrix", "forum_calendar"):
        if _blank(links.get(k)):
            findings.append(("links", "%s: [GAP]" % k))
    return findings


def main(argv):
    if len(argv) != 2:
        print("usage: charter_lint.py charter.json", file=sys.stderr)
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
