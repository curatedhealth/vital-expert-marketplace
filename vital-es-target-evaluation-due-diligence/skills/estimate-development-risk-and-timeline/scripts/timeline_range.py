#!/usr/bin/env python3
"""Timeline range: the cross-area spread is the headline; the chosen stratum's row is the central reference inside it.

Usage: timeline_range.py input.json [--pretty]
Input: start_phase, benchmark_key, benchmark_basis, register_row_ids, markets,
       timeline_adjustments [{id, transition, months_low, months_mid, months_high, reason, ref, bounds_source}]
       (the key used in the estimate input; "adjustments" is read only when timeline_adjustments is absent and every
       entry carries months keys, so a pos_chain input with probability adjustments is never misread)
Optional: range_method "area_spread" (the only method, B-R9); "stratum" is refused (E_RANGE_METHOD): the single
       benchmark row is never the headline.
Optional: designations {"US": [breakthrough_therapy, fast_track, priority_review, accelerated_approval, orphan]} (shown as
       sourced context from references/benchmarks/designation-effects.json; never added to the range, B-R8)
Optional: regulatory_route {US|EU: {route, review_months_low, review_months_mid, review_months_high, reason}} (the team's
       assumed route and review months; PART OF the last benchmark phase, never added to the total, B-R10) and
       start_date (ISO) with start_date_source ("input:<locator>"; B-ENG11: a date the inputs do not give is [GAP], never
       invented and never the run date) to give approval years early, mid and late.
Headline [B-R9]: per remaining phase, the smallest and largest disease-area average (B1 Fig 17b, VP-B-014; the rows are
fixed by AREA_KEYS_EXCLUDE, B-ENG5), summed, plus the stated low and high month adjustments. Central reference [B-R9]:
the chosen stratum's own phase averages (VP-B-003, VP-B-014) plus the stated mid month adjustments, shown inside the
headline, never as a single point and never as the headline. Not a confidence interval.
Duration row (B-R9): if the rate stratum reports no durations, no duration is interpolated (B-R12) and no other row is used
silently. Optional duration_choice {key, chosen_by, reason} records the owner's choice of another row's durations for the
central reference; the output labels it OWNER CHOICE. Without it the central reference is BLOCKED (mid_months null), the
mid approval year is blocked (B-R18), and the all-indications total is shown only as context_fallback. duration_choice is
refused when the rate stratum reports its own durations (strata are not combinable, B-R1).
Every month adjustment needs bounds_source as in pos_chain.py (B-R19). Exit 0 ok, 1 rule violation, 2 usage or file error.
"""
import json
import re
import sys
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["start_phase", "benchmark_key", "range_method", "duration_choice.chosen_by", "duration_choice.reason", "start_date", "start_date_source"]
HERE = Path(__file__).resolve().parent
TIMING_FILE = HERE.parent / "references" / "benchmarks" / "review-timing.json"
sys.path.insert(0, str(HERE))
import pos_chain as pc  # noqa: E402

# DAYS_PER_MONTH = 30.4375 (365.25 / 12): B-ENG4, a calendar average used only to turn range months into an approval year
#   and source days into months for display; no source sets it.
DAYS_PER_MONTH = 30.4375
# RANGE_METHODS: B-R9. The headline is the cross-area spread; the single benchmark row is never the headline.
RANGE_METHODS = ("area_spread",)
# START_DATE_SOURCE: B-ENG11. A start date comes from the inputs, with its locator; never invented, never the run date.
START_DATE_SOURCE = re.compile(r"^input:\S")

DESIGNATION_FILE = HERE.parent / "references" / "benchmarks" / "designation-effects.json"
# AREA_KEYS_EXCLUDE: B-ENG5. Strata that are not disease areas (all indications, rare/chronic, biomarker, modality), so
#   the headline spread is read across the Fig 2 / Fig 17b disease-area rows only.
AREA_KEYS_EXCLUDE = {"all_indications", "rare_disease_non_oncology", "chronic_high_prevalence_non_oncology",
                     "patient_preselection_biomarkers", "no_preselection_biomarkers", "modality_monoclonal_antibody",
                     "modality_small_molecule", "modality_gene_therapy"}


def check_adjustments(adjs, names, row_ids):
    seen = set()
    for a in adjs:
        aid = a.get("id")
        if not aid or aid in seen:
            raise pc.RuleError("E_ADJ_ID", f"adjustment id missing or duplicated: {aid!r}")
        seen.add(aid)
        if a.get("transition") not in names:
            raise pc.RuleError("E_ADJ_TRANSITION", f"{aid}: transition must be one of {names}")
        if len((a.get("reason") or "").strip()) < pc.MIN_REASON:
            raise pc.RuleError("E_ADJ_REASON", f"{aid}: a stated reason is required")
        ref = a.get("ref")
        if not (ref in row_ids or (isinstance(ref, str) and pc.FM_RE.match(ref))):
            raise pc.RuleError("E_ADJ_REF", f"{aid}: ref must be a register row id or FM-nn")
        try:
            l, m, h = (float(a[k]) for k in ("months_low", "months_mid", "months_high"))
        except (KeyError, TypeError, ValueError):
            raise pc.RuleError("E_ADJ_RANGE", f"{aid}: months_low, months_mid, months_high are required numbers")
        if not l <= m <= h:
            raise pc.RuleError("E_ADJ_RANGE", f"{aid}: need months_low <= months_mid <= months_high")
        pc.check_bounds_source(a)


def run(data, bench=None):
    bench = bench or pc.load_bench(data.get("benchmark_file"))
    start = data.get("start_phase")
    if start not in pc.TRANSITIONS:
        raise pc.RuleError("E_START", f"start_phase must be one of {pc.TRANSITIONS}")
    key = data.get("benchmark_key")
    if not isinstance(key, str) or key not in bench["strata"]:
        raise pc.RuleError("E_BENCH", f"benchmark_key {key!r} not in the benchmark file")
    method = data.get("range_method", "area_spread")
    if method not in RANGE_METHODS:
        raise pc.RuleError("E_RANGE_METHOD", f"range_method must be one of {RANGE_METHODS}: the headline is the cross-area "
                           "spread and the single benchmark row is its central reference, never the headline (B-R9)")
    s = pc.TRANSITIONS.index(start)
    names = pc.TRANSITIONS[s:]
    st = bench["strata"][key]
    used_key, notes, blocked = key, [], None
    choice = data.get("duration_choice")
    duration_label = f"central reference from the chosen stratum {key!r} (VP-B-014) [B-R9]"
    if st.get("durations_years"):
        if choice is not None and (not isinstance(choice, dict) or choice.get("key") != key):
            raise pc.RuleError("E_DURATION_CHOICE", f"stratum {key!r} reports its own durations; durations from another row "
                               "would combine strata (B-R1, B-R9)")
    elif choice is not None:
        ck = choice.get("key") if isinstance(choice, dict) else None
        if not (isinstance(ck, str) and ck in bench["strata"] and bench["strata"][ck].get("durations_years")):
            raise pc.RuleError("E_DURATION_CHOICE", f"duration_choice.key {ck!r} must be a stratum that reports durations")
        if not (choice.get("chosen_by") or "").strip():
            raise pc.RuleError("E_DURATION_CHOICE", "duration_choice.chosen_by (the named owner who chose the row) is required")
        if len((choice.get("reason") or "").strip()) < pc.MIN_REASON:
            raise pc.RuleError("E_DURATION_CHOICE", "duration_choice.reason is required")
        used_key = ck
        duration_label = (f"OWNER CHOICE by {choice['chosen_by']}: stratum {key!r} reports no durations; central reference "
                          f"from {ck!r} (B-R9); reason: {choice['reason']}")
        notes.append(duration_label)
    else:
        used_key = None
        blocked = (f"BLOCKED (B-R9): stratum {key!r} reports no phase durations and no duration row was chosen by the owner; "
                   "no duration is interpolated (B-R12). The central reference and the mid approval year wait for the owner's "
                   "choice of a duration row (duration_choice); the headline range does not depend on it")
        notes.append(blocked)
    area = {k: v for k, v in bench["strata"].items() if k not in AREA_KEYS_EXCLUDE and v.get("durations_years")}
    per_phase, lo, hi = [], [], []
    for i, n in enumerate(names):
        j = s + i
        vals = {k: area[k]["durations_years"][j] for k in area}
        lo.append(min(vals.values()))
        hi.append(max(vals.values()))
        ends = [sorted(k for k, v in vals.items() if v == lo[-1]), sorted(k for k, v in vals.items() if v == hi[-1])]
        row = {"transition": n, "area_spread_years": [lo[-1], hi[-1]], "area_spread_rows": ends,
               "area_spread_duration_n": [[(area[k].get("durations_n") or [None] * 4)[j] for k in e] for e in ends],
               "central_reference_years": None if blocked else bench["strata"][used_key]["durations_years"][j]}
        per_phase.append(row)
    mid = None if blocked else bench["strata"][used_key]["durations_years"][s:]
    adjs = timeline_adjustments(data)
    check_adjustments(adjs, names, set(data.get("register_row_ids", [])))

    def total(base, which):
        k = {"low": "months_low", "mid": "months_mid", "high": "months_high"}[which]
        return sum(base) * 12.0 + sum(float(a[k]) for a in adjs)

    res = {"low_months": max(0.0, total(lo, "low")), "mid_months": None if blocked else total(mid, "mid"),
           "high_months": total(hi, "high")}
    flags = []
    for row in per_phase:
        for end, rows, ns_ in zip(("low", "high"), row["area_spread_rows"], row["area_spread_duration_n"]):
            if ns_ and all(isinstance(x, int) and x < pc.LOW_N for x in ns_):
                flags.append(f"LOW_N_DURATION [B-ENG1]: {row['transition']} {end} end of the spread rests only on "
                             + ", ".join(f"{r} (duration n {x})" for r, x in zip(rows, ns_))
                             + f" (< {pc.LOW_N}); shown, not changed")
    if res["low_months"] == res["high_months"]:
        flags.append("NO_RANGE [B-ENG7]: low equals high; the estimate carries a gap naming the missing range")
    if not adjs:
        flags.append("NO_ASSET_ADJUSTMENT [B-R9]: no month adjustment was stated; the headline is the cross-area spread only")
    if blocked is not None:
        flags.append("DURATION_ROW_NOT_CHOSEN (B-R9): decision for the owner: which row's durations, if any, to use as the "
                     "central reference")
    sens = sorted(({"adjustment": a["id"], "months_mid_effect": float(a["months_mid"]), "ref": a["ref"], "reason": a["reason"],
                    "bounds_source": a["bounds_source"]} for a in adjs),
                  key=lambda r: -abs(r["months_mid_effect"]))
    out = {"benchmark": {"key": key, "durations_from": used_key, "durations_label": blocked or duration_label,
                         "source": bench["source"]["id"]},
           "range_method": method, "per_phase": per_phase, "range": res,
           "range_status": "COMPUTED" if blocked is None else "COMPUTED; CENTRAL REFERENCE BLOCKED (B-R9)",
           "central_reference": {"months": res["mid_months"], "durations_from": used_key,
                                 "status": blocked or "COMPUTED",
                                 "label": "CENTRAL REFERENCE inside the headline range: the chosen row's phase averages "
                                          "(averages over successful transitions, VP-B-003) plus the stated mid month "
                                          "adjustments; never a single-point forecast and never the headline [B-R9]"},
           "sensitivity": sens, "notes": notes, "flags": flags,
           "note": ("Headline [B-R9]: low and high are the smallest and largest disease-area phase averages (VP-B-014; rows "
                    "per B-ENG5), summed, plus the stated low and high month adjustments; the phases may come from "
                    "different areas. The chosen row is the central reference inside it. Not a confidence interval.")}
    timing = json.loads(TIMING_FILE.read_text())
    # B-R14: US and EU timing stay in separate keys; FDA figures are goals, percentages and medians, EMA figures averages.
    if "US" in data.get("markets", []):
        us = timing["us"]
        out["us_review_timing"] = {"statistic": us["statistic"], "first_cycle_approval_percent": us["first_cycle_approval_percent"],
                                   "goals_months_from_filing": us["goals"], "median_months_to_approval": us["median_months_to_approval"],
                                   "note": "FDA values; not comparable to the EU averages [B-R14]"}
    if "EU" in data.get("markets", []):
        eu = bench["eu_assessment_timing"]
        out["eu_assessment_timing"] = {"standard_days": eu["standard_days"], "accelerated_days": eu["accelerated_days"],
                                       "excludes_clock_stops": eu["excludes_clock_stops"],
                                       "clock_stop_days": "[GAP] for this asset: supplied by the team. Context only: the EMA annual report gives an average clock stop of 159 days in 2025 (147 days without two long outliers), an average over all positive opinions (VP-B-091, VP-B-092)"}
        out["eu_review_timing"] = {"statistic": timing["eu"]["statistic"], "total_average_days": timing["eu"]["total_average_days"],
                                   "clock_stop_average_days": timing["eu"]["clock_stop_average_days"],
                                   "commission_decision_days": timing["eu"]["commission_decision_days"],
                                   "note": "EMA values are averages in days; not comparable to the FDA medians [B-R14]"}
    if data.get("regulatory_route") is not None:
        out["assumed_regulatory_route"] = route_block(data["regulatory_route"], data.get("markets", []))
    if blocked is not None:
        fb = bench["strata"]["all_indications"]["durations_years"][s:]
        out["context_fallback"] = {"mid_months": total(fb, "mid"), "durations_from": "all_indications",
                                   "label": "CONTEXT ONLY, not this asset's central reference: all-indications durations plus "
                                            "the stated mid adjustments; shown so the owner can see one candidate row before "
                                            "choosing (B-R9)"}
    if data.get("start_date"):
        src = data.get("start_date_source")
        if not (isinstance(src, str) and START_DATE_SOURCE.match(src.strip())):
            raise pc.RuleError("E_START_DATE", "start_date needs start_date_source 'input:<locator>': a date the inputs do "
                               "not give is [GAP], never invented and never the run date (B-ENG11)")
        out["start_date_source"] = src
        out["approval_years"] = approval_years(data["start_date"], res)
    if data.get("designations") is not None:
        out["designation_context"] = designation_context(data["designations"], data.get("markets", []))
    return out


def timeline_adjustments(data):
    """The estimate input keeps month adjustments under timeline_adjustments. A plain timeline input may use adjustments,
    but only when every entry is a month adjustment (never the probability adjustments of pos_chain)."""
    if "timeline_adjustments" in data:
        return data.get("timeline_adjustments") or []
    adjs = data.get("adjustments") or []
    if adjs and all(all(k in a for k in ("months_low", "months_mid", "months_high")) for a in adjs):
        return adjs
    return []


DESIGNATIONS = {"US": ("breakthrough_therapy", "fast_track", "priority_review", "accelerated_approval", "orphan")}


def designation_context(des, markets):
    """Sourced context for each stated designation. Never added to the range: the source measures approved drugs only
    and defines development time from first-in-human to approval, not the benchmark's phase durations."""
    table = json.loads(DESIGNATION_FILE.read_text())
    out = []
    for m, names in (des or {}).items():
        if m not in DESIGNATIONS:
            out.append({"market": m, "status": "[GAP]", "note": "no designation effect source is registered for this market (EU PRIME and accelerated assessment: see VP-B-031 for assessment days only)"})
            continue
        if m not in markets:
            raise pc.RuleError("E_DESIGNATION", f"designations market {m!r} must be listed in markets")
        for n in names:
            if n not in DESIGNATIONS[m]:
                raise pc.RuleError("E_DESIGNATION", f"{m}: designation must be one of {DESIGNATIONS[m]}")
            row = dict(table["effects"][n])
            for k in ("effect_days", "ci95_days"):
                if isinstance(row.get(k), (int, float)):
                    row[k.replace("days", "months")] = round(row[k] / DAYS_PER_MONTH, 1)
                elif isinstance(row.get(k), list):
                    row[k.replace("days", "months")] = [round(x / DAYS_PER_MONTH, 1) for x in row[k]]
            out.append(dict(row, market=m, designation=n, applied=False,
                            label="CONTEXT ONLY: an association among approved drugs, not added to the range; a person may enter a "
                                  "timeline adjustment that cites it, with a reason"))
    return {"rows": out, "probability_effect": "[GAP] no registered population-level source quantifies a designation's effect on "
            "probability of success; the BIO figure (+20.6%) is one program's machine-learning decomposition (VP-B-110, VP-B-111)",
            "source": table["source"]}


ROUTES = {"US": ("standard", "priority", "accelerated approval pathway"), "EU": ("standard", "accelerated assessment")}
ROUTE_CONTEXT = {"US": "FDA review goals for NME NDA and BLA: standard 10 months and priority 6 months from the 60-day filing date (VP-B-030); goals, not durations",
                 "EU": "EMA assessment: 210 days, 150 days under accelerated assessment, clock stops not counted (VP-B-031); total averages are context only (VP-B-090)"}


def route_block(rr, markets):
    """The team's assumed route and review months per market. Labelled an assumption; never combined across US and EU."""
    out = {}
    for m, r in (rr or {}).items():
        if m not in ROUTES or m not in markets:
            raise pc.RuleError("E_ROUTE", f"regulatory_route market {m!r} must be US or EU and listed in markets")
        if r.get("route") not in ROUTES[m]:
            raise pc.RuleError("E_ROUTE", f"{m}: route must be one of {ROUTES[m]}")
        try:
            l, md, h = (float(r[k]) for k in ("review_months_low", "review_months_mid", "review_months_high"))
        except (KeyError, TypeError, ValueError):
            raise pc.RuleError("E_ROUTE", f"{m}: review_months_low, review_months_mid, review_months_high are required numbers")
        if not 0 < l <= md <= h:
            raise pc.RuleError("E_ROUTE", f"{m}: need 0 < low <= mid <= high")
        if len((r.get("reason") or "").strip()) < pc.MIN_REASON:
            raise pc.RuleError("E_ROUTE", f"{m}: a stated reason is required")
        out[m] = {"route": r["route"], "review_months": {"low": l, "mid": md, "high": h}, "reason": r["reason"],
                  "label": "ASSUMPTION set by the deal team; included in the benchmark's last phase, not added to the total",
                  "context": ROUTE_CONTEXT[m]}
    return out


def approval_years(start, res):
    import datetime as dt
    try:
        d = dt.date.fromisoformat(str(start))
    except ValueError:
        raise pc.RuleError("E_START_DATE", f"start_date {start!r} is not an ISO date")
    yr = lambda mo: (d + dt.timedelta(days=round(mo * DAYS_PER_MONTH))).year
    mid = ("[GAP] blocked: no duration row chosen for the central reference (B-R9, B-R18)" if res["mid_months"] is None
           else yr(res["mid_months"]))
    return {"early": yr(res["low_months"]), "mid": mid, "late": yr(res["high_months"]),
            "basis": "start_date (from the inputs, B-ENG11) plus the low, central-reference and high months of the range, "
                     "converted at B-ENG4; an approval year, not a launch year (launch lag and pricing are separate inputs)"}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        out = run(json.loads(Path(args[0]).read_text()))
    except pc.RuleError as e:
        print(json.dumps({"ok": False, "error": e.code, "rule": e.rule, "message": e.message}))
        return 1
    except (OSError, ValueError, KeyError) as e:
        print(f"cannot read input: {e}", file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, **out}, indent=2 if "--pretty" in argv else None))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
