#!/usr/bin/env python3
"""Combine team-entered low/base/high driver ranges through a team-written formula. Never supplies a range, weight or distribution.

Input JSON:
{"asset","output_unit","formula":"a * b","decider","finance_owner",
 "drivers":{"a":{"low","base","high","owner","range_set_by","source"}},
 "scenarios":[{"name","driver_values":{"a":n},"trigger","move","move_kind","move_owner"}]}
Output: envelope (every driver at its own low, base, high together), one-way swing per driver (others at base), scenario values, findings.
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refuses (a missing or unordered range, a range without a setter, a bad formula, malformed input).
"""
import ast
import json
import operator
import sys

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def _names(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


def _eval(node, values):
    if isinstance(node, ast.Expression):
        return _eval(node.body, values)
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        right = _eval(node.right, values)
        left = _eval(node.left, values)
        if isinstance(node.op, ast.Div) and right == 0:
            raise ValueError("formula divides by zero at the entered values")
        return _OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_eval(node.operand, values)
    if isinstance(node, ast.Name):
        return values[node.id]
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    raise ValueError("formula may use only driver names, numbers, + - * / and unary minus")


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def parse(doc):
    """Validate the refusal conditions and return (tree, drivers)."""
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    formula = str(doc.get("formula") or "").strip()
    if not formula:
        raise ValueError("no formula. The team writes the formula; the script does not.")
    drivers = doc.get("drivers")
    if not isinstance(drivers, dict) or not drivers:
        raise ValueError("input needs a non-empty 'drivers' object")
    for name, d in drivers.items():
        if not isinstance(d, dict):
            raise ValueError("driver %r is not an object" % name)
        for k in ("low", "base", "high"):
            if not _num(d.get(k)):
                raise ValueError("driver %r: %s is missing or not a number. The script supplies no default range." % (name, k))
        if not (d["low"] <= d["base"] <= d["high"]):
            raise ValueError("driver %r: needs low <= base <= high as entered by the team" % name)
        if not str(d.get("range_set_by") or "").strip():
            raise ValueError("driver %r: a range without a named setter. The script does not accept an unattributed range." % name)
    try:
        tree = ast.parse(formula, mode="eval")
    except SyntaxError:
        raise ValueError("formula does not parse")
    unknown = _names(tree) - set(drivers)
    if unknown:
        raise ValueError("formula uses names with no entered range: %s" % ", ".join(sorted(unknown)))
    _eval(tree, {n: drivers[n]["base"] for n in drivers if n in _names(tree)})  # surfaces bad syntax early
    return tree, drivers


def compute(doc):
    tree, drivers = parse(doc)
    used = _names(tree)

    def val(point_for):
        return _eval(tree, {n: drivers[n][point_for(n)] for n in used})

    envelope = {b: val(lambda n, b=b: b) for b in ("low", "base", "high")}
    base = {n: drivers[n]["base"] for n in used}
    tornado = []
    for n in sorted(used):
        lo = _eval(tree, dict(base, **{n: drivers[n]["low"]}))
        hi = _eval(tree, dict(base, **{n: drivers[n]["high"]}))
        tornado.append({"driver": n, "at_low": lo, "at_high": hi, "swing": abs(hi - lo)})
    tornado.sort(key=lambda r: (-r["swing"], r["driver"]))
    scen = []
    for s in doc.get("scenarios") or []:
        dv = s.get("driver_values")
        if not isinstance(dv, dict) or any(n not in dv or not _num(dv[n]) for n in used):
            raise ValueError("scenario %r: needs a number for every driver in the formula. The script fills none from base." % s.get("name"))
        scen.append({"name": s.get("name"), "value": _eval(tree, {n: dv[n] for n in used})})
    return {"envelope": envelope, "tornado": tornado, "scenarios": scen, "unused_drivers": sorted(set(drivers) - used)}


def lint(doc):
    tree, drivers = parse(doc)
    f = []
    for n, d in sorted(drivers.items()):
        if not str(d.get("owner") or "").strip():
            f.append((n, "owner: [GAP]"))
        if not str(d.get("source") or "").strip():
            f.append((n, "source: [GAP]"))
    for n in sorted(set(drivers) - _names(tree)):
        f.append((n, "driver is not in the formula; it moves nothing"))
    scen = doc.get("scenarios") or []
    if not scen:
        f.append(("scenarios", "scenarios: [GAP] (no scenario with a trigger and a move)"))
    for i, s in enumerate(scen, 1):
        label = "scenario %d (%s)" % (i, s.get("name") or "unnamed")
        has_t, has_m = bool(str(s.get("trigger") or "").strip()), bool(str(s.get("move") or "").strip())
        if not has_t and not has_m:
            f.append((label, "trigger: [GAP]; move: [GAP]"))
        elif not has_t:
            f.append((label, "trigger: [GAP] (a move with no trigger)"))
        elif not has_m:
            f.append((label, "move: [GAP] (a trigger with no move)"))
        elif not str(s.get("move_owner") or "").strip():
            f.append((label, "move owner: [GAP]"))
    for field in ("decider", "finance_owner"):
        if not str(doc.get(field) or "").strip():
            f.append((field, "%s: [GAP]" % field))
    return f


def main(argv):
    if len(argv) != 2:
        print("usage: scenario_bands.py scenario-input.json", file=sys.stderr)
        return 2
    try:
        doc = json.load(open(argv[1], encoding="utf-8"))
        result = compute(doc)
        findings = lint(doc)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    unit = doc.get("output_unit") or "unit [GAP]"
    print("Envelope (every driver at its own low / base / high together; not P10 / P50 / P90 unless the team states it), %s:" % unit)
    for b in ("low", "base", "high"):
        print("  %s: %s" % (b, round(result["envelope"][b], 6)))
    print("Tornado (one driver moves, others at base; ranks uncertainty, people decide priority):")
    for i, r in enumerate(result["tornado"], 1):
        print("  %d. %s: at low %s, at high %s, swing %s" % (i, r["driver"], round(r["at_low"], 6), round(r["at_high"], 6), round(r["swing"], 6)))
    for s in result["scenarios"]:
        print("Scenario %s: %s" % (s["name"], round(s["value"], 6)))
    print("No scenario is recommended. The decider accepts the posture.")
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
