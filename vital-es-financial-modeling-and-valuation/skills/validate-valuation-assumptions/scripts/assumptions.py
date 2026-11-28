#!/usr/bin/env python3
"""Assumption register checks for skill validate-valuation-assumptions. Deterministic, offline, standard library only.

Usage: assumptions.py input.json [--pretty]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

Input: assumptions [{id, name, kind, low, mid, high, unit, source_ref | label=TEAM ASSUMPTION + owner, upstream_pointer}],
       benchmarks {cumulative_pos {value, source_ref}, analog_peak_sales {high, unit, source_ref}, exclusivity_end_year {value, source_ref}},
       rate_documentation {method, evidence, risk_in_rate}, pos_applied_in_cashflows, last_explicit_year, erosion_modeled, terminal_share.
It runs nine checks and states each result as ok, flag or gap with the consequence. It does not call any assumption "valid" or the valuation "validated": it
lists what traces, what does not and what a person must decide. The adopted valuation and the discount-rate choice are HUMAN ONLY.
Checks: C1 trace to a source or a labelled team assumption with an owner; C2 low <= mid <= high; C3 upstream pointer for revenue, probability, exclusivity and timing items;
C4 cumulative probability of success against the benchmark (flag when above, FV-PROB-ABOVE-BENCHMARK); C5 peak sales against the analog high (flag when above, FV-PEAK-ABOVE-ANALOG);
C6 discount-rate documentation (method and evidence, IVS 103); C7 risk counted twice; C8 explicit cash flows beyond the exclusivity end without erosion; C9 terminal share reported (no threshold: [CHECK]).
"""
import json
import sys
from pathlib import Path

KINDS = ("revenue", "probability", "cost", "rate", "terminal", "exclusivity", "timing", "other")
NEEDS_UPSTREAM = ("revenue", "probability", "exclusivity", "timing")


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def row(cid, state, detail, ref=None, consequence=None):
    r = {"check": cid, "state": state, "detail": detail, "ref": ref}
    if consequence:
        r["consequence"] = consequence
    return r


def run(inp):
    A = inp.get("assumptions")
    if not isinstance(A, list) or not A:
        raise InputError("E_ASSUMPTIONS", "assumptions: at least one is required")
    for k in ("adopted_valuation", "recommended_valuation", "valid", "validated"):
        if k in inp:
            raise InputError("E_ADOPT", f"{k!r}: this skill lists what traces and what does not; it does not validate a valuation or choose one (HUMAN ONLY)")
    B = inp.get("benchmarks") or {}
    seen, rows, msgs = set(), [], []
    for a in A:
        i = a.get("id")
        if not i or i in seen:
            raise InputError("E_ID", f"assumption id missing or repeated: {i!r}")
        seen.add(i)
        if a.get("kind") not in KINDS:
            raise InputError("E_KIND", f"{i}: kind is one of {', '.join(KINDS)}")
        try:
            lo, mid, hi = (float(a[k]) for k in ("low", "mid", "high"))
        except (KeyError, TypeError, ValueError):
            raise InputError("E_RANGE", f"{i}: low, mid and high are required numbers")
        if not lo <= mid <= hi:
            rows.append(row("C2", "flag", f"{i}: low, mid, high are not in order", i, "the range is internally inconsistent and cannot be used"))
        else:
            rows.append(row("C2", "ok", f"{i}: ordered", i))
        if a.get("source_ref") or (str(a.get("label", "")).upper() == "TEAM ASSUMPTION" and a.get("owner")):
            rows.append(row("C1", "ok", f"{i}: traces to {a.get('source_ref') or 'a team assumption owned by ' + a['owner']}", i))
        else:
            rows.append(row("C1", "gap", f"{i}: no source_ref and no labelled team assumption with an owner", i, "an assumption without a trace is not used as a finding; it stays a gap"))
        if a["kind"] in NEEDS_UPSTREAM:
            if a.get("upstream_pointer"):
                rows.append(row("C3", "ok", f"{i}: pointer {a['upstream_pointer']}", i))
            else:
                rows.append(row("C3", "gap", f"{i}: a {a['kind']} item with no pointer to the due diligence register that holds it", i, "run the owning skill or state who supplied the figure"))
    by = {a["id"]: a for a in A}
    pos = [a for a in A if a["kind"] == "probability" and a.get("name") == "cumulative_pos"]
    for a in pos:
        b = B.get("cumulative_pos")
        if not b:
            rows.append(row("C4", "gap", f"{a['id']}: no benchmark supplied", a["id"], "the probability cannot be compared; the comparison is a person's"))
        elif float(a["mid"]) > float(b["value"]):
            rows.append(row("C4", "flag", f"{a['id']}: mid {a['mid']} is above the benchmark {b['value']} ({b.get('source_ref')})", a["id"], "an above-benchmark probability needs a stated reason tied to a register finding (FV-01)"))
        else:
            rows.append(row("C4", "ok", f"{a['id']}: mid {a['mid']} is not above the benchmark {b['value']} ({b.get('source_ref')})", a["id"]))
    for a in [x for x in A if x["kind"] == "revenue" and x.get("name") == "peak_net_revenue"]:
        b = B.get("analog_peak_sales")
        if not b:
            rows.append(row("C5", "gap", f"{a['id']}: no analog range supplied", a["id"], "peak sales cannot be set against analogs"))
        elif b.get("unit") != a.get("unit"):
            rows.append(row("C5", "gap", f"{a['id']}: unit {a.get('unit')!r} differs from the analog unit {b.get('unit')!r}; nothing is converted", a["id"], "compare in one unit once a person has aligned them"))
        elif float(a["mid"]) > float(b["high"]):
            rows.append(row("C5", "flag", f"{a['id']}: mid {a['mid']} is above the highest analog {b['high']} ({b.get('source_ref')})", a["id"], "forecasts of sales have run high (FV-02); a reason is needed"))
        else:
            rows.append(row("C5", "ok", f"{a['id']}: mid {a['mid']} is within the analog range up to {b['high']}", a["id"]))
    rd = inp.get("rate_documentation") or {}
    if any(a["kind"] == "rate" for a in A):
        if rd.get("method") and rd.get("evidence"):
            rows.append(row("C6", "ok", "rate: method and evidence documented", "rate_documentation"))
        else:
            rows.append(row("C6", "flag", "rate: method or evidence for the discount rate is missing", "rate_documentation", "the rate has no documented derivation (IVS 103); the choice stays a human decision"))
    if rd.get("risk_in_rate") and inp.get("pos_applied_in_cashflows"):
        rows.append(row("C7", "flag", "risk is in the discount rate and the probability of success is also applied to the cash flows", "rate_documentation", "risk may be counted twice (FV-03); a person decides how to separate them"))
    else:
        rows.append(row("C7", "ok", "no double counting declared", "rate_documentation"))
    ex = B.get("exclusivity_end_year")
    last = inp.get("last_explicit_year")
    if ex and last is not None:
        if int(last) > int(ex["value"]) and not inp.get("erosion_modeled"):
            rows.append(row("C8", "flag", f"explicit cash flows run to {last}, after the exclusivity end {ex['value']} ({ex.get('source_ref')}), with no erosion modeled", "exclusivity", "revenue after exclusivity may be overstated (FV-05)"))
        else:
            rows.append(row("C8", "ok", f"last explicit year {last}; exclusivity end {ex['value']}; erosion modeled: {bool(inp.get('erosion_modeled'))}", "exclusivity"))
    else:
        rows.append(row("C8", "gap", "exclusivity end year or last explicit year not supplied", "exclusivity", "timing against exclusivity cannot be checked"))
    if inp.get("terminal_share") is not None:
        rows.append(row("C9", "ok", f"terminal share {inp['terminal_share']} reported; no threshold applied", "terminal"))
        msgs.append("[CHECK] FV-TERMINAL-SHARE: no registered threshold for a terminal-value share; the share is reported only")
    states = {s: sum(1 for r in rows if r["state"] == s) for s in ("ok", "flag", "gap")}
    return {"asset": (inp.get("asset") or {}).get("name"), "checks": rows, "counts": states, "checks_text": msgs,
            "statement": f"{states['ok']} checks ok, {states['flag']} flagged, {states['gap']} gaps. This is not a validation of the valuation: a named reviewer decides.",
            "adopted_valuation": "HUMAN ONLY", "recommended_valuation": None}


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
