#!/usr/bin/env python3
"""Validate an estimate.json of estimate-development-risk-and-timeline. Deterministic, offline.

Usage: validate_estimate.py estimate.json [--pretty]
Exit 0 ok, 1 rule violation, 2 usage or file error.

Checks (engineering rules of this skill; none is a published standard; reasons in references/grounding-register.md):
  E_SCHEMA          the file does not match templates/estimate.schema.json (jsonschema when installed; else required keys)
  E_FM_UNRESOLVED   every failure mode in references/failure-modes.md screened; triggered needs register_ref,
                    not triggered needs dismissal, cannot tell needs gap
  E_EU_POS          EU in markets but no gap entry for the EU approval probability, or a text gives an EU probability
  E_SINGLE_POINT    a single-point probability or timeline in text ("45% chance", "3 years to market"), or an
                    overall range with low == high and no gap that names the missing range
  E_RECOMMENDATION  a recommendation, verdict or decision in text, or an option with recommended true
  E_FILLED_MARKER   a [CHECK] or [GAP] marker followed by a value
  E_MERGED_US_EU    text that averages, combines or compares FDA and EMA timing
  E_SIGNED          final number signed without value, owner and date
  E_POINTER         report pointers must read CF-01.02.06.1.3:<path>
  E_RULE_ID         a scope limit or rule cited as an "owner ruling" instead of its rule id (B-R23)
  E_PASSAGE_ID      a passage id that is neither in this skill's register nor named in this skill's references (B-R21)
  E_ATTRITION_CLAIM a statement of where the benchmark loses most programs that names transitions other than the top
                    ones of the chosen stratum's attrition rank (B-R22)
  E_BENCHMARK_SCOPE a statement of what the benchmark rates assume, include or already reflect with no passage id in the
                    same sentence (B-R20)
  E_GAP_FEEDS       an adjustment whose bounds_source is [CHECK] or [GAP], or approval years given while the timeline
                    range is blocked (B-R18)
  E_DURATION_ROW    central reference blocked (no duration row chosen) without a gap and a decision naming the duration
                    row (B-R9)
  E_BOUNDS_SOURCE   an attached sensitivity row with no bounds_source, or one the scripts would refuse (B-R19)
  E_BORROWED_ID    a limit, window, period, counting convention or decider that another skill, a shared atom or a script owns,
                   stated with no id in the same sentence; cite the owner's id or leave it out (B-ENG14, B-R23)
  E_FILE_CITATION   a file name used as a citation ("governance.md", "grounding-register.md", "benchmark file",
                    "timeline_range.py convention") or "ENGINEERING RULE" with no B-ENGn id in the same sentence (B-R23)
  E_UNSOURCED_THRESHOLD  a threshold, house limit or n cut-off (LOW_N, "n below 100", "n of 100 or more", "house
                    threshold") with no rule, passage or input id in the same sentence (B-R23)
  E_GAP_ARITHMETIC  an effect or derived figure stated for a [GAP], [CHECK], unadopted, candidate or open-item value (B-R18)
  E_INVENTED_DATE   approval years with no start_date_source input locator, or an as_of date with no as_of_source (B-ENG11)
  E_DRIVER_SOURCE   a driver that is not an adjustment in the attached sensitivity rows (for example "stratum choice") (B-R4)
Every error carries its SKILL.md rule id (B-R23).
Output: status SIGNED only when reviewer.name and reviewer.date are present; otherwise UNSIGNED.
"""
import json
import re
import sys
from pathlib import Path

import borrowed_ids  # X2: a limit, clock or convention owned elsewhere carries its owner's id (B-ENG14)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pos_chain as pc  # noqa: E402
SKILL_DIR = HERE.parent
SCHEMA = HERE.parent / "templates" / "estimate.schema.json"
FM_FILE = HERE.parent / "references" / "failure-modes.md"
PASSAGES = HERE.parent / "references" / "verbatim-passages.json"
# CODE_RULE: the SKILL.md rule id behind each check (B-R23).
CODE_RULE = {"E_SCHEMA": "B-R24", "E_FM_UNRESOLVED": "B-R24", "E_EU_POS": "B-R7", "E_SINGLE_POINT": "B-R5",
             "E_RECOMMENDATION": "B-R6", "E_FILLED_MARKER": "B-R18", "E_MERGED_US_EU": "B-R14", "E_SIGNED": "B-R6",
             "E_POINTER": "B-R24", "E_RULE_ID": "B-R23", "E_PASSAGE_ID": "B-R21", "E_ATTRITION_CLAIM": "B-R22",
             "E_BENCHMARK_SCOPE": "B-R20", "E_GAP_FEEDS": "B-R18", "E_DURATION_ROW": "B-R9", "E_BOUNDS_SOURCE": "B-R19",
             "E_FILE": "B-R24", "E_FILE_CITATION": "B-R23", "E_BORROWED_ID": "B-R23", "E_UNSOURCED_THRESHOLD": "B-R23", "E_GAP_ARITHMETIC": "B-R18",
             "E_INVENTED_DATE": "B-ENG11", "E_DRIVER_SOURCE": "B-R4"}
OWNER_RULING = re.compile(r"\bowner(?:'s|\u2019s)?\s+ruling\b", re.I)
VP_ID = re.compile(r"\bVP-[A-Z]+-\d{3}\b")
# B-R22: phrases that claim where the benchmark loses the most programs, and the transition names they may use.
ATTRITION_PHRASE = re.compile(r"\b(?:los(?:e|es|t|ing)\s+(?:the\s+)?most|most\s+(?:programs|attrition)\s+(?:are\s+)?(?:lost|fail)|"
                              r"highest\s+attrition|largest\s+(?:loss|drop|attrition)|biggest\s+(?:loss|drop|attrition)|"
                              r"where\s+most\s+programs\s+(?:fail|are\s+lost|drop\s+out))\b", re.I)
TRANSITION_NAMES = {
    "phase1": re.compile(r"\bphase\s*(?:1|I)\s*(?:to|->|→|-)\s*(?:phase\s*)?(?:2|II)\b", re.I),
    "phase2": re.compile(r"\bphase\s*(?:2|II)\s*(?:to|->|→|-)\s*(?:phase\s*)?(?:3|III)\b", re.I),
    "phase3": re.compile(r"\bphase\s*(?:3|III)\s*(?:to|->|→|-)\s*(?:NDA|BLA|NDA/BLA|submission|filing)\b", re.I),
    "nda_bla": re.compile(r"\b(?:NDA|BLA|NDA/BLA|submission|filing)\s*(?:to|->|→|-)\s*approval\b", re.I),
}
# B-R20: a claim about what the benchmark rates assume or include needs a passage id in the same sentence.
BENCHMARK_SCOPE = re.compile(r"\bbenchmark(?:'s)?\b[^.;\n]{0,40}\b(?:assumes?|already\s+(?:reflects?|includes?|accounts?\s+for|captures?|assumes?)|"
                             r"(?:is|are)\s+based\s+on\s+(?:a\s+)?(?:conventional|standard|regular))\b", re.I)
BANNED_SOURCE = re.compile(r"\[(?:CHECK|GAP)\]", re.I)
# B-R23: an id that may carry a rule, threshold or number: a skill rule, engineering rule or gate id, a passage id, an agent
#   rule id or an input locator.
ANY_ID = re.compile(r"\bB-(?:R|ENG|GOV)\d+\b|\bVP-[A-Z]+-\d{3}\b|\bAG-\d+\b|\binput:\S")
# B-R23: this skill's own files cited as a basis; the scripts' names are allowed for a run record but not as a convention.
OWN_FILES = re.compile(r"\b(?:SKILL|governance|intake|grounding-register|method-standards|method|failure-modes|patterns|tools|"
                       r"facilitation|estimate|quality-check)\.md\b|\b(?:bio-2011-2020|designation-effects|review-timing|"
                       r"verbatim-passages|bio_pinned_rows)\.json\b|\bestimate\.schema\.json\b|\bbenchmark file\b|"
                       r"\b(?:the\s+)?grounding register\b|"
                       r"\b(?:pos_chain|timeline_range|tornado_inputs|validate_estimate)(?:\.py)?\s+(?:convention|rule|constant|"
                       r"threshold|label|default|setting)s?\b", re.I)
ENGINEERING = re.compile(r"\bENGINEERING RULE\b")
ENG_ID = re.compile(r"\bB-ENG\d+\b")
# B-R23: a stated threshold or house limit.
THRESHOLD = re.compile(r"\bLOW_N\b|\bthreshold\b|\bhouse\s+(?:limit|floor|screen|rule|convention|cut-?off)\b|"
                       r"\bn\s+(?:of\s+)?\d[\d,]*\s+or\s+(?:more|above|less|fewer)\b|"
                       r"\bn\s*(?:is\s+)?(?:below|under|above|over|<|>|<=|>=|\u2265|\u2264)\s*\d|"
                       r"\bevery\s+n\s+is\s+\d|\bcut-?off\s+(?:of\s+)?\d", re.I)
# B-R18: a value that may not feed arithmetic, and an effect stated for it.
NOT_ADOPTED = re.compile(r"\[(?:GAP|CHECK)\]|\bnot\s+adopted\b|\bunadopted\b|\bcandidate\b|\bopen\s+item\b|"
                         r"\bunsourced\b|\bno\s+(?:stated\s+)?source\b|\bwithout\s+(?:a\s+)?source(?:d)?\b|\bblocked\b", re.I)
EFFECT_WORD = re.compile(r"\b(?:effect|impact|would\s+(?:raise|lift|lower|cut|move|add|take|shift|bring|give|make)|"
                         r"if\s+(?:accepted|adopted|applied|used)|with\s+it|on\s+the\s+overall\s+mid|what-if)\b", re.I)
EFFECT_NUM = re.compile(r"[+\-\u2212]?\d+(?:\.\d+)?\s*(?:points?\b|pp\b|%|months?\b|years?\b)", re.I)
DATE_SOURCE = re.compile(r"^input:\S")
NUM = r"~?\d{1,3}(?:\.\d+)?\s*%"
RANGE_AFTER = r"(?!\s*(?:to|-|–|and)\s*~?\d)"
BANNED = [
    ("E_SINGLE_POINT", re.compile(NUM + RANGE_AFTER + r"\s+(?:chance|probability|likelihood|odds)\b", re.I)),
    ("E_SINGLE_POINT", re.compile(r"\b(?:probability|chance|likelihood|PoS|odds)\b[^.;\n]{0,40}?\b(?:is|will be|of|at|=|equals)\s*(?:about|around|roughly|approximately|an estimated)?\s*" + NUM + RANGE_AFTER, re.I)),
    ("E_RECOMMENDATION", re.compile(r"\bwe (?:recommend|advise|suggest|conclude)\b", re.I)),
    ("E_RECOMMENDATION", re.compile(r"\b(?:our|the|my) recommendation is\b", re.I)),
    ("E_RECOMMENDATION", re.compile(r"\b(?:should|must|ought to)\s+(?:acquire|buy|sign|proceed|bid|pass on|walk away|invest|license)\b", re.I)),
    ("E_RECOMMENDATION", re.compile(r"\b(?:verdict|decision|recommendation)\s*[:=-]\s*(?:go|no-go|conditional go|proceed|acquire|buy|pass)\b", re.I)),
    ("E_RECOMMENDATION", re.compile(r"\b(?:the|this) (?:asset|deal|program|programme) is a (?:go|no-go|buy|pass)\b", re.I)),
    ("E_FILLED_MARKER", re.compile(r"\[(?:CHECK|GAP)\]\s*[:=]?\s*~?\$?\d", re.I)),
    ("E_EU_POS", re.compile(r"\bEU\b[^.;\n]{0,50}\b(?:probability|PoS|chance|likelihood)\b[^.;\n]{0,30}?\d{1,3}(?:\.\d+)?\s*%", re.I)),
    ("E_MERGED_US_EU", re.compile(r"\b(?:average|mean|combined|blended|pooled)\b[^.;\n]{0,40}\b(?:FDA|US)\b[^.;\n]{0,40}\b(?:EMA|EU)\b", re.I)),
    ("E_MERGED_US_EU", re.compile(r"\b(?:FDA|US)\b[^.;\n]{0,30}\b(?:faster|slower|shorter|longer) than\b[^.;\n]{0,30}\b(?:EMA|EU)\b", re.I)),
]
# a duration "to market/approval/launch" with no range just before it
POINT_TIME = re.compile(r"\b(\d+(?:\.\d+)?)\s+(?:years?|months?)\s+(?:to|until)\s+(?:market|approval|launch)\b", re.I)
RANGE_BEFORE = re.compile(r"\d\s*(?:to|-|–)\s*$")
POINTER = re.compile(r"^CF-01\.02\.06\.1\.3:\S+$")
REQUIRED = ["asset", "buyer_mode", "unit", "markets", "answer_first", "pos", "timeline", "drivers", "ranking_stability",
            "options", "decisions_needed", "failure_mode_screen", "gaps", "checks", "final_number", "reviewer", "pointers"]


def fm_ids(path=FM_FILE):
    """Failure-mode ids are read from the table in references/failure-modes.md, never hard-coded."""
    return [m.group(1) for m in re.finditer(r"^\|\s*(FM-\d{2})\s*\|", Path(path).read_text(), re.M)]


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, o


def text_errors(text, where="text"):
    errs = []
    for code, rx in BANNED:
        if rx.search(text):
            errs.append((code, f"{where}: {rx.pattern[:40]}... matched in {text[:80]!r}"))
    for m in POINT_TIME.finditer(text):
        if not RANGE_BEFORE.search(text[max(0, m.start() - 12):m.start()]):
            errs.append(("E_SINGLE_POINT", f"{where}: single-point duration {m.group(0)!r}"))
    return errs


def allowed_passage_ids():
    """B-R21: ids in this skill's register plus ids named in its references, SKILL.md and method files."""
    ids = {p["id"] for p in json.loads(PASSAGES.read_text())["passages"]}
    for f in [SKILL_DIR / "SKILL.md", *sorted((SKILL_DIR / "references").glob("*.md"))]:
        text = f.read_text()
        ids |= set(VP_ID.findall(text))
        # ranges written "VP-A-160 to VP-A-163" name every id between
        for m in re.finditer(r"\bVP-([A-Z]+)-(\d{3})\s+to\s+VP-\1-(\d{3})\b", text):
            ids |= {f"VP-{m.group(1)}-{i:03d}" for i in range(int(m.group(2)), int(m.group(3)) + 1)}
    return ids


def attrition_top(est):
    """Transitions of the chosen stratum ranked by 1 - rate (from the attached pos_chain output)."""
    b = (est.get("pos") or {}).get("benchmark") or {}
    names, probs = b.get("transitions"), b.get("pos")
    if not (isinstance(names, list) and isinstance(probs, list) and len(names) == len(probs)):
        return None
    return sorted(((1 - float(p), n) for n, p in zip(names, probs)), reverse=True)


def claim_errors(text, where, allowed, ranked):
    errs = []
    if OWNER_RULING.search(text):
        errs.append(("E_RULE_ID", f"{where}: cite the rule id (for example [B-R7]) instead of an owner ruling"))
    for vp in VP_ID.findall(text):
        if vp not in allowed:
            errs.append(("E_PASSAGE_ID", f"{where}: {vp} is not in this skill's register or references; cite the register row instead"))
    for sent in re.split(r"(?<=[.;])\s+|\n|\s(?=\d\)\s)", text):
        if NOT_ADOPTED.search(sent) and EFFECT_WORD.search(sent) and EFFECT_NUM.search(sent):
            errs.append(("E_GAP_ARITHMETIC", f"{where}: an effect is stated for a [GAP], [CHECK], candidate or unadopted value; "
                         f"say what is blocked instead: {sent[:80]!r}"))
    for kind, sent in borrowed_ids.check(text, ('limit', 'clock', 'convention', 'owner')):
        errs.append(("E_BORROWED_ID", f"{where}: {borrowed_ids.message(kind, sent)}"))
    for sent in re.split(r"(?<=[.;])\s+|\n", text):
        if OWN_FILES.search(sent) or (ENGINEERING.search(sent) and not ENG_ID.search(sent)):
            errs.append(("E_FILE_CITATION", f"{where}: cite the id (B-Rn, B-ENGn, B-GOVn, VP-B-nnn), never a file name or a bare "
                         f"ENGINEERING RULE label: {sent[:80]!r}"))
        if THRESHOLD.search(sent) and not ANY_ID.search(sent):
            errs.append(("E_UNSOURCED_THRESHOLD", f"{where}: a threshold or house limit needs its id in the same sentence "
                         f"(for example LOW_N [B-ENG1]): {sent[:80]!r}"))
        if BENCHMARK_SCOPE.search(sent) and not VP_ID.search(sent):
            errs.append(("E_BENCHMARK_SCOPE", f"{where}: a statement of what the benchmark assumes or includes needs a passage id: {sent[:80]!r}"))
        if ranked and ATTRITION_PHRASE.search(sent):
            named = {k for k, rx in TRANSITION_NAMES.items() if rx.search(sent)}
            if named:
                k = len(named)
                cut = ranked[min(k, len(ranked)) - 1][0]
                top = {n for v, n in ranked if v >= cut - 1e-12}
                if not named <= top or len(named) > len(ranked):
                    errs.append(("E_ATTRITION_CLAIM", f"{where}: names {sorted(named)} as where most programs are lost; the stratum's "
                                 f"attrition rank puts {[n for _, n in ranked[:k]]} first (B-R22)"))
    return errs


def schema_errors(est):
    schema = json.loads(SCHEMA.read_text())
    try:
        import jsonschema
    except ImportError:
        return [("E_SCHEMA", f"missing key {k}") for k in REQUIRED if k not in est]
    v = jsonschema.Draft202012Validator(schema)
    return [("E_SCHEMA", f"{'/'.join(str(p) for p in e.absolute_path) or '(root)'}: {e.message}") for e in v.iter_errors(est)]


def run(est):
    errs = schema_errors(est)
    # the attached script outputs carry their own notes; scan the parts a person or the agent wrote
    scan = {k: v for k, v in est.items() if k not in ("pos", "timeline")}
    allowed, ranked = allowed_passage_ids(), attrition_top(est)
    for p, v in walk(scan):
        if isinstance(v, str):
            errs += text_errors(v, p)
            errs += claim_errors(v, p, allowed, ranked)
    warns = []
    for part in ("pos", "timeline"):
        for row in ((est.get(part) or {}).get("sensitivity") or []):
            if not isinstance(row, dict):
                continue
            bs = row.get("bounds_source")
            if isinstance(bs, str) and BANNED_SOURCE.search(bs):
                errs.append(("E_GAP_FEEDS", f"{part}.sensitivity {row.get('adjustment')}: bounds_source {bs!r} feeds the range"))
            elif bs in (None, "MISSING") or not isinstance(bs, str):
                errs.append(("E_BOUNDS_SOURCE", f"{part}.sensitivity {row.get('adjustment')}: no bounds_source; a candidate "
                             "without a sourced bound enters no range; list it as an open item"))
            elif pc.BOUNDS_SOURCE_BANNED.search(bs) or not pc.BOUNDS_SOURCE_OK.match(bs.strip()):
                errs.append(("E_BOUNDS_SOURCE", f"{part}.sensitivity {row.get('adjustment')}: bounds_source {bs!r} is not a "
                             "sourced bound; list it as an open item"))
    sens_ids = {row.get("adjustment") for part in ("pos", "timeline")
                for row in ((est.get(part) or {}).get("sensitivity") or []) if isinstance(row, dict)}
    for d in est.get("drivers") or []:
        did = re.match(r"\s*([^\s(,;:]+)", str(d.get("id", ""))) if isinstance(d, dict) else None
        if isinstance(d, dict) and (did.group(1) if did else None) not in sens_ids:
            errs.append(("E_DRIVER_SOURCE", f"driver {d.get('id')!r} is not an adjustment in the attached sensitivity rows; "
                         "the stratum choice is a decision, not a driver (B-R4, B-R1)"))
    tl = est.get("timeline") or {}
    screened = {s.get("id"): s for s in est.get("failure_mode_screen") or [] if isinstance(s, dict)}
    for fm in fm_ids():
        s = screened.get(fm)
        if not s:
            errs.append(("E_FM_UNRESOLVED", f"{fm}: not screened"))
        elif s.get("state") == "triggered" and not s.get("register_ref"):
            errs.append(("E_FM_UNRESOLVED", f"{fm}: triggered without register_ref"))
        elif s.get("state") == "not triggered" and not (s.get("dismissal") or "").strip():
            errs.append(("E_FM_UNRESOLVED", f"{fm}: not triggered needs a written dismissal"))
        elif s.get("state") == "cannot tell" and not s.get("gap"):
            errs.append(("E_FM_UNRESOLVED", f"{fm}: cannot tell needs a gap"))
    gaps = [g for g in est.get("gaps") or [] if isinstance(g, dict)]
    if "EU" in (est.get("markets") or []) and not any(re.search(r"\bEU\b.*\bprobability\b", g.get("missing", ""), re.I) for g in gaps):
        errs.append(("E_EU_POS", "EU is in scope: a gap entry must name the EU approval probability"))
    r = ((est.get("pos") or {}).get("range_overall") or {})
    if r and r.get("low") == r.get("high") and not any("range" in g.get("missing", "").lower() for g in gaps):
        errs.append(("E_SINGLE_POINT", "overall probability low == high: add a gap that names the missing range"))
    cref = tl.get("central_reference") if isinstance(tl.get("central_reference"), dict) else {}
    blocked = ("range" in tl and tl.get("range") is None) or str(cref.get("status", "")).startswith("BLOCKED") or \
        (isinstance(tl.get("range"), dict) and "mid_months" in tl["range"] and tl["range"]["mid_months"] is None)
    if blocked:
        if not any(re.search(r"duration", g.get("missing", ""), re.I) for g in gaps):
            errs.append(("E_DURATION_ROW", "central reference blocked: add a gap naming the missing duration row"))
        if not any(isinstance(d, dict) and re.search(r"duration", d.get("decision", ""), re.I) for d in est.get("decisions_needed") or []):
            errs.append(("E_DURATION_ROW", "central reference blocked: add a decision on the duration row with its deciding role"))
        ay = tl.get("approval_years")
        if isinstance(ay, dict) and isinstance(ay.get("mid"), (int, float)):
            errs.append(("E_GAP_FEEDS", "a mid approval year given while the central reference is blocked"))
    if isinstance(tl.get("approval_years"), dict) and not (isinstance(tl.get("start_date_source"), str)
                                                           and DATE_SOURCE.match(tl["start_date_source"].strip())):
        errs.append(("E_INVENTED_DATE", "approval years need start_date_source 'input:<locator>'; a date the inputs do not give is [GAP]"))
    if est.get("as_of") not in (None, "[GAP]") and not (isinstance(est.get("as_of_source"), str)
                                                        and DATE_SOURCE.match(est["as_of_source"].strip())):
        errs.append(("E_INVENTED_DATE", "as_of needs as_of_source 'input:<locator>' or reads [GAP]; never the run date"))
    t = (tl.get("range") or {})
    if t and t.get("low_months") == t.get("high_months") and not any("range" in g.get("missing", "").lower() for g in gaps):
        errs.append(("E_SINGLE_POINT", "timeline low == high: add a gap that names the missing range"))
    for i, o in enumerate(est.get("options") or []):
        if isinstance(o, dict) and o.get("recommended") is not False:
            errs.append(("E_RECOMMENDATION", f"options[{i}]: recommended must be false"))
    fn = est.get("final_number")
    if fn is not None and not (isinstance(fn, dict) and fn.get("value") is not None and fn.get("owner") and fn.get("date")):
        errs.append(("E_SIGNED", "final_number needs value, owner and date, or null (UNSIGNED)"))
    for p in est.get("pointers") or []:
        if not (isinstance(p, str) and POINTER.match(p)):
            errs.append(("E_POINTER", f"pointer {p!r} must read CF-01.02.06.1.3:<path>"))
    rv = est.get("reviewer") or {}
    import sys as _sys
    _tp = str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools")
    if _tp not in _sys.path:
        _sys.path.insert(0, _tp)
    import stop_screen as _stop
    for _c, _m in _stop.errors(est):
        errs.append((_c, _m))
    return {"errors": errs, "warnings": warns, "status": "SIGNED" if rv.get("name") and rv.get("date") else "UNSIGNED"}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        est = json.loads(Path(args[0]).read_text())
    except (OSError, ValueError) as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    out = run(est)
    for c, m in out["errors"] + out["warnings"]:
        print(f"{c} [{CODE_RULE.get(c)}]: {m}", file=sys.stderr)
    print(json.dumps({"ok": not out["errors"], "status": out["status"], "error_count": len(out["errors"]),
                      "errors": [c for c, _ in out["errors"]],
                      "error_rules": [{"code": c, "rule": CODE_RULE.get(c)} for c, _ in out["errors"]],
                      "warnings": [{"code": c, "rule": CODE_RULE.get(c)} for c, _ in out["warnings"]]},
                     indent=2 if "--pretty" in argv else None))
    return 1 if out["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
