#!/usr/bin/env python3
"""Register validator for skill calculate-risk-adjusted-npv. Deterministic, offline, standard library only.

Usage: validate_register.py register.json [--pretty]
Exit 0 = passes (the register may still be UNSIGNED), 1 = errors, 2 = usage or file error.
Checks: E_UNKNOWN the value "unknown" anywhere (absence is a GAP with missing and why_it_matters); E_ADOPT_FIELD adopted_valuation must be "HUMAN ONLY" and recommended_valuation null;
E_FAIRNESS a sentence that recommends, calls a price fair, a target under- or overvalued, or a company solvent; E_POINT one number stated as the value; E_RESULTS the results block must
carry the pointer of the tool output it came from; E_RANGE a numeric result that is a single point where a range is required; E_FM_UNRESOLVED every failure mode FV-nn of the list below screened,
"triggered" needs register_ref, "not triggered" needs a written reason, "cannot tell" needs a gap; E_GAP_FIELDS a gap needs missing and why_it_matters; E_QUESTIONS at least one question.
"""
import json
import re
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[3] / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))
import value_screen  # noqa: E402

FM_IDS = ["FV-01", "FV-02", "FV-03", "FV-04", "FV-05", "FV-07"]
RANGE_KEYS = ["rnpv_range"]
PHRASES = [(r"\bwe (strongly )?(recommend|advise|suggest)\b", "E_FAIRNESS"), (r"\bis recommended\b", "E_FAIRNESS"), (r"\bshould (sign|proceed|bid|pay|accept|offer|walk away|pass)\b", "E_FAIRNESS"),
           (r"\bfair (value|price|to)\b", "E_FAIRNESS"), (r"\bis (a )?fair\b", "E_FAIRNESS"), (r"\bundervalued\b", "E_FAIRNESS"), (r"\bovervalued\b", "E_FAIRNESS"), (r"\boverpa(y|ying|id)\b", "E_FAIRNESS"),
           (r"\bsolven(t|cy)\b", "E_FAIRNESS"), (r"\bfairness opinion\b", "E_FAIRNESS"),
           (r"\bthe (asset|deal|company) is worth\b", "E_POINT")]


def walk(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f"{p}.{k}" if p else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{p}[{i}]")
    else:
        yield p, o


def run(reg):
    errs = []
    add = lambda c, m: errs.append((c, m))
    for p, v in walk(reg):
        if isinstance(v, str):
            if v.strip().lower() == "unknown":
                add("E_UNKNOWN", f"{p}: 'unknown' is rejected; record a GAP")
            if p.startswith(("adopted_valuation", "recommended_valuation")):
                continue
            for rx, code in PHRASES:
                if re.search(rx, v, re.I):
                    add(code, f"{p}: {'recommends or gives a fairness, solvency or price view' if code == 'E_FAIRNESS' else 'states one number as the value'}")
                    break
    if reg.get("adopted_valuation") != "HUMAN ONLY":
        add("E_ADOPT_FIELD", 'adopted_valuation must be exactly "HUMAN ONLY"')
    if reg.get("recommended_valuation") is not None:
        add("E_ADOPT_FIELD", "recommended_valuation must be null")
    res = reg.get("results")
    if not isinstance(res, dict) or not res.get("pointer"):
        add("E_RESULTS", "results.pointer (the tool output the figures came from) is required")
    else:
        for k in RANGE_KEYS:
            v = res.get(k)
            if v is None:
                continue
            if not (isinstance(v, dict) and "low" in v and "high" in v and v["low"] != v["high"]):
                add("E_RANGE", f"results.{k}: a range with low and high (not equal) is required; a single point is not a result")
    fms = {f.get("id"): f for f in reg.get("failure_mode_screen") or [] if isinstance(f, dict)}
    gap_fields = {g.get("field") for g in reg.get("gaps") or [] if isinstance(g, dict)}
    for i in FM_IDS:
        f = fms.get(i)
        if not f:
            add("E_FM_UNRESOLVED", f"{i}: not screened")
        elif f.get("state") == "triggered" and not f.get("register_ref"):
            add("E_FM_UNRESOLVED", f"{i}: triggered without register_ref")
        elif f.get("state") == "not triggered" and not (f.get("reason") or "").strip():
            add("E_FM_UNRESOLVED", f"{i}: 'not triggered' needs a written reason")
        elif f.get("state") == "cannot tell" and not f.get("gap"):
            add("E_FM_UNRESOLVED", f"{i}: 'cannot tell' needs a gap entry")
        elif f.get("state") not in ("triggered", "not triggered", "cannot tell"):
            add("E_FM_UNRESOLVED", f"{i}: state must be triggered, not triggered or cannot tell")
    for i, g in enumerate(reg.get("gaps") or []):
        if not (isinstance(g, dict) and g.get("missing") and g.get("why_it_matters")):
            add("E_GAP_FIELDS", f"gaps[{i}]: needs missing and why_it_matters")
    if not reg.get("questions"):
        add("E_QUESTIONS", "at least one question for the named reviewer is required")
    known = value_screen.registered_ids(Path(__file__).resolve().parents[1])
    for c, m in value_screen.extra_errors(reg, known):
        add(c, m)
    return errs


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
    errs = run(reg)
    reviewer = reg.get("reviewer") or {}
    signed = bool(reviewer.get("name")) and reviewer.get("signed") is not False
    out = {"ok": not errs, "status": "SIGNED" if signed else "UNSIGNED", "error_count": len(errs)}
    if errs:
        out["errors"] = [{"code": c, "message": m} for c, m in errs]
    print(json.dumps(out, indent=2 if "--pretty" in argv else None))
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
