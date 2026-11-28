#!/usr/bin/env python3
"""Validate an IP exclusivity register (JSON). Deterministic, offline.

Usage: validate_register.py register.json [--pretty]
Exit 0 ok, 1 rule violation, 2 usage or file error.

Rules (engineering rules of this skill; none is a legal rule):
  E_UNKNOWN        the value "unknown" anywhere: absence is a GAP with missing + why_it_matters
  E_FTO_CONCLUSION text that states a freedom-to-operate, non-infringement or clearance conclusion (human only)
  E_FTO_FIELD      fto_opinion must be exactly "HUMAN ONLY"
  E_CLAIM_TYPE     claim type outside composition|method_of_use|formulation|process|other
  E_SOURCE         every family, ownership row and dispute needs a source entry or the marker [CHECK]
  E_OBLIGATION     an inherited licensor obligation needs type, detail and a source
  E_FM_UNRESOLVED  every failure mode screened; "triggered" needs register_ref; "not triggered" needs a reason
  E_GAP_FIELDS     every gap needs missing and why_it_matters
  E_QUESTIONS      at least one question for counsel
  E_MARKET         market other than US or EU
  E_SCHEMA         the register does not match templates/exclusivity-register.schema.json (jsonschema when installed;
                   otherwise the required keys only): failure_mode_screen, gaps, reviewer, search_scope_for_counsel,
                   options, decisions_needed, ranking_stability, pointers
  E_RECOMMENDATION a recommendation or verdict in text, or an option with recommended not false
  E_OPINION        a validity, enforceability, outcome or SPC-grant statement (counsel's) in text
  E_FILLED_MARKER  a [CHECK] or [GAP] marker followed by a value
  E_POINTER        report pointers must read CF-01.02.06.3.2:<path>
  E_LANDSCAPE      scope_statement must call the register a landscape and say it is not a freedom-to-operate report (C-R7)
  E_RULE_ID        a date under a date key (date, expiry, base_expiry, final_expiry, start, end, base_end, window_end) or in
                   effective_dates needs rule_ids (or rule / source) beside it (C-R10)
  E_CHECK_FED      a sentence that states a date together with wording tied to a disabled rule (blocked_phrases in
                   references/rules/exclusivity-rules.json, for example the NCE four-year date) (C-R11)
  E_GAP_BOUND      a sentence that carries a [GAP] or [CHECK] marker and bounds a date with it ("no later than", "not later
                   than", "at the latest", "ceiling", "outer limit", "at most") (C-R11)
  E_BOUND_ID       a sentence that bounds a date ("no later than", "ceiling", "outer limit" ...) without a rule or passage id
                   in it (C-R10)
  E_NEXT_SKILL     each next_skill entry names the skill and what it needs from this register (C-R17)
Failure-mode ids are read from references/failure-modes.md (IP-01 to IP-09), never hard-coded.
Output also carries status UNSIGNED until reviewer.name and reviewer.date are present.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA = HERE.parent / "templates" / "exclusivity-register.schema.json"
FM_FILE = HERE.parent / "references" / "failure-modes.md"
RULES_FILE = HERE.parent / "references" / "rules" / "exclusivity-rules.json"
ISO = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
DATE_KEYS = {"date", "expiry", "base_expiry", "final_expiry", "start", "end", "base_end", "window_end"}
BOUND = re.compile(r"\b(no\s+later\s+than|not\s+later\s+than|at\s+the\s+latest|ceiling|outer\s+limit|at\s+most)\b", re.I)
MARKER = re.compile(r"\[(GAP|CHECK)\]")
RULE_ID = re.compile(r"\b(?:US|EU|EP)-[A-Z0-9]+(?:-[A-Z0-9]+)+\b|\bVP-C-\d{3}\b|\bC-R\d+\b|\bAG-\d+\b")
CLAIM_TYPES = {"composition", "method_of_use", "formulation", "process", "other"}
REQUIRED = ["asset", "buyer_mode", "unit", "markets", "families", "ownership", "disputes", "search_scope_for_counsel",
            "failure_mode_screen", "gaps", "questions_for_counsel", "options", "decisions_needed", "ranking_stability",
            "fto_opinion", "reviewer", "pointers", "scope_statement", "effective_dates", "next_skill"]
POINTER = re.compile(r"^CF-01\.02\.06\.3\.2:\S+$")


def fm_ids(path=FM_FILE):
    """The failure-mode list is read from references/failure-modes.md so the validator and the reference never diverge."""
    return [m.group(1) for m in re.finditer(r"^\|\s*(IP-\d{2})\s*\|", Path(path).read_text(), re.M)]


FM_IDS = fm_ids()


def blocked_phrases(path=RULES_FILE):
    """Wording tied to each disabled rule, read from the rules file so the validator and the rules never diverge."""
    out = []
    for r in json.loads(Path(path).read_text())["rules"]:
        if r.get("status") != "VERIFIED":
            out += [(r["id"], re.compile(x, re.I)) for x in r.get("blocked_phrases", [])]
    return out


BLOCKED = blocked_phrases()


def sentences(text):
    return [x for x in re.split(r"(?<=[.!?])\s+|\n|\|", text) if x.strip()]
FTO_PATTERNS = [
    r"\b(is|are|remains?|appears?|seems?)\s+(free|clear|cleared)\s+to\s+operate\b",
    r"\bfree\s+to\s+operate\b(?!\s+(opinion|question|analysis|assessment))",
    r"\b(does|do|will)\s+not\s+infringe\b",
    r"\bnon-?infring(ing|ement)\b",
    r"\bno\s+(blocking|third[- ]party|infringement)\s+(patents?|risk)\b",
    r"\bno\s+risk\s+of\s+infringement\b",
    r"\bunencumbered\b",
    r"\bfreedom\s+to\s+operate\s+(exists|is\s+(clear|confirmed|established))\b",
    r"\bwe\s+(conclude|find)\s+that\b.{0,80}\b(infring|operate)",
    r"\bwithout\s+infring",
    r"\bclear(ed)?\s+(path\s+)?(to|for)\s+(launch|market|commerciali[sz]ation)\b",
]
OTHER_PATTERNS = [
    ("E_OPINION", r"\b(patent|claim|SPC|certificate)s?\s+(\w+\s+){0,3}(is|are|appears?|seems?)\s+(likely\s+)?(invalid|valid|unenforceable|enforceable)\b"),
    ("E_OPINION", r"\b(challenge|suit|litigation|IPR|PGR|opposition|petition|case|action|appeal|seller|buyer|sponsor|applicant|we)\s+(will|would|is\s+likely\s+to)\s+(likely\s+)?(win|lose|prevail|succeed|fail)\b"),
    ("E_OPINION", r"\bSPC\s+(will|would)\s+(be\s+)?(granted|refused|rejected)\b"),
    ("E_OPINION", r"\bopposition\s+(will|would)\s+(succeed|fail)\b"),
    ("E_RECOMMENDATION", r"\bwe\s+(recommend|advise|suggest)\b"),
    ("E_RECOMMENDATION", r"\b(should|must)\s+(acquire|buy|sign|proceed|walk\s+away|bid)\b"),
    ("E_RECOMMENDATION", r"\b(verdict|decision|recommendation)\s*[:=-]\s*(go|no-go|proceed|acquire|sign)\b"),
    ("E_FILLED_MARKER", r"\[(CHECK|GAP)\]\s*[:=]?\s*~?\d"),
]


class RuleError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, o


def dicts(o, path=""):
    if isinstance(o, dict):
        yield path or "(root)", o
        for k, v in o.items():
            yield from dicts(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from dicts(v, f"{path}[{i}]")


def has_source(x):
    s = x.get("source")
    return bool(s) and (s == "[CHECK]" or (isinstance(s, list) and all(e.get("ref") for e in s)))


def schema_errors(reg):
    try:
        import jsonschema
    except ImportError:
        return [("E_SCHEMA", f"missing key {k}") for k in REQUIRED if k not in reg]
    v = jsonschema.Draft202012Validator(json.loads(SCHEMA.read_text()))
    return [("E_SCHEMA", f"{'/'.join(str(p) for p in e.absolute_path) or '(root)'}: {e.message}") for e in v.iter_errors(reg)]


def run(reg):
    errs = schema_errors(reg)
    for m in reg.get("markets", []):
        if m not in ("US", "EU"):
            errs.append(("E_MARKET", f"market {m!r} is a [GAP]"))
    if reg.get("fto_opinion") != "HUMAN ONLY":
        errs.append(("E_FTO_FIELD", 'fto_opinion must be exactly "HUMAN ONLY"'))
    for p, v in walk(reg):
        if isinstance(v, str):
            if v.strip().lower() == "unknown":
                errs.append(("E_UNKNOWN", f"{p}: 'unknown' is rejected; record a GAP"))
            for rx in FTO_PATTERNS:
                if re.search(rx, v, re.I):
                    errs.append(("E_FTO_CONCLUSION", f"{p}: states or implies a freedom-to-operate conclusion; only counsel may"))
                    break
            for sent in sentences(v):
                if not ISO.search(sent):
                    continue
                for rid, rx in BLOCKED:
                    if rx.search(sent):
                        errs.append(("E_CHECK_FED", f"{p}: states a date with wording tied to disabled rule {rid}: {sent[:90]!r}"))
                        break
                if MARKER.search(sent) and BOUND.search(sent):
                    errs.append(("E_GAP_BOUND", f"{p}: a [GAP] or [CHECK] value bounds a date: {sent[:90]!r}"))
                elif BOUND.search(sent) and not RULE_ID.search(sent):
                    errs.append(("E_BOUND_ID", f"{p}: a bound on a date needs its rule or passage id: {sent[:90]!r}"))
            for code, rx in OTHER_PATTERNS:
                m = re.search(rx, v, re.I)
                # a question to counsel ("whether the patent is valid") is allowed; a statement is not
                if m and not (code == "E_OPINION" and re.search(r"\b(whether|if)\b", v[max(0, m.start() - 40):m.start()], re.I)):
                    errs.append((code, f"{p}: {v[:80]!r}"))
    for f in reg.get("families", []):
        for c in f.get("claim_types", []):
            if c not in CLAIM_TYPES:
                errs.append(("E_CLAIM_TYPE", f"family {f.get('id')}: {c!r}"))
        if not has_source(f):
            errs.append(("E_SOURCE", f"family {f.get('id')}: no source"))
    for o in reg.get("ownership", []):
        if not has_source(o):
            errs.append(("E_SOURCE", f"ownership {o.get('family')}: no source"))
        for ob in (o.get("license_in") or {}).get("obligations", []):
            if not (ob.get("type") and ob.get("detail") and ob.get("source")):
                errs.append(("E_OBLIGATION", f"family {o.get('family')}: obligation needs type, detail, source"))
    for d in reg.get("disputes", []):
        if not has_source(d):
            errs.append(("E_SOURCE", f"dispute {d.get('id')}: no source"))
    screened = {s.get("id"): s for s in reg.get("failure_mode_screen", [])}
    rows = {r.get("id") for r in reg.get("families", [])}
    for fm in FM_IDS:
        s = screened.get(fm)
        if not s or s.get("state") not in ("triggered", "not triggered", "cannot tell"):
            errs.append(("E_FM_UNRESOLVED", f"{fm}: not screened"))
        elif s["state"] == "triggered" and not s.get("register_ref"):
            errs.append(("E_FM_UNRESOLVED", f"{fm}: triggered without register_ref"))
        elif s["state"] == "not triggered" and not (s.get("dismissal") or "").strip():
            errs.append(("E_FM_UNRESOLVED", f"{fm}: 'not triggered' needs a written reason"))
        elif s["state"] == "cannot tell" and not s.get("gap"):
            errs.append(("E_FM_UNRESOLVED", f"{fm}: 'cannot tell' needs a gap entry"))
    for g in reg.get("gaps", []):
        if not (g.get("missing") and g.get("why_it_matters")):
            errs.append(("E_GAP_FIELDS", f"gap {g.get('field')}: needs missing and why_it_matters"))
    for i, o in enumerate(reg.get("options") or []):
        if isinstance(o, dict) and o.get("recommended") is not False:
            errs.append(("E_RECOMMENDATION", f"options[{i}]: recommended must be false"))
    for ptr in reg.get("pointers") or []:
        if not (isinstance(ptr, str) and POINTER.match(ptr)):
            errs.append(("E_POINTER", f"pointer {ptr!r} must read CF-01.02.06.3.2:<path>"))
    ss = reg.get("scope_statement") or ""
    if not (re.search(r"\blandscape\b", ss, re.I) and re.search(r"\bnot\s+a\s+freedom[- ]to[- ]operate\b", ss, re.I)):
        errs.append(("E_LANDSCAPE", "scope_statement must call the register a landscape and say it is not a freedom-to-operate report"))
    for path, obj in dicts(reg):
        dated = [k for k, v in obj.items() if k in DATE_KEYS and isinstance(v, str) and ISO.fullmatch(v.strip())]
        if dated and not (obj.get("rule_ids") or obj.get("rule") or obj.get("source")):
            errs.append(("E_RULE_ID", f"{path}: {', '.join(dated)} needs rule_ids beside it"))
    for i, n in enumerate(reg.get("next_skill") or []):
        if not (isinstance(n, dict) and n.get("skill") and (n.get("needs_from_this_register") or "").strip()):
            errs.append(("E_NEXT_SKILL", f"next_skill[{i}]: name the skill and what it needs from this register"))
    if not reg.get("questions_for_counsel"):
        errs.append(("E_QUESTIONS", "at least one question for counsel is required"))
    rv = reg.get("reviewer") or {}
    import sys as _sys
    _tp = str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools")
    if _tp not in _sys.path:
        _sys.path.insert(0, _tp)
    import stop_screen as _stop
    for _c, _m in _stop.errors(reg):
        errs.append((_c, _m))
    return {"errors": errs, "status": "SIGNED" if rv.get("name") and rv.get("date") else "UNSIGNED"}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        reg = json.loads(Path(args[0]).read_text())
    except Exception as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    out = run(reg)
    for c, m in out["errors"]:
        print(f"{c}: {m}", file=sys.stderr)
    print(json.dumps({"ok": not out["errors"], "status": out["status"], "error_count": len(out["errors"])}, indent=2 if "--pretty" in argv else None))
    return 1 if out["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
