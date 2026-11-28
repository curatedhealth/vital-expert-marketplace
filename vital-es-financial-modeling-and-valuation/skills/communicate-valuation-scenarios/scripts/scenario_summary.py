#!/usr/bin/env python3
"""Decision-relevant scenario summary for skill communicate-valuation-scenarios. Deterministic, offline, standard library only.

Usage: scenario_summary.py input.json [--pretty]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

Input: rnpv {range {low, high}, currency, pointer}, sensitivity {tornado [...], switching_values [...], pointer}, scenarios {pointer}, comparables {pointer, overlap}, 
       lines [{text, pointer}] (the sentences the author wants in the summary), decisions [{item, owner, options [...]}], questions [text].
It checks and assembles; it adds no finding of its own. Every line needs a pointer to a register row (E_POINTER); a line that recommends, states a fairness or solvency view, calls a value
right, fair or undervalued, or states one number as the value is refused (E_RECOMMEND, E_FAIRNESS, E_POINT). The output lists, in this order: the range with its pointer; what would change the call
(the switching values and the top-ranked drivers, copied from the sensitivity register with their pointers); the decisions needed with the person who decides and the options; the questions.
The adopted valuation, the discount rate and the final probability of success are HUMAN ONLY.
"""
import json
import re
import sys
from pathlib import Path

RECOMMEND = [r"\bwe (strongly )?(recommend|advise|suggest)\b", r"\bis recommended\b", r"\bshould (sign|proceed|bid|pay|accept|offer|walk away|pass)\b", r"\b(best|preferred) (option|case|valuation)\b", r"\bgo ahead\b"]
FAIRNESS = [r"\bfair (value|price|to)\b", r"\bis (a )?fair\b", r"\bfairness opinion\b", r"\bundervalued\b", r"\bovervalued\b", r"\boverpa(y|ying|id)\b", r"\bsolven(t|cy)\b"]
POINT = [r"\bthe (asset|deal|company) is worth\b", r"\bworth (about|roughly|exactly)? ?[$€£]?\s?\d", r"\bvalue of [$€£]?\s?\d[\d,.]*\s?(m|bn|million|billion)?\b(?! to)"]
PTR = re.compile(r"^[A-Z0-9]{1,3}:[^\s]*$")


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def run(inp):
    for k in ("adopted_valuation", "recommended_valuation", "recommended_option", "fair_value"):
        if k in inp:
            raise InputError("E_RECOMMEND", f"{k!r}: the summary recommends and adopts nothing (HUMAN ONLY)")
    r = inp.get("rnpv") or {}
    if not (r.get("range") and r.get("pointer")):
        raise InputError("E_RANGE", "rnpv.range and rnpv.pointer are required: the summary starts from a range with its register pointer")
    lo, hi = float(r["range"]["low"]), float(r["range"]["high"])
    if not lo < hi:
        raise InputError("E_RANGE", "the range must have low below high; a single point is not a summary")
    for key in ("rnpv", "sensitivity", "scenarios", "comparables"):
        p = (inp.get(key) or {}).get("pointer")
        if inp.get(key) and not (p and PTR.match(p)):
            raise InputError("E_POINTER", f"{key}: pointer must look like V2:range")
    out_lines = []
    for ln in inp.get("lines") or []:
        t, p = str(ln.get("text", "")), ln.get("pointer")
        if not (p and PTR.match(p)):
            raise InputError("E_POINTER", f"line {t[:50]!r}: every line needs a pointer to a register row")
        for rx, code in ((RECOMMEND, "E_RECOMMEND"), (FAIRNESS, "E_FAIRNESS"), (POINT, "E_POINT")):
            for x in rx:
                if re.search(x, t, re.I):
                    raise InputError(code, f"line {t[:60]!r}: {'recommends' if code == 'E_RECOMMEND' else 'states a fairness, solvency or single-value view' if code == 'E_FAIRNESS' else 'states one number as the value'}; not allowed here")
        out_lines.append({"text": t, "pointer": p})
    dec = inp.get("decisions") or []
    if not dec:
        raise InputError("E_DECISIONS", "at least one decision with its owner is required")
    for x in dec:
        if not (x.get("item") and x.get("owner") and x.get("options")):
            raise InputError("E_DECISIONS", f"decision {x.get('item')!r}: item, owner and options are required")
    qs = inp.get("questions") or []
    if not qs:
        raise InputError("E_QUESTIONS", "at least one question for the decision owner is required")
    sens = inp.get("sensitivity") or {}
    change = {"switching_values": [{**s, "pointer": sens.get("pointer")} for s in sens.get("switching_values", [])],
              "top_drivers": [{"driver": t["driver"], "swing": t["swing"], "rank": t["rank"], "pointer": sens.get("pointer")} for t in sens.get("tornado", [])[:3]]}
    if not change["switching_values"] and not change["top_drivers"]:
        change["gap"] = "no sensitivity register: what would change the call cannot be shown"
    comp = inp.get("comparables")
    return {"range": {"low": lo, "high": hi, "currency": r.get("currency"), "pointer": r["pointer"], "statement": "a range from the model under the stated assumptions; not a value"},
            "what_would_change_the_call": change, "lines": out_lines,
            "comparables_side_by_side": ({"pointer": comp.get("pointer"), "overlap": comp.get("overlap"), "merged": False} if comp else None),
            "decisions_needed": dec, "questions": qs,
            "human_only": ["discount-rate choice", "the adopted valuation", "the final probability of success", "any fairness or solvency view", "deal terms"],
            "adopted_valuation": "HUMAN ONLY", "recommended_valuation": None, "status": "UNSIGNED"}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        out = run(json.loads(Path(args[0]).read_text()))
    except InputError as ex:
        print(ex, file=sys.stderr)
        return 1
    except Exception as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2 if "--pretty" in argv else None))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
