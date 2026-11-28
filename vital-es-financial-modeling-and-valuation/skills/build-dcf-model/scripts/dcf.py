#!/usr/bin/env python3
"""Unrisked discounted cash flow for skill build-dcf-model. Deterministic, offline, standard library only.

Usage: dcf.py input.json [--pretty] [--rules PATH]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

This module is also the arithmetic core that calculate-risk-adjusted-npv, design-valuation-scenarios and analyze-valuation-sensitivity import
(functions operating_cash_flows, present_value, run_scenario); the other skills never re-implement it.

What it computes, per scenario (low, mid, high or the names the team gives) and per discount rate:
  operating cash flow(year) = net revenue x (1 - cogs% - opex%) - fixed costs, less tax on the positive part, less capex and working capital
  present value = sum of cash flow / (1 + r) ^ t, with t = year - valuation year (end-year convention) or t - 0.5 (mid-year, when asked)
  terminal value (only when the team supplies annual_change g with a source): CF_last x (1 + g) / (r - g), discounted with the last year's factor; r must exceed g
  share of the present value that comes from the terminal value is reported (no threshold is applied: rule FV-TERMINAL-SHARE is [CHECK])
It states unrisked values only. It rejects keys that apply a probability of success or choose a valuation (E_RISK: that belongs to
calculate-risk-adjusted-npv; E_ADOPT: the adopted valuation is HUMAN ONLY). Discount rates are inputs: the script ships no default rate;
a rate list must carry a source reference or the label HUMAN CHOICE, and the choice of rate is a human decision.
Date and year conventions (CONVENTION): calendar years; cash flows for years not after the valuation year are ignored and listed.
"""
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "references" / "rules" / "dcf-rules.json"
FORBIDDEN_RISK = ("probability_of_success", "pos", "risk_adjust", "risk_adjusted", "probability_weighted", "pos_weight", "cumulative_pos")
FORBIDDEN_ADOPT = ("adopted_valuation", "recommended_valuation", "point_value", "fair_value", "fair_price")


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def walk_keys(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield f"{path}.{k}" if path else k, k
            yield from walk_keys(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk_keys(v, f"{path}[{i}]")


def assert_single_currency(inp):
    """V1-ENG-FX / A1: two currency labels and no dated FX table is a stop. No combined figure is returned."""
    declared = str(inp.get("currency") or "").upper()
    found = set()

    def walk(o):
        if isinstance(o, dict):
            c = o.get("currency")
            if isinstance(c, str) and c.strip():
                found.add(c.strip().upper())
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(inp)
    extra = found - {declared}
    fx = inp.get("fx_table") if isinstance(inp.get("fx_table"), dict) else {}
    dated = bool(fx.get("as_of") or fx.get("date")) and bool(fx.get("pairs") or fx.get("rates"))
    if extra and not dated:
        raise InputError("E_FX", f"currencies {sorted(found)} and no dated fx_table (V1-ENG2). No combined figure is returned.")


def check_keys(inp):
    for p, k in walk_keys(inp):
        if k.lower() in FORBIDDEN_RISK:
            raise InputError("E_RISK", f"{p}: a probability of success is applied by calculate-risk-adjusted-npv, not here; this skill states unrisked values")
        if k.lower() in FORBIDDEN_ADOPT:
            raise InputError("E_ADOPT", f"{p}: the adopted valuation is HUMAN ONLY; this skill states ranges and recommends nothing")


def series(rows, label):
    if not isinstance(rows, list) or not rows:
        raise InputError("E_SERIES", f"{label}: a list of {{year, value}} rows is required")
    out = {}
    for r in rows:
        try:
            y, v = int(r["year"]), float(r.get("value", r.get("net")))
        except (KeyError, TypeError, ValueError):
            raise InputError("E_SERIES", f"{label}: each row needs year and value")
        if y in out:
            raise InputError("E_SERIES", f"{label}: year {y} appears twice")
        out[y] = v
    return out


def rate_list(inp):
    """V1-ENG1: a named method, the significant inputs, the currency, and whether the cash flows are expected or most likely. No default rate and no chosen rate."""
    rl = inp.get("discount_rates")
    if not isinstance(rl, dict) or not rl.get("values"):
        raise InputError("E_RATE", "discount_rates.values is required: the rate is a supplied input, never a default (V1-ENG1). No value is returned.")
    if not str(rl.get("method") or "").strip() or not isinstance(rl.get("significant_inputs"), list) or not rl["significant_inputs"]:
        raise InputError("E_RATE", "discount_rates needs a named method and the list of significant inputs (V1-ENG1). No value is returned.")
    if str(rl.get("currency") or "").upper() != str(inp.get("currency") or "").upper() or not rl.get("currency"):
        raise InputError("E_RATE", "discount_rates.currency must match the cash-flow currency (V1-ENG1). No value is returned.")
    if rl.get("cash_flow_kind") not in ("expected", "most_likely"):
        raise InputError("E_RATE", "discount_rates.cash_flow_kind is expected or most_likely (V1-ENG1). No value is returned.")
    if not (rl.get("source_ref") or str(rl.get("label", "")).upper() == "HUMAN CHOICE"):
        raise InputError("E_RATE", "discount_rates needs a source_ref or the label HUMAN CHOICE (the choice of rate is a human decision, V1-ENG1)")
    vals = [float(x) for x in rl["values"]]
    if any(v <= 0 or v >= 1 for v in vals):
        raise InputError("E_RATE", "each discount rate must lie between 0 and 1 (V1-ENG1). No value is returned.")
    return sorted(vals)


def resolve_terminal(term):
    """V1-ENG3: no perpetuity by default. A terminal value exists only when the team names the method and supplies its inputs with a source."""
    if not term:
        return None, None
    method = term.get("method")
    if method not in ("gordon_growth", "market_exit", "salvage"):
        raise InputError("E_TERMINAL", "terminal.method is gordon_growth, market_exit, or salvage, with sourced inputs (V1-ENG3). No value is returned.")
    if not term.get("source_ref"):
        raise InputError("E_TERMINAL", "terminal.source_ref is required (V1-ENG3). No value is returned.")
    if method == "gordon_growth":
        if term.get("annual_change") is None:
            raise InputError("E_TERMINAL", "gordon_growth needs annual_change and a source_ref (V1-ENG3). No value is returned.")
        return float(term["annual_change"]), None
    key = "exit_amount" if method == "market_exit" else "salvage_amount"
    if term.get(key) is None:
        raise InputError("E_TERMINAL", f"{method} needs {key} and a source_ref (V1-ENG3). No value is returned.")
    return None, float(term[key])


def assert_horizon(inp, years):
    """V1-ENG3: an exclusivity or patent end date ends the explicit forecast, plus only post-end years the team lists in a sourced erosion profile."""
    end = inp.get("exclusivity_end") or inp.get("patent_end")
    if not end:
        return []
    try:
        end_year = int(str(end)[:4])
    except ValueError:
        raise InputError("E_HORIZON", "exclusivity_end or patent_end must be a year or an ISO date (V1-ENG3). No value is returned.")
    late = sorted(y for y in years if y > end_year)
    erosion = inp.get("erosion") if isinstance(inp.get("erosion"), dict) else {}
    listed = set()
    for y in erosion.get("years") or []:
        try:
            listed.add(int(y))
        except (TypeError, ValueError):
            raise InputError("E_HORIZON", "erosion.years must be calendar years (V1-ENG3). No value is returned.")
    if late and not (erosion.get("source_ref") and set(late) <= listed):
        raise InputError("E_HORIZON", f"years {late} are after {end_year} and have no sourced erosion profile (V1-ENG3). No value is returned.")
    return late


def approach_statement(applies, rule_id):
    """Three approaches side by side. No reconciled single value."""
    unused = {
        "market": "This run does not rest on guideline transactions.",
        "income": "This run does not discount explicit cash flows.",
        "cost": "This run does not rebuild the asset from replacement cost.",
    }
    return {
        "rule_id": rule_id,
        "indications": [
            {"approach": name, "applies": name == applies, "why_unused": None if name == applies else unused[name]}
            for name in ("market", "income", "cost")
        ],
        "reconciled_value": None,
    }


def cost_params(c, name):
    c = c or {}
    out = {}
    for k in ("cogs_pct", "opex_pct", "tax_rate", "capex_pct", "nwc_pct_of_revenue_change"):
        v = float(c.get(k, 0.0))
        if not 0.0 <= v <= 1.0:
            raise InputError("E_COST", f"{name}.{k}: {v} is outside 0 to 1")
        out[k] = v
    if out["cogs_pct"] + out["opex_pct"] > 1.0:
        raise InputError("E_COST", f"{name}: cogs_pct plus opex_pct exceed 1")
    fx = c.get("fixed_costs", {})
    out["fixed_costs"] = {int(y): float(v) for y, v in fx.items()} if isinstance(fx, dict) else {}
    return out


def operating_cash_flows(net, cost):
    """Year -> cash flow. Tax is charged only on a positive operating result (no loss carry-forward is modeled: ENGINEERING RULE)."""
    years = sorted(net)
    out, prev = {}, 0.0
    for y in years:
        rev = net[y]
        op = rev * (1 - cost["cogs_pct"] - cost["opex_pct"]) - cost["fixed_costs"].get(y, 0.0)
        tax = max(op, 0.0) * cost["tax_rate"]
        capex = rev * cost["capex_pct"]
        nwc = (rev - prev) * cost["nwc_pct_of_revenue_change"]
        out[y] = op - tax - capex - nwc
        prev = rev
    return out


def present_value(cfs, rate, val_year, timing="end_year", terminal=None, terminal_amount=None):
    """Return (total, pv_by_year, terminal_pv). terminal = None or annual_change g (decimal, may be negative)."""
    pv, total, ignored = {}, 0.0, []
    off = 0.5 if timing == "mid_year" else 0.0
    last = None
    for y in sorted(cfs):
        if y <= val_year:
            ignored.append(y)
            continue
        t = (y - val_year) - off
        pv[y] = cfs[y] / (1 + rate) ** t
        total += pv[y]
        last = y
    tv_pv = 0.0
    if terminal is not None and last is not None:
        if rate <= terminal:
            raise InputError("E_TERMINAL", f"discount rate {rate} must exceed the terminal annual change {terminal}")
        tv = cfs[last] * (1 + terminal) / (rate - terminal)
        tv_pv = tv / (1 + rate) ** ((last - val_year) - off)
        total += tv_pv
    elif terminal_amount is not None and last is not None:
        tv_pv = terminal_amount / (1 + rate) ** ((last - val_year) - off)
        total += tv_pv
    return total, pv, tv_pv, ignored


def run_scenario(name, net, cost, rates, val_year, timing, terminal, terminal_amount=None):
    cfs = operating_cash_flows(net, cost)
    res = {}
    for r in rates:
        total, pv, tv_pv, ignored = present_value(cfs, r, val_year, timing, terminal, terminal_amount)
        res[f"{r:g}"] = {"npv": round(total, 2), "terminal_pv": round(tv_pv, 2),
                         "terminal_share": (round(tv_pv / total, 4) if total > 0 and terminal is not None else None),
                         "pv_by_year": {str(y): round(v, 2) for y, v in pv.items()}}
    return {"scenario": name, "cash_flows": {str(y): round(v, 2) for y, v in cfs.items()}, "by_rate": res, "years_ignored": ignored}


def run(inp, rules_path=None):
    rules = {r["id"]: r for r in json.loads(Path(rules_path or RULES).read_text())["rules"]}
    check_keys(inp)
    if not (inp.get("asset") or {}).get("name"):
        raise InputError("E_ASSET", "asset.name is required")
    try:
        vdate = dt.date.fromisoformat(str(inp.get("valuation_date")))
    except ValueError:
        raise InputError("E_DATE", "valuation_date must be an ISO date")
    if not inp.get("currency"):
        raise InputError("E_CURRENCY", "one currency is required; nothing is converted")
    assert_single_currency(inp)
    timing = inp.get("timing", "end_year")
    if timing not in ("end_year", "mid_year"):
        raise InputError("E_TIMING", "timing is end_year or mid_year")
    rates = rate_list(inp)
    scen = inp.get("scenarios")
    if not isinstance(scen, list) or not scen:
        raise InputError("E_SCENARIO", "scenarios: at least one is required")
    g, terminal_amount = resolve_terminal(inp.get("terminal"))
    out, gaps, flags = [], [], []
    seen = set()
    for s in scen:
        nm = s.get("name")
        if not nm or nm in seen:
            raise InputError("E_SCENARIO", f"scenario name missing or repeated: {nm!r}")
        seen.add(nm)
        net = series(s.get("net_revenue"), f"{nm}.net_revenue")
        late = assert_horizon(inp, list(net))
        if late:
            flags.append(f"years {late} are after the exclusivity or patent end and are included only because the team supplied a sourced erosion profile (V1-ENG3)")
        if s.get("cost_structure") is None:
            gaps.append({"scenario": nm, "field": "cost_structure", "consequence": "no cost structure supplied: costs are taken as zero, so the value is a revenue-only upper bound and must not be read as a valuation"})
        out.append(run_scenario(nm, net, cost_params(s.get("cost_structure"), nm), rates, vdate.year, timing, g, terminal_amount))
    msgs = []
    if "FV-TERMINAL-SHARE" in rules and rules["FV-TERMINAL-SHARE"]["status"] == "[CHECK]":
        msgs.append("[CHECK] FV-TERMINAL-SHARE: no registered threshold for a terminal-value share; the share is reported and no flag is raised")
    if g is None and terminal_amount is None:
        flags.append("no terminal value: value after the last explicit year is zero (V1-ENG3). A terminal value is added only when the team names the method and supplies sourced inputs.")
    npvs = [v["npv"] for sc in out for v in sc["by_rate"].values()]
    return {"asset": inp["asset"]["name"], "valuation_date": vdate.isoformat(), "currency": inp["currency"], "timing": timing,
            "approaches": approach_statement("income", "V1-ENG4"),
            "basis": "UNRISKED present values; no probability of success applied (see calculate-risk-adjusted-npv)",
            "discount_rates": {"values": rates, "source_ref": inp["discount_rates"].get("source_ref"), "label": "HUMAN CHOICE: the rate is chosen by a person; shown here as a range"},
            "scenarios": out, "range": {"low": min(npvs), "high": max(npvs)}, "adopted_valuation": "HUMAN ONLY", "recommended_valuation": None,
            "gaps": gaps, "flags": flags, "checks": msgs}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        rp = argv[argv.index("--rules") + 1] if "--rules" in argv else None
        args = [a for a in args if a != rp]
        out = run(json.loads(Path(args[0]).read_text()), rp)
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
