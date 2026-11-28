#!/usr/bin/env python3
"""One-at-a-time sensitivity, tornado ranking and switching values for skill analyze-valuation-sensitivity. Deterministic, offline.

Usage: sensitivity.py input.json [--pretty]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

The input is the rNPV input of calculate-risk-adjusted-npv plus a "sensitivity" block. The model is imported from that skill (scripts/rnpv.py); nothing is
re-implemented here. The base case is the scenario named "mid" at the chosen discount rate. Each driver is moved alone, the others held at base:
  revenue        net revenue x low scale / high scale
  pos            every stage probability x low scale / high scale (capped at 1)
  cost           every development cost x low scale / high scale
  launch_delay   revenue shifted later by delay_years (low case) or unchanged (high case)
  discount_rate  the lowest and the highest rate of the supplied list (the rate is a human choice; this shows what the choice is worth)
Swing = value at the high end minus value at the low end (the sign is kept); drivers are ranked by absolute swing (ENGINEERING RULE FV-TORNADO-RANK).
Switching value: the scale of revenue (or of probability) at which the base rNPV equals the threshold the team names (default 0), found by bisection to a tolerance of 1e-6; reported "not reached in range" when
the sign does not change between 0 and the upper bound. The result describes what would change a call; it recommends nothing and the adopted valuation is HUMAN ONLY.
"""
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "calculate-risk-adjusted-npv" / "scripts"))
import rnpv  # noqa: E402

InputError = rnpv.InputError
DRIVERS = ("revenue", "pos", "cost", "launch_delay", "discount_rate")


def mid_value(inp, rate):
    """rNPV of the mid scenario at one rate (the whole model is re-run; the probability is applied once, inside rnpv)."""
    d = copy.deepcopy(inp)
    d["scenarios"] = [s for s in d["scenarios"] if (s.get("level") or s.get("name")) == "mid"]
    if not d["scenarios"]:
        raise InputError("E_BASE", "a scenario named mid (or with level mid) is the base case and is required")
    kept = dict(inp.get("discount_rates") or {})
    kept["values"] = [rate]
    d["discount_rates"] = kept
    out = rnpv.run(d, nd=None)
    if out.get("refused"):
        raise InputError(out.get("code") or "E_RANGE", "rNPV stopped. No value is returned (V2-ENG1).")
    return out["scenarios"][0]["by_rate"][f"{rate:g}"]["rnpv"]


def scaled(inp, driver, k, delay=0):
    d = copy.deepcopy(inp)
    if driver == "revenue":
        for s in d["scenarios"]:
            for r in s["net_revenue"]:
                r["value"] = r.get("value", r.get("net")) * k
                r.pop("net", None)
    elif driver == "pos":
        for st in d["stages"]:
            st["prob_success"] = {lv: min(1.0, v * k) for lv, v in st["prob_success"].items()}
    elif driver == "cost":
        for st in d["stages"]:
            st["cost"] = {lv: v * k for lv, v in st["cost"].items()}
    elif driver == "launch_delay":
        for s in d["scenarios"]:
            for r in s["net_revenue"]:
                r["year"] += delay
    return d


def switching(inp, rate, driver, threshold, hi):
    f = lambda k: mid_value(scaled(inp, driver, k), rate) - threshold
    lo0 = 1e-9      # a scale of exactly 0 would make every probability 0, which the model refuses
    lo_v, hi_v = f(lo0), f(hi)
    if lo_v == 0:
        return {"driver": driver, "switching_scale": 0.0}
    if (lo_v < 0) == (hi_v < 0):
        return {"driver": driver, "switching_scale": None, "note": f"not reached between scale 0 and {hi:g}"}
    a, b = lo0, hi
    for _ in range(200):
        m = (a + b) / 2
        if (f(m) < 0) == (lo_v < 0):
            a = m
        else:
            b = m
        if b - a < 1e-9:
            break
    return {"driver": driver, "switching_scale": round((a + b) / 2, 6), "threshold": threshold, "base_scale": 1.0}


def _scale_ok(sc):
    try:
        return sc is not None and 0 <= float(sc["low"]) <= 1.0 <= float(sc["high"])
    except (KeyError, TypeError, ValueError):
        return False


def run(inp):
    sens = inp.get("sensitivity") or {}
    rates = [float(x) for x in (inp.get("discount_rates") or {}).get("values", [])]
    rate = float(sens.get("rate", rates[0] if rates else 0))
    if rate not in rates:
        raise InputError("E_RATE", "sensitivity.rate must be one of discount_rates.values (the rate itself is a human choice)")
    # V5-ENG1: every scaled driver needs a team scale. Omitting the driver does not waive the stop, and no value is returned.
    missing = [w for w in ("revenue", "pos", "cost") if not _scale_ok(sens.get(f"{w}_scale"))]
    if missing:
        raise InputError("E_SCALE", f"{', '.join(missing)}_scale needs low <= 1 <= high, supplied by the team (V5-ENG1). No value is returned.")
    wanted = sens.get("drivers") or list(DRIVERS)
    for w in wanted:
        if w not in DRIVERS:
            raise InputError("E_DRIVER", f"unknown driver {w!r}; known: {', '.join(DRIVERS)}")
    base = mid_value(inp, rate)
    rows = []
    for w in wanted:
        if w == "discount_rate":
            vlo, vhi = mid_value(inp, max(rates)), mid_value(inp, min(rates))
            rows.append({"driver": w, "low_case": f"rate {max(rates):g}", "high_case": f"rate {min(rates):g}", "value_low": vlo, "value_high": vhi})
            continue
        if w == "launch_delay":
            n = int(sens.get("delay_years", 1))
            if n < 1:
                raise InputError("E_DRIVER", "delay_years must be at least 1")
            rows.append({"driver": w, "low_case": f"{n} year(s) later", "high_case": "as planned", "value_low": mid_value(scaled(inp, w, 1.0, n), rate), "value_high": base})
            continue
        sc = sens.get(f"{w}_scale")
        if not _scale_ok(sc):
            raise InputError("E_SCALE", f"{w}_scale needs low <= 1 <= high, supplied by the team (V5-ENG1). No value is returned.")
        rows.append({"driver": w, "low_case": f"x{float(sc['low']):g}", "high_case": f"x{float(sc['high']):g}",
                     "value_low": mid_value(scaled(inp, w, float(sc["low"])), rate), "value_high": mid_value(scaled(inp, w, float(sc["high"])), rate)})
    for r in rows:
        r["swing"] = round(r["value_high"] - r["value_low"], 2)
        r["value_low"], r["value_high"] = round(r["value_low"], 2), round(r["value_high"], 2)
    ranked = sorted(rows, key=lambda r: -abs(r["swing"]))
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    thr = float(sens.get("switching_threshold", 0.0))
    sw = [switching(inp, rate, d, thr, float(sens.get("switching_upper", 10.0))) for d in ("revenue", "pos") if d in wanted]
    return {"asset": (inp.get("asset") or {}).get("name"), "currency": inp.get("currency"),
            "approaches": rnpv.dcf.approach_statement("income", "V5-ENG2"),
            "base_case": {"scenario": "mid", "rate": rate, "rnpv": round(base, 2)},
            "tornado": ranked, "switching_values": sw,
            "note": "Each driver is moved alone. The ranking is by absolute swing and describes the model, not the asset. The rate is a human choice. The adopted valuation is HUMAN ONLY and nothing is recommended.",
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
