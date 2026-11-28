#!/usr/bin/env python3
"""Synthesis of benchmark ranges with a side-by-side valuation cross-check for skill synthesize-market-standard-terms. Deterministic, offline.

Usage: market_standard.py input.json [--pretty]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

Input: benchmarks (the output of compare-deal-terms-to-benchmarks, or the same fields), valuation_range {low, high, currency, pointer} (the rNPV range, optional),
       deal_value_field (the benchmark field to set beside it), caveats [text].
Output per field: n, range, dispersion (high / low when low > 0), thin-data flag (n at or below the thin limit, default 4: ENGINEERING RULE FV-THIN-N), and the plugin's caveats.
Cross-check: when a valuation range and a deal-value field are both supplied (same currency), the two intervals are shown side by side with arithmetic overlap; they are never merged, reconciled
or averaged. The words "market standard" are used only as the name of this synthesis; the script never says that a term or a price is fair, right or recommended (E_FAIRNESS on such input).
"""
import json
import re
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[3] / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))
import value_screen  # noqa: E402

PHRASES = [r"\bfair (value|price|market value)\b", r"\bis (a )?fair\b", r"\bundervalued\b", r"\bovervalued\b", r"\boverpay", r"\bwe recommend\b", r"\bshould (accept|offer|pay|bid|walk)\b", r"\bsolven", r"\b(is|are|as|be|the|a) market[- ]standard\b", r"\bmarket[- ]standard (is|are)\b"]


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def run(inp):
    for k in ("fair_value", "adopted_valuation", "recommended_terms", "market_price"):
        if k in inp:
            raise InputError("E_FAIRNESS", f"{k!r}: no fair value, market price or adopted valuation is stated here (HUMAN ONLY)")
    for c in inp.get("caveats") or []:
        for rx in PHRASES:
            if re.search(rx, str(c), re.I):
                raise InputError("E_FAIRNESS", f"caveat {c[:60]!r}: states a fairness, price or recommendation view; those are a person's and an advisor's regulated acts (VP-V-040, VP-V-051)")
    B = (inp.get("benchmarks") or {}).get("fields")
    if not B:
        raise InputError("E_BENCH", "benchmarks.fields is required (run compare-deal-terms-to-benchmarks first)")
    thin = int(inp.get("thin_n", 4))
    rows, gaps = [], []
    for f, r in sorted(B.items()):
        if r.get("state") != "range":
            gaps.append({"field": f, "consequence": f"{f}: no range (n = {r.get('n')}): nothing is synthesized for this field"})
            continue
        disp = round(r["high"] / r["low"], 2) if r["low"] > 0 else None
        rows.append({"field": f, "n": r["n"], "low": r["low"], "median": r["median"], "high": r["high"], "dispersion_high_over_low": disp,
                     "thin_data": r["n"] <= thin, "thin_rule_id": "V9-ENG1", "leave_one_out_span": [min(v["low"] for v in r["leave_one_out"].values() if v), max(v["high"] for v in r["leave_one_out"].values() if v)] if r.get("leave_one_out") else None})
    cross = None
    vr, fld = inp.get("valuation_range"), inp.get("deal_value_field")
    if vr and fld:
        b = B.get(fld)
        if not b or b.get("state") != "range":
            cross = {"state": "GAP", "consequence": f"no benchmark range for {fld}: no side-by-side"}
        elif vr.get("currency") != (inp["benchmarks"].get("currency")):
            cross = {"state": "GAP", "consequence": "currencies differ; nothing is converted"}
        else:
            lo, hi = max(vr["low"], b["low"]), min(vr["high"], b["high"])
            cross = {"state": "side by side", "valuation_range": [vr["low"], vr["high"]], "valuation_pointer": vr.get("pointer"), "benchmark_range": [b["low"], b["high"]],
                     "benchmark_field": fld, "n": b["n"], "overlap": [lo, hi] if lo <= hi else None, "merged": False,
                     "note": "the two ranges come from different questions (what a model gives, what past deals paid); they are not reconciled, averaged or merged"}
    return {"synthesis": rows, "gaps": gaps, "cross_check": cross, "conflicts": value_screen.conflict_block(inp, "V9-ENG2"),
            "caveats": [*(inp.get("caveats") or []), "the supplied deals are a sample chosen by a person; completed deals only may bias a range"],
            "adopted_valuation": "HUMAN ONLY", "recommended_valuation": None,
            "decisions": ["whether the deals apply to the subject", "which range, if any, informs the negotiation", "any fairness or solvency view (an advisor's regulated opinion)"]}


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
