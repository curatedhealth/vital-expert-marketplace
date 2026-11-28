#!/usr/bin/env python3
"""Build the payload for the Navigator methods_risk_tornado / methods_scenario tools from a pos_chain input.

Usage: tornado_inputs.py input.json
Prints {"parameters": {...}, "formula": "...", "periods": 1, "expected_overall_mid": x}.
The Navigator calculator only replays what a person supplied; this script lets a reviewer cross-check
scripts/pos_chain.py against it. Names: p_<transition> for benchmark rates, a_<adjustment id> for mid multipliers.
Clipping at 1.0 is not replicated by the formula; the script refuses inputs where clipping would bind.
"""
import ast
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pos_chain as pc  # noqa: E402


def safe_name(s):
    return re.sub(r"[^A-Za-z0-9_]", "_", s)


def build(data):
    out = pc.run(data)
    bench = out["benchmark"]
    params, terms = {}, []
    adjs = data.get("adjustments", [])
    by_t = {}
    for a in adjs:
        by_t.setdefault(a["transition"], []).append(a)
    for t, p in zip(bench["transitions"], bench["pos"]):
        pn = f"p_{t}"
        params[pn] = p
        factors = [pn]
        for a in by_t.get(t, []):
            an = "a_" + safe_name(a["id"])
            params[an] = float(a["multiplier_mid"])
            factors.append(an)
        if p * pc.chain(float(a["multiplier_mid"]) for a in by_t.get(t, [])) > 1:
            raise pc.RuleError("E_CLIP", f"{t}: adjusted rate exceeds 1; the formula cannot replay clipping")
        terms.append("(" + "*".join(factors) + ")")
    return {"parameters": params, "formula": "*".join(terms), "periods": 1,
            "expected_overall_mid": out["adjusted"]["mid"]["overall"]}


def evaluate(formula, params):
    """Restricted arithmetic evaluation, for tests and reviewers."""
    tree = ast.parse(formula, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Expression, ast.BinOp, ast.Mult, ast.Name, ast.Load, ast.Constant)):
            raise ValueError("formula must be products of named parameters")
    return eval(compile(tree, "<f>", "eval"), {"__builtins__": {}}, dict(params))


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        print(json.dumps(build(json.loads(Path(argv[1]).read_text()))))
    except pc.RuleError as e:
        print(json.dumps({"ok": False, "error": e.code, "rule": e.rule, "message": e.message}))
        return 1
    except (OSError, ValueError, KeyError) as e:
        print(f"cannot read input: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
