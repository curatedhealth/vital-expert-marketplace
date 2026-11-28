#!/usr/bin/env python3
"""Risk-adjusted NPV (rNPV) for skill calculate-risk-adjusted-npv. Deterministic, offline, standard library only.

Usage: rnpv.py input.json [--pretty] [--rules PATH]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

The unrisked arithmetic (operating cash flows, present value, terminal value) is imported from the sibling skill build-dcf-model
(scripts/dcf.py); nothing is re-implemented here.

Model (the structure of the rNPV method as described in the registered WIPO guide, VP-V-002, VP-V-003; the stage layout is the plugin's own):
  stages = development stages in order, each with a cost range, the years it runs and a probability of success to the next stage
  reach probability of stage k   = product of the success probabilities of the stages before k   (stage 1 is reached with probability 1)
  cumulative probability of success = product of all stage probabilities (approval and launch)
  rNPV = sum over stages (reach probability x PV of the stage cost, spread evenly over its years)  [costs enter as negatives]
         + cumulative probability x PV of the post-launch cash flows (and the terminal value, when the team supplied one)
  The same discount rate is applied to every term; the probability of success is applied ONCE, here (a series already risk-adjusted is refused: E_DOUBLE).
Scenario pairing (ENGINEERING RULE FV-SCENARIO-PAIRING): scenario "low" uses the low probability and the HIGH cost, "mid" the mid values, "high" the high
probability and the LOW cost; a scenario with another name must say its level. The values are the team's; the script ships none.
The result is a range over scenarios and discount rates, never a point; the adopted valuation and the choice of rate are HUMAN ONLY. No fairness or solvency view.
Date and year conventions (CONVENTION): as dcf.py; development costs are spread evenly over the stage years; costs are taken before tax (no tax shield modeled).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "build-dcf-model" / "scripts"))
import dcf  # noqa: E402

RULES = HERE.parent / "references" / "rules" / "rnpv-rules.json"
InputError = dcf.InputError
LEVELS = ("low", "mid", "high")
COST_OF = {"low": "high", "mid": "mid", "high": "low"}


def level_of(s):
    lv = s.get("level") or s.get("name")
    if lv not in LEVELS:
        raise InputError("E_SCENARIO", f"scenario {s.get('name')!r}: name it low, mid or high or give level")
    return lv


def rng(x, label):
    try:
        l, m, h = (float(x[k]) for k in LEVELS)
    except (KeyError, TypeError, ValueError):
        raise InputError("E_RANGE", f"{label}: low, mid and high are required numbers")
    if not l <= m <= h:
        raise InputError("E_RANGE", f"{label}: need low <= mid <= high")
    return {"low": l, "mid": m, "high": h}


def cost_or_gap(x, label):
    """A missing stage cost is a gap, not an invented number. An ill-ordered range still stops."""
    if x is None or x == "[GAP]":
        return None
    if isinstance(x, dict) and any(x.get(k) in (None, "", "[GAP]") for k in LEVELS):
        return None
    return rng(x, label)


def stage_table(stages):
    if not isinstance(stages, list) or not stages:
        raise InputError("E_STAGES", "stages: at least one development stage is required")
    out, last_end = [], None
    for i, st in enumerate(stages):
        nm = st.get("name") or f"stage {i + 1}"
        yrs = st.get("years")
        if not isinstance(yrs, list) or not yrs or sorted(yrs) != yrs or len(set(yrs)) != len(yrs):
            raise InputError("E_STAGES", f"{nm}: years must be a sorted list of distinct calendar years")
        if last_end is not None and yrs[0] <= last_end:
            raise InputError("E_STAGES", f"{nm}: starts in {yrs[0]}, not after the previous stage ends in {last_end}")
        last_end = yrs[-1]
        p = rng(st.get("prob_success"), f"{nm}.prob_success")
        if any(not 0.0 < v <= 1.0 for v in p.values()):
            raise InputError("E_PROB", f"{nm}: probabilities must lie in (0, 1]")
        if not st.get("source_ref"):
            raise InputError("E_SOURCE", f"{nm}: a probability needs a source_ref (the timeline register row, a benchmark stratum or a labelled team assumption)")
        out.append({"name": nm, "years": yrs, "cost": cost_or_gap(st.get("cost"), f"{nm}.cost"), "p": p, "source_ref": st["source_ref"]})
    return out


def pos_cascade(stages, lv):
    reach, c = [], 1.0
    for st in stages:
        reach.append(c)
        c *= st["p"][lv]
    return reach, c


def stage_cost_pv(stages, reach, lv, rate, val_year, timing, nd=2):
    off = 0.5 if timing == "mid_year" else 0.0
    total, rows = 0.0, []
    for st, r in zip(stages, reach):
        per_year = st["cost"][COST_OF[lv]] / len(st["years"])
        pv = sum(per_year / (1 + rate) ** ((y - val_year) - off) for y in st["years"] if y > val_year)
        rows.append({"stage": st["name"], "reach_probability": round(r, 6), "pv_cost_unweighted": rd(pv, nd), "pv_cost_weighted": rd(r * pv, nd)})
        total += r * pv
    return total, rows


def rd(x, nd):
    return x if nd is None else round(x, nd)


def run(inp, rules_path=None, nd=2):
    """nd = digits kept in the output (None keeps full precision; the sensitivity skill uses that)."""
    rules = {r["id"]: r for r in json.loads(Path(rules_path or RULES).read_text())["rules"]}
    for p, k in dcf.walk_keys({x: y for x, y in inp.items() if x not in ("stages",)}):
        if k.lower() in dcf.FORBIDDEN_ADOPT:
            raise InputError("E_ADOPT", f"{p}: the adopted valuation is HUMAN ONLY; this skill states ranges and recommends nothing")
    if inp.get("series_risk_adjusted"):
        raise InputError("E_DOUBLE", "the revenue or cash-flow series is already risk-adjusted; applying the probability of success again would count the risk twice (FV-03)")
    if not (inp.get("asset") or {}).get("name"):
        raise InputError("E_ASSET", "asset.name is required")
    import datetime as dt
    try:
        vdate = dt.date.fromisoformat(str(inp.get("valuation_date")))
    except ValueError:
        raise InputError("E_DATE", "valuation_date must be an ISO date")
    if not inp.get("currency"):
        raise InputError("E_CURRENCY", "one currency is required; nothing is converted")
    dcf.assert_single_currency(inp)
    timing = inp.get("timing", "end_year")
    rates = dcf.rate_list(inp)
    stages = stage_table(inp.get("stages"))
    if any(st["cost"] is None for st in stages):
        reach, _ = pos_cascade(stages, "mid")
        # One rate is enough to show the sourced-stage cost. The rNPV itself is not computed.
        rate = rates[0]
        sourced = []
        total = 0.0
        for st, rch in zip(stages, reach):
            if st["cost"] is None:
                continue
            per_year = st["cost"]["mid"] / len(st["years"])
            pv = sum(per_year / (1 + rate) ** (y - vdate.year) for y in st["years"] if y > vdate.year)
            weighted = rch * pv
            total += weighted
            sourced.append({"stage": st["name"], "reach_probability": round(rch, 6), "pv_cost_weighted": round(weighted, nd or 6)})
        return {"refused": True, "code": "E_RANGE", "rule_id": "V2-ENG1",
                "sourced_stage_cost_pv": round(total, nd or 6), "sourced_stages": sourced,
                "note": "probability-weighted cost of the sourced stages only. No rNPV is returned.",
                "adopted_valuation": "HUMAN ONLY", "recommended_valuation": None}
    g, terminal_amount = dcf.resolve_terminal(inp.get("terminal"))
    scen = inp.get("scenarios")
    if not isinstance(scen, list) or not scen:
        raise InputError("E_SCENARIO", "scenarios: at least one is required")
    out, flags, seen = [], [], set()
    for s in scen:
        nm = s.get("name")
        if not nm or nm in seen:
            raise InputError("E_SCENARIO", f"scenario name missing or repeated: {nm!r}")
        seen.add(nm)
        lv = level_of(s)
        net = dcf.series(s.get("net_revenue"), f"{nm}.net_revenue")
        dcf.assert_horizon(inp, list(net))
        if min(net) <= stages[-1]["years"][-1]:
            raise InputError("E_SEQUENCE", f"{nm}: revenue starts in {min(net)}, not after the last development stage ends in {stages[-1]['years'][-1]}")
        cfs = dcf.operating_cash_flows(net, dcf.cost_params(s.get("cost_structure"), nm))
        reach, cum = pos_cascade(stages, lv)
        by_rate = {}
        for r in rates:
            launch_pv, _, tv_pv, _ = dcf.present_value(cfs, r, vdate.year, timing, g, terminal_amount)
            cost_w, rows = stage_cost_pv(stages, reach, lv, r, vdate.year, timing, nd)
            cost_u = sum(x["pv_cost_unweighted"] for x in rows)
            by_rate[f"{r:g}"] = {"rnpv": rd(cum * launch_pv - cost_w, nd), "unrisked_npv": rd(launch_pv - cost_u, nd),
                                  "launch_pv_unweighted": rd(launch_pv, nd), "terminal_pv_unweighted": rd(tv_pv, nd),
                                  "expected_development_cost_pv": rd(cost_w, nd), "stages": rows}
        out.append({"scenario": nm, "level": lv, "cumulative_probability_of_success": round(cum, 6), "reach_probabilities": [round(x, 6) for x in reach], "by_rate": by_rate})
    vals = [v["rnpv"] for sc in out for v in sc["by_rate"].values()]
    msgs = []
    if rules.get("FV-RATE-CHOICE", {}).get("status") == "[CHECK]":
        msgs.append("[CHECK] FV-RATE-CHOICE: no registered default or range for a biotech discount rate; the rates are the team's input and a human choice")
    if g is None and terminal_amount is None:
        flags.append("no terminal value: value after the last explicit year is zero (V1-ENG3). A terminal value is added only when the team names the method and supplies sourced inputs.")
    return {"asset": inp["asset"]["name"], "valuation_date": vdate.isoformat(), "currency": inp["currency"], "timing": timing,
            "approaches": dcf.approach_statement("income", "V2-ENG2"),
            "basis": "RISK-ADJUSTED once: probability of success applied here to the post-launch cash flows and to the development costs by reach probability; undiscounted outputs do not exist",
            "discount_rates": {"values": rates, "source_ref": inp["discount_rates"].get("source_ref"), "label": "HUMAN CHOICE: the rate is chosen by a person; shown as a range"},
            "scenarios": out, "range": {"low": min(vals), "high": max(vals)}, "adopted_valuation": "HUMAN ONLY", "recommended_valuation": None,
            "final_probability_of_success": "HUMAN ONLY", "flags": flags, "checks": msgs}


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
