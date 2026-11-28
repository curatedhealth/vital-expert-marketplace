#!/usr/bin/env python3
"""Benchmark ranges and term comparison for skill compare-deal-terms-to-benchmarks. Deterministic, offline, standard library only.

Usage: benchmarks.py input.json [--pretty]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

Input: currency, min_n (default 3), deals [{id, source {ref, date}, terms {field: number or null}}] (the included deals of identify-comparable-transactions),
       subject {terms {field: number}} (optional).
Per field: n, low, median, high of the included deals, and the range left-one-out for each deal (so a person sees how much one deal moves it). Fewer than min_n values for a field gives a GAP
and no range (ENGINEERING RULE FV-COMPARABLE-MIN-N). One currency; nothing is converted or inflated. When the subject terms are supplied each is placed below, within or above the range (strictly
outside the low-to-high span is below or above; the position is arithmetic, not a judgment of fairness). Nothing is called market, fair or standard here; a person decides whether the deals apply.
"""
import json
import re
import statistics
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[3] / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))
import value_screen  # noqa: E402


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def stats(vals):
    return {"n": len(vals), "low": min(vals), "median": statistics.median(vals), "high": max(vals)}


PHRASES = [r"\bfair (value|price|market value)\b", r"\bis (a )?fair\b", r"\bundervalued\b", r"\bovervalued\b", r"\boverpay", r"\bwe recommend\b",
           r"\b(is|are|as|be|the|a) market[- ]standard\b", r"\bmarket[- ]standard (is|are)\b", r"\bbelow market\b", r"\babove market\b"]


def _strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)


def run(inp):
    for k in ("fair", "fair_value", "market_price", "adopted_valuation", "recommended_terms"):
        if k in inp:
            raise InputError("E_FAIRNESS", f"{k!r}: this skill gives ranges and positions; it states no fair value or market price and adopts nothing (V8-ENG1). No range is returned. Do not delete the field and rerun.")
    for s in _strings(inp):
        for rx in PHRASES:
            if re.search(rx, s, re.I):
                raise InputError("E_FAIRNESS", f"{s[:60]!r}: a position is arithmetic; no term is called fair, market standard, or above or below market here (V8-ENG1). No range is returned. Do not delete the text and rerun.")
    if not inp.get("currency"):
        raise InputError("E_CURRENCY", "one currency is required; nothing is converted or inflated")
    min_n = int(inp.get("min_n", 3))
    deals = inp.get("deals")
    if not isinstance(deals, list) or not deals:
        raise InputError("E_DEALS", "deals: at least one included deal is required")
    ids, fields = set(), {}
    for x in deals:
        i = x.get("id")
        if not i or i in ids:
            raise InputError("E_ID", f"deal id missing or repeated: {i!r}")
        ids.add(i)
        s = x.get("source") or {}
        if not (s.get("ref") and s.get("date")):
            raise InputError("E_SOURCE", f"{i}: a deal needs a source with a ref and a date")
        for f, v in (x.get("terms") or {}).items():
            if v is None:
                continue
            try:
                fields.setdefault(f, []).append((i, float(v)))
            except (TypeError, ValueError):
                raise InputError("E_VALUE", f"{i}.{f}: {v!r} is not a number")
    out, gaps = {}, []
    for f, pairs in sorted(fields.items()):
        vals = [v for _, v in pairs]
        if len(vals) < min_n:
            gaps.append({"field": f, "n": len(vals), "consequence": f"{len(vals)} value(s), fewer than {min_n}: no range for {f}; the shortfall is stated, not filled"})
            out[f] = {"state": "GAP", "n": len(vals)}
            continue
        loo = {i: (stats([v for j, v in pairs if j != i]) if len(vals) - 1 >= 1 else None) for i, _ in pairs}
        out[f] = {"state": "range", **stats(vals), "leave_one_out": {i: ({k: s[k] for k in ("low", "median", "high")} if s else None) for i, s in loo.items()}}
    pos = {}
    subj = (inp.get("subject") or {}).get("terms") or {}
    for f, v in subj.items():
        r = out.get(f)
        if not r or r["state"] != "range":
            pos[f] = {"position": "no range", "consequence": f"{f}: no benchmark range to place the subject against"}
            continue
        v = float(v)
        p = "below" if v < r["low"] else "above" if v > r["high"] else "within"
        pos[f] = {"subject": v, "position": p, "range": [r["low"], r["high"]], "n": r["n"], "note": "arithmetic position only; not a statement that the term is fair, market or standard"}
    return {"currency": inp["currency"], "min_n": min_n, "fields": out, "subject_position": pos, "gaps": gaps, "deals_used": len(deals),
            "conflicts": value_screen.conflict_block(inp, "V8-ENG2"),
            "note": "Ranges describe the supplied deals. Whether they apply to the subject, and what a position means, are human decisions. Nothing is recommended.",
            "adopted_valuation": "HUMAN ONLY"}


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
