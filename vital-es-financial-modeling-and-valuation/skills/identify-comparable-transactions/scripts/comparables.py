#!/usr/bin/env python3
"""Comparable-transaction screen for skill identify-comparable-transactions. Deterministic, offline, standard library only.

Usage: comparables.py input.json [--pretty]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

Input: reference_date, criteria {therapeutic_area, stage, modality, geography (each optional), window {from, to}, max_gaps (default 0), min_n (default 3)},
       deals [{id, acquirer, target, date, therapeutic_area, stage, modality, geography, completed, source {ref, date}, terms {...}}].
No deal is invented or recalled from memory: every deal is supplied with a dated public source. For each deal and each stated criterion the result is match, mismatch or gap
(a field the source does not give). A deal is included when it has no mismatch and no more than max_gaps gaps; otherwise it is excluded with the reason. The team states the
criteria; the script ships none (ENGINEERING RULE FV-CRITERIA-STATED). Comparability must be analysed, not assumed (VP-V-035); a market approach for intangibles rests on guideline
transactions (VP-V-034); the scarcity of truly comparable deals is a stated limit (VP-V-020). Fewer than min_n included deals gives a GAP and no range downstream (ENGINEERING RULE
FV-COMPARABLE-MIN-N). The selection flags below are the plugin's detection questions (FV-06): completed-only lists, undated or future sources, duplicates, a window that hides most deals.
"""
import datetime as dt
import json
import sys
from pathlib import Path

FIELDS = ("therapeutic_area", "stage", "modality", "geography")


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def d(v, label):
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        raise InputError("E_DATE", f"{label}: {v!r} is not an ISO date")


def run(inp):
    ref = d(inp.get("reference_date"), "reference_date")
    crit = inp.get("criteria") or {}
    stated = [f for f in FIELDS if crit.get(f)]
    win = crit.get("window")
    if not stated and not win:
        raise InputError("E_CRITERIA", "the team must state at least one criterion; the script ships none")
    max_gaps, min_n = int(crit.get("max_gaps", 0)), int(crit.get("min_n", 3))
    wf = wt = None
    if win:
        wf, wt = d(win.get("from"), "window.from"), d(win.get("to"), "window.to")
        if wf > wt:
            raise InputError("E_WINDOW", "window.from is after window.to")
    deals = inp.get("deals")
    if not isinstance(deals, list) or not deals:
        raise InputError("E_DEALS", "deals: at least one candidate with a dated source is required")
    ids, rows, flags = set(), [], []
    for x in deals:
        i = x.get("id")
        if not i or i in ids:
            raise InputError("E_ID", f"deal id missing or repeated: {i!r}")
        ids.add(i)
        s = x.get("source") or {}
        if not (s.get("ref") and s.get("date")):
            flags.append(f"{i}: dropped, undated or unsourced (V7-ENG4). The rest of the screen continues.")
            rows.append({"id": i, "target": x.get("target"), "included": False, "dropped": True, "excluded_because": "undated or unsourced source", "source": s})
            continue
        if d(s["date"], f"{i}.source.date") > ref:
            raise InputError("E_SOURCE_DATE", f"{i}: the source is dated after the reference date")
        dd = d(x.get("date"), f"{i}.date")
        res, gaps, mism = {}, 0, 0
        for f in stated:
            v = x.get(f)
            if v in (None, ""):
                res[f], gaps = "gap", gaps + 1
            elif str(v).strip().lower() == str(crit[f]).strip().lower():
                res[f] = "match"
            else:
                res[f], mism = "mismatch", mism + 1
        if win:
            res["window"] = "match" if wf <= dd <= wt else "mismatch"
            mism += res["window"] == "mismatch"
        inc = mism == 0 and gaps <= max_gaps
        why = None if inc else ("; ".join([f"{k}: {v}" for k, v in res.items() if v != "match"]))
        rows.append({"id": i, "target": x.get("target"), "criteria": res, "included": inc, "excluded_because": why, "completed": x.get("completed"), "source": s})
    inc = [r for r in rows if r["included"]]
    done = [x.get("completed") for x in deals]
    if deals and all(c is True for c in done):
        flags.append("every candidate is a completed deal: terminated, withdrawn and failed deals are absent, which can bias the range (selection flag FV-06)")
    if any(c is None for c in done):
        flags.append("completion status is not stated for some deals")
    if rows and len(inc) < len(rows) / 2:
        flags.append("the criteria exclude more than half of the candidates (V7-ENG3): check whether the window or the stage definition is hiding relevant deals")
    gap = None
    if len(inc) < min_n:
        gap = {"field": "included_deals", "consequence": f"{len(inc)} included deal(s), fewer than {min_n}: no benchmark range is built downstream and the shortfall is stated, not filled"}
    return {"reference_date": ref.isoformat(), "criteria_stated": {**{f: crit[f] for f in stated}, **({"window": win} if win else {})},
            "max_gaps": max_gaps, "min_n": min_n, "rule_ids": {"max_gaps_when_silent": "V7-ENG1", "min_included": "V7-ENG2", "more_than_half": "V7-ENG3", "dropped_undated": "V7-ENG4"},
            "approaches": {"rule_id": "V7-ENG5", "indications": [
                {"approach": "market", "applies": True, "why_unused": None},
                {"approach": "income", "applies": False, "why_unused": "This screen does not discount cash flows."},
                {"approach": "cost", "applies": False, "why_unused": "This screen does not rebuild the asset from replacement cost."},
            ], "reconciled_value": None},
            "dropped_ids": [r["id"] for r in rows if r.get("dropped")],
            "screen": rows, "included_ids": [r["id"] for r in inc], "n_included": len(inc), "n_candidates": len(rows), "gap": gap, "flags": flags,
            "note": "Comparability is the team's judgment; the screen records match, mismatch and gap per criterion. It says nothing on whether any deal is fair or a price is right.",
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
