#!/usr/bin/env python3
"""Option set for skill H: GO, CONDITIONAL GO and NO-GO, each with conditions, evidence for and against, and what would change the call.

Usage: option_set.py input.json [--pretty]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

Deterministic and offline. It states which conditions are met, not met, straddle a threshold or are a GAP, from the inputs the
upstream skills and the buyer supply. It recommends nothing: all three options are always shown, no option is ranked, and the
commercial decision is HUMAN ONLY. The conditions are engineering rules of this skill; no published standard sets a commercial
go/no-go test. Thresholds (the hurdle, the required exclusivity after launch, the minimum number of supported differentiation
claims) are the buyer's, never the script's. Price and revenue ranges come from a signed register of skill
forecast-revenue-and-price-ranges (condition C-RV, evaluated only when the input carries a revenue_inputs block; owner ruling R7,
7 November 2026); coverage and access come from the Market Access pack and count only when that pack is Released, and the pack's
price figures are only a side-by-side cross-check.

Every option carries "recommended": false (the validator refuses any other value). The output also carries:
  - ranking_stability: options are never ranked; when the analog range comes with its leave-one-out ranges, the hurdle condition
    (C-HU) is recomputed for each and the output says whether its state holds (ENGINEERING RULE HURDLE-LOO-STABILITY: the plugin's
    sensitivity check; no published source sets it);
  - required_upstream: the required upstream skills (rule H-R14) with their state and whether to run them first;
  - values marked [CHECK] or [GAP] are treated as missing and never computed with (rule H-R10);
  - decisions_needed: each decision the conditions leave open and who decides (roles from the governance gates H-GOV1 to H-GOV8,
    each entry carries its gate id; a name only when the input supplies one, otherwise "[GAP] not named");
  - gaps_by_source: for every input source that leaves a condition as a gap, the condition ids it blocks (ENGINEERING RULE H-ENG7:
    the output lists these ids and never restates them as a count of its own);
  - C-EX runway (ENGINEERING RULE H-ENG6): when the exclusivity test runs, each effective end is also stated as the time after the
    expected launch, in calendar years, months and days, with decimal years = whole months / 12 (two decimals).
"""
import calendar
import datetime as dt
import json
import sys
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["reference_date"]
CONDITIONS = [
    ("C-A", "Clinical evidence register (skill A) is signed", "review-clinical-data-quality"),
    ("C-F", "Mechanism register (skill F) is signed", "assess-scientific-validity-and-moa"),
    ("C-B", "Development risk and timeline ranges (skill B) exist", "estimate-development-risk-and-timeline"),
    ("C-D", "US and EU pathway map and legal-and-regulatory risk register (skill D) exist", "evaluate-regulatory-pathway-and-legal-risk"),
    ("C-G", "Market register (skill G) is signed", "evaluate-market-opportunity-and-competitive-position"),
    ("C-CL", "No adverse class precedent is left unaddressed", "assess-scientific-validity-and-moa"),
    ("C-DF", "Supported differentiation claims reach the buyer's minimum", "evaluate-market-opportunity-and-competitive-position"),
    ("C-EX", "Effective exclusivity (skill C) covers the buyer's required years after the expected launch", "assess-ip-portfolio-and-freedom-to-operate"),
    ("C-AN", "An analog range exists (three or more included analogs; ANALOG-MIN-3 is an engineering rule with no published source)", "determine-commercial-viability"),
    ("C-HU", "The analog range clears the buyer's peak-sales hurdle", "determine-commercial-viability"),
    ("C-MA", "Price, coverage and access inputs come from a Released Market Access pack", "Market Access pack (vital-pharma-market-access)"),
    ("C-RV", "Price and revenue ranges come from a signed register of the revenue and price skill", "forecast-revenue-and-price-ranges"),
]
STATES = ("met", "not met", "straddles", "gap")
# Rule ids cited on each condition row (rule H-R9). The condition set itself is an ENGINEERING RULE of this skill (H-R16).
RULE_IDS = {"C-A": ["H-R5"], "C-F": ["H-R5"], "C-B": ["H-R5"], "C-D": ["H-R5"], "C-G": ["H-R5", "H-R14"], "C-CL": ["H-R5"],
            "C-DF": ["H-R4", "H-R5"], "C-EX": ["H-R4", "H-R5"], "C-AN": ["H-R1", "ANALOG-MIN-3"], "C-HU": ["H-R4", "H-R1"],
            "C-MA": ["H-R6"], "C-RV": ["H-R6", "H-R14"]}
REQUIRED_UPSTREAM = [("evaluate-market-opportunity-and-competitive-position", "C-G"), ("forecast-revenue-and-price-ranges", "C-RV")]


def is_blocked(v):
    """Rule H-R10: a value marked [CHECK] or [GAP] never feeds a computation; it is treated as missing and the row says it is blocked."""
    return isinstance(v, str) and ("[CHECK]" in v.upper() or "[GAP]" in v.upper())


def num(v, field, blocked):
    if v is None:
        return None
    if is_blocked(v):
        blocked.append(field)
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise InputError("E_NUMBER", f"{field}: {v!r} is not a number; mark it [GAP] or [CHECK] if it is not known")
    return v


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def pdate(v, field, blocked=None):
    if v in (None, ""):
        return None
    if is_blocked(v):
        if blocked is not None:
            blocked.append(field)
        return None
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        raise InputError("E_DATE", f"{field}: {v!r} is not an ISO date")


def add_years(d, n):
    y = d.year + int(n)
    return dt.date(y, d.month, min(d.day, calendar.monthrange(y, d.month)[1]))


def cond(cid, state, detail, consequence=None, blocked_by=None):
    label, owner = next((c[1], c[2]) for c in CONDITIONS if c[0] == cid)
    row = {"id": cid, "condition": label, "state": state, "detail": detail, "owner": owner, "rule_ids": RULE_IDS.get(cid, [])}
    if consequence:
        row["consequence"] = consequence
    if state == "gap":
        row["blocked_by"] = blocked_by or [DEFAULT_SOURCE[cid]]
    return row


# The input source whose absence leaves each condition as a gap (ENGINEERING RULE H-ENG7). A condition may name more than one.
SOURCES = {"A": "clinical evidence register (skill A)", "F": "mechanism register (skill F)", "B": "development risk and timeline ranges (skill B)",
           "D": "pathway map (skill D)", "G": "market register (skill G)", "C": "exclusivity register (skill C)",
           "TH": "buyer thresholds and launch date [H-R4]", "AN": "analog launches", "MA": "Market Access pack",
           "RV": "revenue and price register (forecast-revenue-and-price-ranges)"}
DEFAULT_SOURCE = {"C-A": SOURCES["A"], "C-F": SOURCES["F"], "C-B": SOURCES["B"], "C-D": SOURCES["D"], "C-G": SOURCES["G"], "C-CL": SOURCES["F"],
                  "C-DF": SOURCES["G"], "C-EX": SOURCES["C"], "C-AN": SOURCES["AN"], "C-HU": SOURCES["AN"], "C-MA": SOURCES["MA"], "C-RV": SOURCES["RV"]}


def calendar_span(start, end):
    """ENGINEERING RULE H-ENG6: calendar years, months and days from start to end (end on or after start), and decimal years as whole
    months / 12 rounded to two decimals. A house convention for stating a runway; no published source sets it."""
    months = (end.year - start.year) * 12 + end.month - start.month
    if end.day < start.day:
        months -= 1
    ay, am = start.year + (start.month - 1 + months) // 12, (start.month - 1 + months) % 12 + 1
    anchor = dt.date(ay, am, min(start.day, calendar.monthrange(ay, am)[1]))
    y, m, d = months // 12, months % 12, (end - anchor).days
    return {"years": y, "months": m, "days": d, "decimal_years": round((12 * y + m) / 12, 2)}


def runway(launch, end, label):
    if end >= launch:
        s = calendar_span(launch, end)
        return {"end": label, "date": end.isoformat(), "after_launch": True, **s,
                "text": f"{label} {end} is {s['years']} y {s['months']} m {s['days']} d after the expected launch {launch} (about {s['decimal_years']:.2f} years) [H-ENG6]"}
    s = calendar_span(end, launch)
    return {"end": label, "date": end.isoformat(), "after_launch": False, **s,
            "text": f"{label} {end} is {s['years']} y {s['months']} m {s['days']} d before the expected launch {launch} [H-ENG6]"}


def blocked_detail(detail, blocked):
    return detail + ("; blocked: " + ", ".join(blocked) + " marked [CHECK] or [GAP] and not used [H-R10]" if blocked else "")


def signed(cid, up, key="signed"):
    v = (up or {}).get(key)
    if v is True:
        return cond(cid, "met", "signed or available as supplied")
    cons = "the evidence this condition rests on is not available to the decision"
    if cid == "C-G":
        cons += ("; evaluate-market-opportunity-and-competitive-position is a required upstream skill: run it first and have its register signed [H-R14]")
    return cond(cid, "gap", "not supplied or not signed [H-R5]", cons)


def evaluate(inp):
    up = inp.get("upstream") or {}
    buyer = inp.get("buyer") or {}
    rng = inp.get("analog_range")
    out = []
    out.append(signed("C-A", up.get("A")))
    out.append(signed("C-F", up.get("F")))
    out.append(signed("C-B", up.get("B"), "available"))
    out.append(signed("C-D", up.get("D"), "available"))
    out.append(signed("C-G", up.get("G")))
    f = up.get("F") or {}
    bl = []
    n_flags, addressed = num(f.get("class_flags"), "F.class_flags", bl), f.get("class_flags_addressed")
    if n_flags is None:
        out.append(cond("C-CL", "gap", blocked_detail("class flags not supplied", bl), "class risk cannot be judged", [SOURCES["F"]]))
    elif n_flags == 0 or addressed is True:
        out.append(cond("C-CL", "met", f"{n_flags} class flag(s); addressed" if n_flags else "no class flags"))
    else:
        out.append(cond("C-CL", "not met", f"{n_flags} class flag(s) with no sourced differentiation that addresses them"))
    g = up.get("G") or {}
    bl = []
    need = num(buyer.get("min_supported_differentiation_claims"), "buyer.min_supported_differentiation_claims", bl)
    have = num(g.get("supported_claims"), "G.supported_claims", bl)
    if need is None or have is None:
        src = ([SOURCES["TH"]] if need is None else []) + ([SOURCES["G"]] if have is None else [])
        out.append(cond("C-DF", "gap", blocked_detail("the buyer's minimum or the supported count is missing", bl), "differentiation cannot be tested against a threshold", src))
    elif have >= need:
        out.append(cond("C-DF", "met", f"{have} supported, minimum {need}"))
    else:
        out.append(cond("C-DF", "not met", f"{have} supported, minimum {need}"))
    c = up.get("C") or {}
    c_unsigned = c.get("signed") is False or str(c.get("state") or "").strip().lower() in ("draft", "unsigned", "not signed")
    bl = []
    launch = pdate(buyer.get("expected_launch_date"), "buyer.expected_launch_date", bl)
    years = num(buyer.get("required_exclusivity_years_after_launch"), "buyer.required_exclusivity_years_after_launch", bl)
    end_all = pdate(c.get("effective_end_all"), "C.effective_end_all", bl)
    end_comp = pdate(c.get("effective_end_composition"), "C.effective_end_composition", bl)
    if c_unsigned:
        # H-R5: an unsigned exclusivity register is missing evidence; its dates are not used, whatever they say
        out.append(cond("C-EX", "gap", "the exclusivity register (skill C) is not signed; its dates are not used [H-R5]",
                        "exclusivity timing cannot be set against the launch until the register is signed; no required end date is computed", [SOURCES["C"]]))
    elif launch is None or years is None or end_all is None or end_comp is None:
        # H-R10: no required end date is computed or described from a partial or blocked set of inputs
        src = ([SOURCES["TH"]] if launch is None or years is None else []) + ([SOURCES["C"]] if end_all is None or end_comp is None else [])
        out.append(cond("C-EX", "gap", blocked_detail("launch date, required years or the two effective dates from skill C are missing", bl),
                        "exclusivity timing cannot be set against the launch; no required end date is computed", src))
    else:
        need_end = add_years(launch, years)
        runs = [runway(launch, end_all, "all-patents end"), runway(launch, end_comp, "composition-only end")]
        span = "; ".join(r["text"] for r in runs)
        req = f"required end {need_end} = expected launch {launch} [input: buyer.expected_launch_date] plus {years:g} years [input: buyer.required_exclusivity_years_after_launch]"
        if end_comp >= need_end:
            row = cond("C-EX", "met", f"{req}: composition-only end {end_comp} is on or after it; {span}")
        elif end_all >= need_end:
            row = cond("C-EX", "straddles", f"{req}: all-patents end {end_all} covers it, composition-only end {end_comp} does not; {span}; "
                                            "the decision owner, with the IP reviewer, decides which patents count [H-GOV4]")
        else:
            row = cond("C-EX", "not met", f"{req}: all-patents end {end_all} and composition-only end {end_comp} both fall short; {span}")
        row["runway_after_launch"] = runs
        row["rule_ids"] = row["rule_ids"] + ["H-ENG6"]
        out.append(row)
    if not rng or (rng.get("n") or 0) < 3:
        out.append(cond("C-AN", "gap", "no analog range (fewer than three included analogs) [H-R1; ANALOG-MIN-3 is an engineering rule with no published source]",
                        "no peak-sales view can inform the decision", [SOURCES["AN"]]))
        out.append(cond("C-HU", "gap", "no analog range to compare with the hurdle", "the hurdle cannot be tested", [SOURCES["AN"]]))
    else:
        out.append(cond("C-AN", "met", f"n={rng['n']}, low {rng['low']:g}, median {rng['median']:g}, high {rng['high']:g}"))
        bl = []
        hurdle = num(buyer.get("hurdle_peak_sales"), "buyer.hurdle_peak_sales", bl)
        if hurdle is None:
            out.append(cond("C-HU", "gap", blocked_detail("the buyer's hurdle was not supplied", bl), "the range cannot be tested against a hurdle", [SOURCES["TH"]]))
        elif rng["low"] >= hurdle:
            out.append(cond("C-HU", "met", f"low end {rng['low']:g} is at or above the hurdle {hurdle:g} [input: buyer.hurdle_peak_sales]"))
        elif rng["high"] < hurdle:
            out.append(cond("C-HU", "not met", f"high end {rng['high']:g} is below the hurdle {hurdle:g} [input: buyer.hurdle_peak_sales]"))
        else:
            out.append(cond("C-HU", "straddles", f"hurdle {hurdle:g} [input: buyer.hurdle_peak_sales] lies inside the range {rng['low']:g} to {rng['high']:g}"))
    a = inp.get("access_inputs") or {}
    if (a.get("pack_release_state") or "").strip().lower() == "released" and a.get("records"):
        out.append(cond("C-MA", "met", f"{len(a['records'])} record(s) from a Released pack"))
    else:
        out.append(cond("C-MA", "gap", f"pack state: {a.get('pack_release_state') or 'none supplied'}; records: {len(a.get('records') or [])}",
                        "the analog range is not adjusted for price, coverage or access and may be overstated; the decision cannot rely on a price or coverage assumption"))
    if "revenue_inputs" in inp:
        r = inp.get("revenue_inputs") or {}
        n = len([c for c in (r.get("countries") or []) if c.get("state") == "computed"])
        if r.get("signed") and n:
            out.append(cond("C-RV", "met", f"signed revenue and price register with {n} computed country(ies); ranges are unrisked and undiscounted"))
        else:
            out.append(cond("C-RV", "gap", f"revenue and price register signed: {bool(r.get('signed'))}; computed countries: {n}",
                            "no price or revenue range is available; the analog range is not adjusted for price and may be overstated; "
                            "forecast-revenue-and-price-ranges is the required upstream skill for this condition [H-R14]"))
    return out


def hurdle_state(low, high, hurdle):
    if hurdle is None:
        return "gap"
    if low >= hurdle:
        return "met"
    if high < hurdle:
        return "not met"
    return "straddles"


def stability(inp, conds):
    rng = inp.get("analog_range") or {}
    hurdle = (inp.get("buyer") or {}).get("hurdle_peak_sales")
    if is_blocked(hurdle) or not isinstance(hurdle, (int, float)) or isinstance(hurdle, bool):
        hurdle = None
    out = {"options_ranked": False,
           "note": "The three options are not ranked, so there is no option ranking to test. The open items are ordered by what each puts at risk; the hurdle test is rechecked leaving out each analog in turn."}
    loo = [x for x in (rng.get("leave_one_out") or []) if isinstance(x.get("low"), (int, float)) and isinstance(x.get("high"), (int, float))]
    c_hu = next((c for c in conds if c["id"] == "C-HU"), None)
    if c_hu is None or c_hu["state"] == "gap" or hurdle is None:
        out["hurdle_condition"] = {"state": c_hu["state"] if c_hu else "gap", "stable": None,
                                   "reason": "no hurdle or no analog range, so the hurdle test cannot be rechecked"}
    elif not loo:
        notes = [x for x in (rng.get("leave_one_out") or []) if x.get("note")]
        reason = ("each leave-one-out set would hold fewer than three analogs, so no leave-one-out range or median exists to test "
                  "[H-R1; ANALOG-MIN-3, ENGINEERING RULE, no published source]") if notes else \
                 "no leave-one-out ranges were supplied with the analog range (run analog_range.py with four or more analogs)"
        out["hurdle_condition"] = {"state": c_hu["state"], "stable": None, "reason": reason}
        per = per_analog(rng, hurdle)
        if per:
            out["hurdle_condition"]["per_analog"] = per
    else:
        rows = [{"without": x.get("without"), "state": hurdle_state(x["low"], x["high"], hurdle)} for x in loo]
        out["hurdle_condition"] = {"state": c_hu["state"], "leave_one_out": rows,
                                   "stable": all(r["state"] == c_hu["state"] for r in rows)}
    return out


def per_analog(rng, hurdle):
    """ENGINEERING RULE PER-ANALOG-HURDLE: when no leave-one-out range exists, show each included analog's peak sales against the
    buyer's hurdle (at or above, below). It is a comparison of the inputs with the buyer's threshold, not a range, a median or a test of
    stability; no published source sets it."""
    rows = []
    for a in rng.get("included") or []:
        v = a.get("peak_annual_sales")
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            rows.append({"analog": a.get("name"), "peak_annual_sales": v, "position": "at or above the hurdle" if v >= hurdle else "below the hurdle"})
    if not rows:
        return None
    k = sum(1 for r in rows if r["position"] == "at or above the hurdle")
    return {"rule": "PER-ANALOG-HURDLE (ENGINEERING RULE, no published source)", "at_or_above": k, "below": len(rows) - k, "rows": rows,
            "note": "A comparison of each analog with the buyer's hurdle; not a range, not a median and not a stability test [H-R1]."}


def required_upstream(conds):
    st = {c["id"]: c["state"] for c in conds}
    out = []
    for skill, cid in REQUIRED_UPSTREAM:
        if cid not in st:
            continue
        out.append({"skill": skill, "condition": cid, "state": st[cid], "run_first": st[cid] == "gap",
                    "note": (f"required upstream skill [H-R14]; its register is missing or unsigned, so run it first" if st[cid] == "gap"
                             else "required upstream skill [H-R14]; its register is supplied")})
    return out


def decisions(inp, conds):
    names = (inp.get("buyer") or {}).get("named_deciders") or {}
    owner = names.get("decision_owner") or "[GAP] not named"
    st = {c["id"]: c["state"] for c in conds}
    out = [{"decision": "The commercial decision: GO, CONDITIONAL GO or NO-GO", "who_decides": "decision owner (BD head or investment lead) [H-GOV1]", "name": owner, "gate": "H-GOV1"},
           {"decision": "Which analogs count and which are excluded", "who_decides": "decision owner, with the named commercial reviewer [H-GOV2]", "name": owner, "gate": "H-GOV2"}]
    buyer = inp.get("buyer") or {}
    th = ("hurdle_peak_sales", "required_exclusivity_years_after_launch", "min_supported_differentiation_claims")
    missing = [k for k in th if buyer.get(k) is None or is_blocked(buyer.get(k))]
    if missing:
        # a threshold marked [CHECK] or [GAP] is as unset as an absent one (H-R4, H-R10)
        out.append({"decision": "Set the missing thresholds (peak-sales hurdle, exclusivity wanted after launch, minimum supported differentiation claims); "
                                "not set or marked [CHECK]/[GAP]: " + ", ".join("buyer." + k for k in missing) + " [H-R4, H-R10]",
                    "who_decides": "decision owner [H-GOV3]", "name": owner, "gate": "H-GOV3"})
    ip = names.get("ip_reviewer") or "[GAP] not named"
    if st.get("C-EX") == "straddles":
        out.append({"decision": "Which patents count toward the effective exclusivity end", "who_decides": "decision owner, with the IP reviewer [H-GOV4]", "name": ip, "gate": "H-GOV4"})
    elif st.get("C-EX") == "gap":
        c = (inp.get("upstream") or {}).get("C") or {}
        blocked = [f"C.{k}" for k in ("effective_end_all", "effective_end_composition") if is_blocked(c.get(k))]
        out.append({"decision": "Confirm the exclusivity register (skill C) inputs: signature and the effective end dates"
                                + ("; marked [CHECK]/[GAP]: " + ", ".join(blocked) if blocked else "") + "; then which patents count [H-R5, H-R10]",
                    "who_decides": "decision owner, with the IP reviewer [H-GOV4]", "name": ip, "gate": "H-GOV4"})
    if st.get("C-MA") == "met":
        out.append({"decision": "Whether the Released Market Access records are accepted", "who_decides": "decision owner, with the Market Access pack reviewer [H-GOV5]", "name": owner, "gate": "H-GOV5"})
    return out


def run(inp):
    if not (inp.get("asset") or {}).get("name"):
        raise InputError("E_ASSET", "asset.name is required")
    conds = evaluate(inp)
    by = lambda s: [c for c in conds if c["state"] == s]
    met, notmet, strad, gap = by("met"), by("not met"), by("straddles"), by("gap")
    change = lambda c: {"id": c["id"], "state": c["state"], "what": c.get("consequence") or c["detail"], "owner": c["owner"]}
    options = [
        {"option": "GO", "recommended": False, "conditions_that_would_have_to_hold": [c["id"] for c in conds], "evidence_for": [c["id"] for c in met],
         "evidence_against": [c["id"] for c in notmet + strad], "what_would_change_the_call": [change(c) for c in notmet + strad + gap]},
        {"option": "CONDITIONAL GO", "recommended": False, "conditions_in_place": [c["id"] for c in met], "conditions_precedent": [change(c) for c in gap + strad],
         "conditions_that_would_end_it": [change(c) for c in notmet], "evidence_for": [c["id"] for c in met], "evidence_against": [c["id"] for c in notmet + strad],
         "what_would_change_the_call": [change(c) for c in notmet + strad + gap]},
        {"option": "NO-GO", "recommended": False, "conditions_present": [change(c) for c in notmet], "evidence_for": [c["id"] for c in notmet],
         "evidence_against": [c["id"] for c in met], "what_would_change_the_call": [change(c) for c in strad + gap]},
    ]
    return {"asset": inp["asset"]["name"], "status": "UNSIGNED", "commercial_decision": "HUMAN ONLY", "recommended_option": None,
            "note": "All three options are shown and none is ranked or recommended. Conditions are engineering rules of this skill; thresholds are the buyer's.",
            "conditions": conds, "counts": {"met": len(met), "not met": len(notmet), "straddles": len(strad), "gap": len(gap)}, "options": options,
            "ranking_stability": stability(inp, conds), "decisions_needed": decisions(inp, conds), "required_upstream": required_upstream(conds),
            "gaps_by_source": gaps_by_source(conds)}


def gaps_by_source(conds):
    """ENGINEERING RULE H-ENG7: the condition ids each missing input source leaves as a gap. The register lists the ids; it never states
    a count of conditions blocked by a source (a count copied from the page total is wrong whenever other gaps exist)."""
    out = {}
    for c in conds:
        for s in c.get("blocked_by") or []:
            out.setdefault(s, []).append(c["id"])
    return [{"source": s, "condition_ids": ids, "text": f"{s}: blocks {', '.join(ids)} [H-ENG7]"} for s, ids in out.items()]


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
