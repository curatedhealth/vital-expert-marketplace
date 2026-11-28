#!/usr/bin/env python3
"""Scenario table for skill design-valuation-scenarios. Deterministic, offline, standard library only.

Usage: scenarios.py input.json [--pretty]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

Input: drivers [{name, unit, direction (higher_is_better|lower_is_better), low, mid, high, source_ref, owner}], required_drivers [names],
       named_scenarios [{name, settings {driver: low|mid|high}, weight (optional)}].
Output: the standard three-scenario table by the pairing rule (ENGINEERING RULE FV-SCENARIO-PAIRING): the "low" scenario takes the adverse end of every driver (the low value
of a higher-is-better driver, the high value of a lower-is-better one), "mid" the middle, "high" the favorable end; the named scenarios; coverage of the required drivers;
the weights check. It invents no scenario probability: weights are the team's, all present or none, summing to 1; no expected value is computed here.
Every driver needs a source_ref or the label TEAM ASSUMPTION with an owner. The script recommends nothing.
"""
import json
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[3] / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))
import value_screen  # noqa: E402

TOL = 1e-6


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def pick(d, lv):
    return d[lv]


def adverse(d):
    return "low" if d["direction"] == "higher_is_better" else "high"


def favorable(d):
    return "high" if d["direction"] == "higher_is_better" else "low"


def run(inp):
    drivers = inp.get("drivers")
    if not isinstance(drivers, list) or not drivers:
        raise InputError("E_DRIVERS", "drivers: at least one is required")
    seen, gaps = {}, []
    for d in drivers:
        nm = d.get("name")
        if not nm or nm in seen:
            raise InputError("E_DRIVERS", f"driver name missing or repeated: {nm!r}")
        if d.get("direction") not in ("higher_is_better", "lower_is_better"):
            raise InputError("E_DIRECTION", f"{nm}: direction is higher_is_better or lower_is_better")
        try:
            lo, mid, hi = (float(d[k]) for k in ("low", "mid", "high"))
        except (KeyError, TypeError, ValueError):
            raise InputError("E_RANGE", f"{nm}: low, mid and high are required numbers")
        if not lo <= mid <= hi:
            raise InputError("E_RANGE", f"{nm}: need low <= mid <= high (low and high are the numeric ends; the direction says which end is adverse)")
        if not (d.get("source_ref") or (str(d.get("label", "")).upper() == "TEAM ASSUMPTION" and d.get("owner"))):
            raise InputError("E_SOURCE", f"{nm}: needs a source_ref, or the label TEAM ASSUMPTION with a named owner")
        seen[nm] = d
    req = inp.get("required_drivers") or []
    for r in req:
        if r not in seen:
            gaps.append({"driver": r, "consequence": f"required driver {r!r} has no range: scenarios that need it cannot be built and the gap is stated, not filled"})
    table = []
    for sc, fn in (("low", adverse), ("mid", lambda d: "mid"), ("high", favorable)):
        table.append({"scenario": sc, "values": {nm: pick(d, fn(d)) for nm, d in seen.items()}, "ends": {nm: fn(d) for nm, d in seen.items()}})
    named, weights = [], []
    for s in inp.get("named_scenarios") or []:
        for k, lv in (s.get("settings") or {}).items():
            if k not in seen:
                raise InputError("E_UNKNOWN_DRIVER", f"scenario {s.get('name')!r} names an unknown driver {k!r}")
            if lv not in ("low", "mid", "high"):
                raise InputError("E_LEVEL", f"scenario {s.get('name')!r}: setting for {k!r} is low, mid or high")
        missing = [k for k in seen if k not in (s.get("settings") or {})]
        named.append({"scenario": s.get("name"), "values": {k: pick(seen[k], lv) for k, lv in (s.get("settings") or {}).items()}, "drivers_not_set": missing})
        if s.get("weight") is not None:
            weights.append(float(s["weight"]))
    n_named = len(inp.get("named_scenarios") or [])
    if weights:
        if len(weights) != n_named:
            raise InputError("E_WEIGHT", "weights are given for some named scenarios and not others: all or none")
        if abs(sum(weights) - 1.0) > TOL or any(w < 0 for w in weights):
            raise InputError("E_WEIGHT", f"weights must be non-negative and sum to 1 (sum {sum(weights):g})")
    out = {"drivers": [{"name": n, "unit": d.get("unit"), "direction": d["direction"], "range": {k: d[k] for k in ("low", "mid", "high")}, "source_ref": d.get("source_ref"), "owner": d.get("owner")} for n, d in seen.items()],
           "scenario_table": table, "named_scenarios": named, "gaps": gaps,
           "weights": {"supplied": bool(weights), "sum": (round(sum(weights), 6) if weights else None),
                       "note": "scenario probabilities are the team's; none is invented and no expected value is computed here"},
           "conflicts": value_screen.conflict_block(inp, "V4-ENG1"),
           "note": "The pairing puts every adverse end in the low scenario and every favorable end in the high one; the range is not a confidence interval. Nothing is recommended.",
           "adopted_valuation": "HUMAN ONLY"}
    return out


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
