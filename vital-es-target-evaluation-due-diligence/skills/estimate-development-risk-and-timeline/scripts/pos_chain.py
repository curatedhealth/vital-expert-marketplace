#!/usr/bin/env python3
"""Chain a phase-transition benchmark into a probability range, with justified adjustments.

Usage: pos_chain.py input.json [--pretty]
Deterministic, offline. Exit 0 ok, 1 rule violation, 2 usage or file error.

Input keys:
  start_phase      one of phase1, phase2, phase3, nda_bla (the next transition to be passed)
  benchmark_key    ONE stratum key from references/benchmarks/bio-2011-2020.json
  benchmark_file   optional path
  register_row_ids ids of rows in the signed-off evidence register
  adjustments      [{id, transition, multiplier_low, multiplier_mid, multiplier_high, reason,
                     ref (register row id or failure-mode id), upward_basis (needed if any multiplier > 1),
                     bounds_source (where the low / mid / high multipliers come from: "input:<locator>" for a bound the
                     team supplied, or a cited rule or passage id "B-Rn" / "VP-B-nnn"; B-R19)}]
                   A bounds_source that is missing, [CHECK], [GAP], the agent's own judgement, or an input whose own
                   stated source is "no source" (or similar) is refused (E_BOUNDS_SOURCE, B-R18, B-R19): such an
                   adjustment is a named open item, not a chain row, and is never run as a what-if.
  above_benchmark_reason  needed if the adjusted mid exceeds the benchmark
  final_number     optional {value, owner, date}; absent means UNSIGNED
  lead_indication  optional true|false|null: whether this is the asset's lead (most advanced) indication. Recorded only:
                   the benchmark does not split lead and non-lead programs (VP-B-113), so it sets no number
Output adds attrition_rank: the remaining transitions of the chosen stratum ordered by the share of programs that do
not advance (1 - rate), so that any statement about where the benchmark loses most programs reads from it (B-R22).
Output adds benchmark_uncertainty: a Wilson 95% interval per benchmark transition from the reported rate and n
(NIST e-Handbook 7.2.4.1, VP-B-130 to VP-B-133). It describes sampling of the benchmark only, is never fed into the
low / mid / high range and is not an interval for the asset.
"""
import json
import math
import re
import sys
from statistics import NormalDist
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["bounds_source"]
HERE = Path(__file__).resolve().parent
DEFAULT_BENCH = HERE.parent / "references" / "benchmarks" / "bio-2011-2020.json"
# TRANSITIONS: the four transitions the BIO report reports (VP-B-002, VP-B-004; verified).
TRANSITIONS = ["phase1", "phase2", "phase3", "nda_bla"]
# FM_RE: format of a failure-mode id in the register of skill A (ENGINEERING RULE B-ENG10: id syntax of this plugin).
FM_RE = re.compile(r"^FM-\d{2}$")
# MIN_REASON = 15 is ENGINEERING RULE B-ENG2: a house floor (characters) against empty or one-word reasons. No source sets the
#   number; the requirement that every adjustment carries a stated reason is rule B-R2 of this skill.
MIN_REASON = 15
# LOW_N = 100 is ENGINEERING RULE B-ENG1: a house screening threshold for flagging a benchmark transition (or a duration
#   spread end) that rests on few observations. The BIO report gives n for every transition and says n "should be taken
#   into account when drawing conclusions from the success rate results" (VP-B-005) but sets no threshold; 100 is the
#   plugin's choice, shown in the output as a flag, never used to change a number.
LOW_N = 100
# Z95: the standard normal variate with 97.5% of the area to its left, computed (not typed) so that the two-sided Wilson
#   interval has 95% coverage; the definition of z is VP-B-132. The 95% level is ENGINEERING RULE B-ENG6 (house choice).
Z95 = NormalDist().inv_cdf(0.975)
# MULT_CEILING = 1.5 and clipping at 1.0: ENGINEERING RULE B-ENG3 (an upward multiplier cannot exceed half again the
#   benchmark rate; no probability exceeds 1). No source sets either.
MULT_CEILING = 1.5


# BOUNDS_SOURCE_OK / BOUNDS_SOURCE_BANNED (B-R18, B-R19): a bound comes from the inputs or a cited rule. A [CHECK] or [GAP]
#   value, the agent's own judgement, or an input whose own stated source is "no source" (or "unsourced", "not sourced",
#   "without a source", "source: none", "no basis") never feeds a range: such a bound is a candidate, listed as an open item.
#   A missing bounds_source is refused too: a candidate without a sourced bound enters no chain, range or sensitivity row.
BOUNDS_SOURCE_OK = re.compile(r"^(?:input:\S.*|B-R\d+\b.*|VP-B-\d{3}\b.*)$")
BOUNDS_SOURCE_BANNED = re.compile(r"\[(?:CHECK|GAP)\]|\bagent\b|\bproposer\b|\bown judg(?:e)?ment\b|\bassumed by the (?:agent|model)\b|"
                                  r"\bno\s+(?:stated\s+)?(?:source|basis)\b|\bunsourced\b|\bnot\s+sourced\b|"
                                  r"\bwithout\s+(?:a\s+)?(?:stated\s+)?source\b|\bsource\s*[:=]\s*none\b", re.I)


# CODE_RULE: the SKILL.md rule id behind each error code, printed with every error (B-R23).
CODE_RULE = {"E_START": "B-R1", "E_BENCH": "B-R1", "E_ADJ_ID": "B-R2", "E_ADJ_TRANSITION": "B-R2", "E_ADJ_REASON": "B-R2",
             "E_ADJ_REF": "B-R2", "E_ADJ_RANGE": "B-R5", "E_ADJ_UPWARD": "B-R3", "E_ABOVE_BENCHMARK": "B-R3",
             "E_BOUNDS_SOURCE": "B-R19", "E_RANGE_METHOD": "B-R9", "E_DURATION_CHOICE": "B-R9", "E_DESIGNATION": "B-R8",
             "E_ROUTE": "B-R10", "E_START_DATE": "B-ENG11", "E_CLIP": "B-R4"}


class RuleError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.rule = CODE_RULE.get(code)


def load_bench(path=None):
    return json.loads(Path(path or DEFAULT_BENCH).read_text())


def clip(x):
    return max(0.0, min(1.0, x))


def wilson(phat, n, z):
    """Wilson score limit for a proportion (NIST e-Handbook 7.2.4.1; VP-B-130, VP-B-131). z > 0 gives the upper limit,
    z < 0 the lower; the lower limit cannot be negative (VP-B-133)."""
    return (phat + z * z / (2 * n) + z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def chain(probs):
    out = 1.0
    for p in probs:
        out *= p
    return out


def validate_adjustments(adjs, row_ids, start_idx):
    seen = set()
    for a in adjs:
        aid = a.get("id")
        if not aid or aid in seen:
            raise RuleError("E_ADJ_ID", f"adjustment id missing or duplicated: {aid!r}")
        seen.add(aid)
        if a.get("transition") not in TRANSITIONS[start_idx:]:
            raise RuleError("E_ADJ_TRANSITION", f"{aid}: transition must be a remaining transition {TRANSITIONS[start_idx:]}")
        if len((a.get("reason") or "").strip()) < MIN_REASON:
            raise RuleError("E_ADJ_REASON", f"{aid}: a stated reason of at least {MIN_REASON} characters is required")
        ref = a.get("ref")
        if not (ref in row_ids or (isinstance(ref, str) and FM_RE.match(ref))):
            raise RuleError("E_ADJ_REF", f"{aid}: ref must be a register row id or a failure-mode id (FM-nn); got {ref!r}")
        try:
            lo, mid, hi = (float(a[k]) for k in ("multiplier_low", "multiplier_mid", "multiplier_high"))
        except (KeyError, TypeError, ValueError):
            raise RuleError("E_ADJ_RANGE", f"{aid}: multiplier_low, multiplier_mid, multiplier_high are all required numbers")
        if not (0 < lo <= mid <= hi <= MULT_CEILING):
            raise RuleError("E_ADJ_RANGE", f"{aid}: need 0 < low <= mid <= high <= {MULT_CEILING} (B-ENG3)")
        if hi > 1 and not (a.get("upward_basis") or "").strip():
            raise RuleError("E_ADJ_UPWARD", f"{aid}: a multiplier above 1 needs an upward_basis tied to a register finding")
        check_bounds_source(a)


def check_bounds_source(a):
    """B-R18, B-R19: a bound comes from the inputs or a cited rule. A missing or banned bounds_source is refused: the
    adjustment is a candidate open item and enters no chain, range or sensitivity row (not even as a what-if)."""
    bs = a.get("bounds_source")
    if bs is None:
        raise RuleError("E_BOUNDS_SOURCE", f"{a.get('id')}: bounds_source is required ('input:<locator>' or a cited B-Rn / "
                        "VP-B-nnn); without it the adjustment is a candidate open item and enters no chain (B-R19)")
    if not isinstance(bs, str) or BOUNDS_SOURCE_BANNED.search(bs) or not BOUNDS_SOURCE_OK.match(bs.strip()):
        raise RuleError("E_BOUNDS_SOURCE", f"{a.get('id')}: bounds_source must be 'input:<locator>' or a cited B-Rn / VP-B-nnn; "
                        f"a [CHECK], [GAP], agent-judged or self-declared unsourced bound never feeds a range (B-R18, B-R19); "
                        f"list it as an open item; got {bs!r}")
    return True


def attrition_rank(names, probs):
    """B-R22: remaining transitions ordered by the share of programs that do not advance (1 - rate), largest first."""
    rows = [{"transition": n, "share_not_advancing": round(1 - p, 4)} for n, p in zip(names, probs)]
    return sorted(rows, key=lambda r: -r["share_not_advancing"])


def apply(probs, names, adjs, which):
    key = {"low": "multiplier_low", "mid": "multiplier_mid", "high": "multiplier_high"}[which]
    out = list(probs)
    for a in adjs:
        i = names.index(a["transition"])
        out[i] = clip(out[i] * float(a[key]))
    return out


def run(data, bench=None):
    bench = bench or load_bench(data.get("benchmark_file"))
    start = data.get("start_phase")
    if start not in TRANSITIONS:
        raise RuleError("E_START", f"start_phase must be one of {TRANSITIONS}")
    key = data.get("benchmark_key")
    if not isinstance(key, str) or key not in bench["strata"]:
        raise RuleError("E_BENCH", f"benchmark_key {key!r} not in the benchmark file; choose ONE stratum (strata are not combinable)")
    if not (data.get("benchmark_basis") or "").strip():
        raise RuleError("E_BENCH", "benchmark_basis (why this stratum fits the asset) is required")
    st = bench["strata"][key]
    s = TRANSITIONS.index(start)
    names = TRANSITIONS[s:]
    base = st["pos"][s:]
    ns = st["n"][s:]
    adjs = data.get("adjustments", [])
    validate_adjustments(adjs, set(data.get("register_row_ids", [])), s)

    def totals(probs):
        tech = chain([p for n, p in zip(names, probs) if n != "nda_bla"])
        reg = probs[names.index("nda_bla")] if "nda_bla" in names else 1.0
        return {"technical": tech, "regulatory": reg, "overall": chain(probs)}

    bench_t = totals(base)
    res = {w: totals(apply(base, names, adjs, w)) for w in ("low", "mid", "high")}
    flags = []
    if min(ns) < LOW_N:
        flags.append(f"LOW_N [B-ENG1]: smallest transition n in the benchmark is {min(ns)} (< {LOW_N}); shown, not changed")
    if res["mid"]["overall"] > bench_t["overall"] + 1e-12:
        if not (data.get("above_benchmark_reason") or "").strip():
            raise RuleError("E_ABOVE_BENCHMARK", "adjusted mid is above the benchmark; state above_benchmark_reason (failure mode FM-01)")
        flags.append("ABOVE_BENCHMARK (FM-01): reason stated")
    sens = []
    for a in adjs:
        rest = [x for x in adjs if x is not a]
        t = totals(apply(base, names, rest, "mid"))["overall"]
        sens.append({"adjustment": a["id"], "overall_mid_without_it": t,
                     "effect_of_adjustment_on_overall_mid": res["mid"]["overall"] - t,
                     "ref": a["ref"], "reason": a["reason"], "bounds_source": a["bounds_source"]})
    sens.sort(key=lambda r: -abs(r["effect_of_adjustment_on_overall_mid"]))
    unc = [{"transition": t, "rate": p, "n": n, "wilson95": [round(wilson(p, n, -Z95), 4), round(wilson(p, n, Z95), 4)]}
           for t, p, n in zip(names, base, ns)]
    lead = data.get("lead_indication")
    markets = data.get("markets", ["US"])
    fn = data.get("final_number")
    signed = bool(fn and fn.get("owner") and fn.get("date") and fn.get("value") is not None)
    return {
        "benchmark": {"key": key, "label": st["label"], "basis": data["benchmark_basis"], "source": bench["source"]["id"],
                      "figures": st["fig"], "transitions": names, "pos": base, "n": ns, "chain": bench_t,
                      "attrition_rank": attrition_rank(names, base)},
        "benchmark_uncertainty": {"rows": unc, "method": "Wilson score interval, 95%, from the reported rate and n (NIST e-Handbook 7.2.4.1; VP-B-130 to VP-B-133)",
                                  "label": "sampling uncertainty of the benchmark rate only; not used in the range; not an interval for this asset"},
        "lead_indication": {"value": lead, "note": "[GAP] the benchmark does not split lead and non-lead programs (VP-B-113) although it reports that lead status affects approval (VP-B-112); recorded only, no number"},
        "adjusted": res,
        "range_overall": {"low": res["low"]["overall"], "mid": res["mid"]["overall"], "high": res["high"]["overall"]},
        "sensitivity": sens,
        "flags": flags,
        "regulatory_scope": "US (FDA) benchmark only" + ("; EU approval probability: [GAP] no EU benchmark in references" if "EU" in markets else ""),
        "final_number_status": "SIGNED by %s on %s" % (fn["owner"], fn["date"]) if signed else "UNSIGNED: a named person owns the final number",
        "note": "Benchmarks describe 2011-2020 programs; ranges express the stated adjustments, not a confidence interval.",
    }


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(args[0]).read_text())
        out = run(data)
    except RuleError as e:
        print(json.dumps({"ok": False, "error": e.code, "rule": e.rule, "message": e.message}))
        return 1
    except (OSError, ValueError, KeyError) as e:
        print(f"cannot read input: {e}", file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, **out}, indent=2 if "--pretty" in argv else None))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
