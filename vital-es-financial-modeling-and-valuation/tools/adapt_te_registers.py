#!/usr/bin/env python3
"""Adapt Target Evaluation & Due Diligence 0.3.0 registers into Financial Modeling & Valuation script inputs.

Deterministic, offline, standard library only. Nothing from memory. Ranges only; never a midpoint as the value.
Recommendations stay null/false. [GAP] and [CHECK] are never filled.

Owner rulings (A1–A4, 10 November 2026):
  A1 Currency: no conversion; per-currency runs; combined only with a user-supplied dated FX table (date + source).
  A2 Stages: probability and duration ranges from TE; costs from user input or [GAP]; no default costs.
  A3 Exclusivity: every date view carried; one scenario per view; human picks; date-to-year = FV-DATE-TO-YEAR.
  A4 Financial and commercial: context only (signed financial for company bridge; options name scenarios); else [GAP].

ENGINEERING RULE FV-DATE-TO-YEAR: the integer year of an exclusivity end is the calendar year of the ISO date
(YYYY of YYYY-MM-DD). No fiscal-year shift. Reason: TE effective_dates use calendar ISO dates; valuation erosion
inputs are integer years; a silent fiscal shift would invent a year the register does not state.

Usage:
  adapt_te_registers.py manifest.json [--out out.json] [--pretty]
Exit 0 = adapted (may carry gaps/flags), 1 = hard refuse, 2 = usage/file error.

Manifest keys:
  revenue_register, timeline_estimate, exclusivity_register (paths; required for adopted runs)
  financial_register, viability_register (optional; context)
  valuation_date (ISO), asset_name (optional override)
  stage_costs: [{name|transition, low, mid, high, source_ref}]  # mid allowed only as team-supplied range member
  fx_table: {date, source_ref, base_currency, rates: {CCY: number}}  # optional; required to combine currencies
  combine_currencies: bool (default false)
  preview: bool — if true, UNSIGNED registers produce gap inventory only (still not adopted)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Error / flag codes (stable ids)
E_UNSIGNED = "E_UNSIGNED"
E_FILE = "E_FILE"
E_FX_MIXED = "E_FX_MIXED"
E_FX_TABLE = "E_FX_TABLE"
E_APPLIED_POS = "E_APPLIED_POS"
E_USAGE = "E_USAGE"
G_STAGE_COST = "G_STAGE_COST"
G_GAP = "G_GAP"
G_CHECK = "G_CHECK"
F_RR23 = "F_RR23"
F_BR7 = "F_BR7"
F_BR9 = "F_BR9"
F_UNSOURCED = "F_UNSOURCED"
FV_DATE_TO_YEAR = "FV-DATE-TO-YEAR"

SKILL_REVENUE = "forecast-revenue-and-price-ranges"
SKILL_TIMELINE = "estimate-development-risk-and-timeline"
SKILL_EXCLUSIVITY = "assess-ip-portfolio-and-freedom-to-operate"
SKILL_FINANCIAL = "analyze-financial-statements-and-tax"
SKILL_VIABILITY = "determine-commercial-viability"

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class Hard(Exception):
    def __init__(self, code: str, msg: str, rule_id: str | None = None):
        super().__init__(f"{code}: {msg}")
        self.code = code
        self.rule_id = rule_id


def load_json(path: Path, label: str) -> dict:
    try:
        data = json.loads(path.read_text())
    except Exception as ex:
        raise Hard(E_FILE, f"{label}: cannot read {path}: {ex}")
    if not isinstance(data, dict):
        raise Hard(E_FILE, f"{label}: root must be an object")
    return data


def is_unsigned(reg: dict) -> bool:
    rev = reg.get("reviewer")
    status = (reg.get("status") or "").upper()
    if rev is None:
        return True
    if status == "UNSIGNED":
        return True
    if isinstance(rev, dict) and not (rev.get("name") and rev.get("date")):
        return True
    return False


def gap(missing: str, why: str, skill: str, field: str | None = None, rule_ids: list | None = None) -> dict:
    row = {"missing": missing, "why_it_matters": why, "skill_to_run": skill, "code": G_GAP}
    if field:
        row["field"] = field
    if rule_ids:
        row["rule_ids"] = list(rule_ids)
    return row


def flag(code: str, message: str, rule_ids: list | None = None, field: str | None = None) -> dict:
    row = {"code": code, "message": message}
    if rule_ids:
        row["rule_ids"] = list(rule_ids)
    if field:
        row["field"] = field
    return row


def date_to_year(iso: str) -> int:
    """FV-DATE-TO-YEAR: calendar year of ISO date."""
    if not ISO_DATE.match(iso):
        raise Hard(E_FILE, f"date not ISO YYYY-MM-DD: {iso}", FV_DATE_TO_YEAR)
    return int(iso[:4])


def ensure_range_pair(low, high, label: str):
    if low is None or high is None:
        return None
    if low == high:
        raise Hard(E_USAGE, f"{label}: adapter refuses a single point (low==high); ranges only")
    return {"low": low, "high": high}


def collect_check_markers(obj, path="$", out=None):
    if out is None:
        out = []
    if isinstance(obj, str):
        if "[CHECK]" in obj:
            out.append({"path": path, "kind": "CHECK", "code": G_CHECK})
        if "[GAP]" in obj and obj.strip() != "[GAP]":
            # bare [GAP] values are also markers; keep both
            out.append({"path": path, "kind": "GAP", "code": G_GAP})
        elif obj.strip() == "[GAP]":
            out.append({"path": path, "kind": "GAP", "code": G_GAP})
        return out
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("state",) and v == "GAP":
                out.append({"path": f"{path}.{k}", "kind": "GAP"})
            collect_check_markers(v, f"{path}.{k}", out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            collect_check_markers(v, f"{path}[{i}]", out)
    return out


def adapt_revenue(reg: dict, gaps: list, flags: list, adopted: bool) -> dict:
    """A1: per-currency series from countries[].years; never sum currencies without FX."""
    out = {
        "currencies": {},
        "reference_date": reg.get("reference_date"),
        "asset": reg.get("asset"),
        "basis": reg.get("basis"),
        "pointers": [],
        "probability_of_success_display": None,
    }
    # R-R23: reference date must look like an input-supplied ISO date; flag suspicious inventions
    rd = reg.get("reference_date")
    if isinstance(rd, str) and rd.upper() == "[GAP]":
        gaps.append(gap("reference_date", "revenue reference date is [GAP]; valuation_date cannot be taken from it", SKILL_REVENUE, "reference_date", ["R-R23"]))
        flags.append(flag(F_RR23, "reference_date is [GAP] on the revenue register", ["R-R23"], "reference_date"))
        out["reference_date"] = None
    elif isinstance(rd, str) and not ISO_DATE.match(rd):
        flags.append(flag(F_RR23, "reference_date is not an ISO date; treat as suspect invented value", ["R-R23"], "reference_date"))

    pos = reg.get("probability_of_success")
    if isinstance(pos, dict):
        if pos.get("state") == "GAP":
            gaps.append(gap("probability_of_success", pos.get("consequence") or "PoS missing on revenue register", SKILL_REVENUE, "probability_of_success", ["R-R15"]))
        elif pos.get("applied") is True:
            raise Hard(E_APPLIED_POS, "revenue probability_of_success.applied must be false; risking lives in valuation", "R-R15")
        elif pos.get("applied") is False:
            # display only — never into cashflows
            if "low" in pos and "high" in pos:
                out["probability_of_success_display"] = {
                    "low": pos["low"],
                    "high": pos["high"],
                    "mid_carried_not_used_as_point": pos.get("mid"),
                    "applied": False,
                    "rule_ids": ["R-R15"],
                    "note": "display only; not applied to DCF cash flows",
                }

    basis = (reg.get("basis") or "")
    if "unrisked" not in basis.lower() or "undiscounted" not in basis.lower():
        flags.append(flag(F_UNSOURCED, "revenue basis must state unrisked and undiscounted", ["R-basis"], "basis"))

    if reg.get("recommended_forecast") is not None:
        raise Hard(E_USAGE, "recommended_forecast must be null")
    if reg.get("adopted_forecast") not in (None, "HUMAN ONLY"):
        raise Hard(E_USAGE, "adopted_forecast must be HUMAN ONLY when present")

    by_ccy: dict[str, dict] = {}
    for i, c in enumerate(reg.get("countries") or []):
        if not isinstance(c, dict):
            continue
        country = c.get("country")
        currency = c.get("currency")
        state = c.get("state")
        ptr = f"{SKILL_REVENUE}:countries[{i}]"
        if state == "GAP":
            gaps.append(gap(f"country {country}", "country state is GAP; no series used", SKILL_REVENUE, ptr, ["R-R9"]))
            continue
        if not currency:
            gaps.append(gap(f"currency for {country}", "currency missing", SKILL_REVENUE, ptr))
            continue
        years = c.get("years") or {}
        bucket = by_ccy.setdefault(currency, {"scenarios": {"low": {}, "mid": {}, "high": {}}, "countries": [], "peak_net_revenue": None, "pointers": []})
        bucket["countries"].append(country)
        bucket["pointers"].append(ptr)
        for scen in ("low", "mid", "high"):
            for row in years.get(scen) or []:
                if not isinstance(row, dict):
                    continue
                y = row.get("year")
                net = row.get("net")
                if y is None:
                    continue
                if net is None:
                    gaps.append(gap(f"net {country} {scen} {y}", "net is null; gross is not used as net", SKILL_REVENUE, f"{ptr}.years.{scen}", ["R-R15"]))
                    continue
                y = int(y)
                cell = bucket["scenarios"][scen].setdefault(y, {"year": y, "value": 0.0, "source_field": f"{ptr}.years.{scen}", "rule_ids": ["R-R25"]})
                cell["value"] = float(cell["value"]) + float(net)
        peak = c.get("peak_net_range")
        if isinstance(peak, dict) and peak.get("state") == "GAP":
            gaps.append(gap(f"peak_net {country}", "peak_net_range is GAP", SKILL_REVENUE, f"{ptr}.peak_net_range"))
        elif isinstance(peak, dict) and "low" in peak and "high" in peak:
            # keep per-currency peak as range; do not invent a midpoint
            prev = bucket["peak_net_revenue"]
            if prev is None:
                bucket["peak_net_revenue"] = {
                    "low": peak["low"],
                    "high": peak["high"],
                    "mid_carried_not_used_as_point": peak.get("mid"),
                    "unit": currency,
                    "source_field": f"{ptr}.peak_net_range",
                    "rule_ids": ["R-R25"],
                }
            else:
                bucket["peak_net_revenue"] = {
                    "low": prev["low"] + peak["low"],
                    "high": prev["high"] + peak["high"],
                    "mid_carried_not_used_as_point": None,
                    "unit": currency,
                    "source_field": "sum_within_currency",
                    "rule_ids": ["R-R25", "A1"],
                }
        # exclusivity / launch from revenue as secondary pointers (A3 prefers IP register)
        if c.get("exclusivity_end_year") is not None:
            bucket.setdefault("revenue_exclusivity_end_years", []).append({
                "country": country,
                "year": c["exclusivity_end_year"],
                "source_field": f"{ptr}.exclusivity_end_year",
            })
        if c.get("launch_year") is not None:
            bucket.setdefault("launch_years", []).append({
                "country": country,
                "year": c["launch_year"],
                "source_field": f"{ptr}.launch_year",
                "basis": c.get("launch_year_basis"),
            })

    # materialize year dicts to sorted lists
    for ccy, bucket in by_ccy.items():
        for scen in ("low", "mid", "high"):
            years_map = bucket["scenarios"].get(scen) or {}
            bucket["scenarios"][scen] = [years_map[y] for y in sorted(years_map)]
    out["currencies"] = by_ccy
    if adopted and not by_ccy:
        gaps.append(gap("net revenue series", "no computed country series available", SKILL_REVENUE))
    return out


def adapt_timeline(reg: dict, gaps: list, flags: list, stage_costs: list) -> dict:
    """A2: stage probability and duration ranges from TE; costs from user or GAP."""
    out = {
        "cumulative_pos": None,
        "stages": [],
        "timeline_months": None,
        "final_number_status": None,
        "pointers": list(reg.get("pointers") or []),
    }
    pos = reg.get("pos") or {}
    if isinstance(pos, dict):
        out["final_number_status"] = pos.get("final_number_status")
        ro = pos.get("range_overall") or {}
        if "low" in ro and "high" in ro:
            out["cumulative_pos"] = {
                "low": ro["low"],
                "high": ro["high"],
                "mid_carried_not_used_as_point": ro.get("mid"),
                "source_field": "pos.range_overall",
                "rule_ids": ["B-R5"],
                "passage_ids": [],
            }
        scope = pos.get("regulatory_scope") or ""
        if "[GAP]" in scope or "EU approval probability" in scope:
            flags.append(flag(F_BR7, "EU approval probability remains [GAP] on TE timeline", ["B-R7"]))
            gaps.append(gap("EU approval probability", "TE states EU PoS as [GAP]; not fabricated", SKILL_TIMELINE, "pos.regulatory_scope", ["B-R7"]))

        transitions = (pos.get("benchmark") or {}).get("transitions") or []
        adjusted = pos.get("adjusted") or {}
        # Per-transition rates: prefer adjusted overall decomposition when transition rates only on benchmark
        bench_rates = (pos.get("benchmark") or {}).get("pos") or []
        # Build stage probability ranges from adjusted technical/regulatory only if transitions align;
        # use benchmark pos as mid carrier with low/high from adjusted overall scaled — keep simple:
        # each transition gets low/mid/high from adjusted overall * (transition/base_overall) when possible,
        # else carry benchmark rate as a degenerate refuse: require low!=high so expand with adjusted overall bounds.
        base_overall = ((pos.get("benchmark") or {}).get("chain") or {}).get("overall")
        for idx, tr in enumerate(transitions):
            rate = bench_rates[idx] if idx < len(bench_rates) else None
            if rate is None:
                gaps.append(gap(f"stage {tr}", "transition rate missing", SKILL_TIMELINE, f"pos.benchmark.pos[{idx}]"))
                continue
            # Range: scale adjusted overall low/high relative to benchmark overall onto the transition rate
            if base_overall and adjusted.get("low") and adjusted.get("high") and base_overall != 0:
                scale_lo = adjusted["low"]["overall"] / base_overall
                scale_hi = adjusted["high"]["overall"] / base_overall
                plo, phi = rate * scale_lo, rate * scale_hi
                if plo > phi:
                    plo, phi = phi, plo
                if plo == phi:
                    # still a point — widen is inventing; mark GAP for range
                    gaps.append(gap(f"stage {tr} range", "adjusted scale produced a point; team must supply stage probability range", SKILL_TIMELINE, tr, ["A2"]))
                    prob = None
                else:
                    prob = {"low": plo, "high": phi, "mid_carried_not_used_as_point": rate, "source_field": f"pos.benchmark.pos[{idx}]*adjusted", "rule_ids": ["A2", "B-R5"]}
            else:
                gaps.append(gap(f"stage {tr} range", "cannot form a probability range from TE without adjusted overall; point rates are not used as the value", SKILL_TIMELINE, tr, ["A2"]))
                prob = None
            out["stages"].append({
                "name": tr,
                "transition": tr,
                "prob_success": prob,
                "years": None,
                "duration_years": None,
                "cost": None,
            })

    timeline = reg.get("timeline") or {}
    trange = timeline.get("range")
    status = (timeline.get("range_status") or "").upper()
    if trange is None or status == "BLOCKED":
        flags.append(flag(F_BR9, "timeline range BLOCKED or null", ["B-R9"]))
        gaps.append(gap("timeline range", "TE timeline blocked until owner chooses a duration row", SKILL_TIMELINE, "timeline.range", ["B-R9"]))
    elif isinstance(trange, dict) and "low_months" in trange and "high_months" in trange:
        out["timeline_months"] = {
            "low": trange["low_months"],
            "high": trange["high_months"],
            "mid_carried_not_used_as_point": trange.get("mid_months"),
            "source_field": "timeline.range",
            "rule_ids": ["B-R9"],
        }

    # Duration per phase → duration_years ranges (not calendar years yet)
    per_phase = timeline.get("per_phase") or []
    by_tr = {s["transition"]: s for s in out["stages"]}
    for ph in per_phase:
        if not isinstance(ph, dict):
            continue
        tr = ph.get("transition")
        if tr not in by_tr:
            by_tr[tr] = {"name": tr, "transition": tr, "prob_success": None, "years": None, "duration_years": None, "cost": None}
            out["stages"].append(by_tr[tr])
        spread = ph.get("area_spread_years")
        mid_y = ph.get("mid_years")
        if isinstance(spread, list) and len(spread) == 2 and spread[0] != spread[1]:
            by_tr[tr]["duration_years"] = {
                "low": float(spread[0]),
                "high": float(spread[1]),
                "mid_carried_not_used_as_point": mid_y,
                "source_field": "timeline.per_phase",
                "rule_ids": ["A2", "B-R9"],
            }
        elif mid_y is not None:
            gaps.append(gap(f"duration {tr}", "only mid_years present; range required (A2)", SKILL_TIMELINE, tr, ["A2"]))

    # Attach costs from user (A2)
    cost_by = {}
    for sc in stage_costs or []:
        key = sc.get("transition") or sc.get("name")
        if key:
            cost_by[key] = sc
    for st in out["stages"]:
        sc = cost_by.get(st["transition"]) or cost_by.get(st["name"])
        if not sc:
            gaps.append(gap(f"stage cost {st['name']}", "stage costs are not in TE; supply stage_costs or accept GAP", SKILL_TIMELINE, st["name"], ["A2"]))
            st["cost"] = {"state": "GAP", "code": G_STAGE_COST, "rule_ids": ["A2"]}
        else:
            if sc.get("low") is None or sc.get("high") is None:
                gaps.append(gap(f"stage cost {st['name']}", "stage cost must be a range with low and high", SKILL_TIMELINE, st["name"], ["A2"]))
                st["cost"] = {"state": "GAP", "code": G_STAGE_COST, "rule_ids": ["A2"]}
            elif sc["low"] == sc["high"]:
                raise Hard(E_USAGE, f"stage cost for {st['name']} is a single point; ranges only", "A2")
            else:
                st["cost"] = {
                    "low": sc["low"],
                    "high": sc["high"],
                    "mid_carried_not_used_as_point": sc.get("mid"),
                    "source_ref": sc.get("source_ref") or "user:stage_costs",
                    "rule_ids": ["A2"],
                }

    # final_number never becomes cumulative_pos
    if reg.get("final_number") is not None:
        flags.append(flag(F_UNSOURCED, "final_number is human-owned; adapter uses pos.range_overall only", ["B-R6"], "final_number"))

    return out


def adapt_exclusivity(reg: dict, gaps: list, flags: list) -> list:
    """A3: one scenario per effective_dates view; FV-DATE-TO-YEAR."""
    scenarios = []
    for i, row in enumerate(reg.get("effective_dates") or []):
        if not isinstance(row, dict):
            continue
        market = row.get("market")
        view = row.get("view")
        date = row.get("date")
        rule_ids = list(row.get("rule_ids") or [])
        rule_ids.append(FV_DATE_TO_YEAR)
        rule_ids.append("A3")
        ptr = f"{SKILL_EXCLUSIVITY}:effective_dates[{i}]"
        if date is None:
            gaps.append(gap(f"exclusivity {market} {view}", row.get("gap_ref") or "date null", SKILL_EXCLUSIVITY, ptr, rule_ids + ["C-R10"]))
            scenarios.append({
                "market": market,
                "view": view,
                "date": None,
                "exclusivity_end_year": None,
                "state": "GAP",
                "source_field": ptr,
                "rule_ids": rule_ids,
                "gap_ref": row.get("gap_ref"),
            })
            continue
        year = date_to_year(date)
        scenarios.append({
            "market": market,
            "view": view,
            "date": date,
            "exclusivity_end_year": year,
            "state": "computed",
            "source_field": ptr,
            "rule_ids": rule_ids,
            "note": "human picks which view informs erosion; adapter does not choose",
        })
    if reg.get("fto_opinion") not in (None, "HUMAN ONLY"):
        raise Hard(E_USAGE, "fto_opinion must be HUMAN ONLY")
    if not scenarios:
        gaps.append(gap("effective_dates", "no exclusivity dates on register", SKILL_EXCLUSIVITY, "effective_dates", ["C-R10"]))
    return scenarios


def adapt_financial(reg: dict | None, gaps: list, flags: list, adopted: bool) -> dict | None:
    """A4 context only."""
    if reg is None:
        gaps.append(gap("financial register", "not supplied; company-mode bridge unavailable", SKILL_FINANCIAL, rule_ids=["A4"]))
        return None
    ctx = {
        "role": "context_only",
        "rule_ids": ["A4"],
        "company": reg.get("company") or reg.get("asset"),
        "runway_scenarios": reg.get("runway_scenarios"),
        "financing_obligations": reg.get("financing_obligations"),
        "licensor_obligations": reg.get("licensor_obligations"),
        "contingent_commitments": reg.get("contingent_commitments"),
        "tax_attributes": reg.get("tax_attributes"),
        "going_concern": reg.get("going_concern"),
        "human_only": reg.get("human_only"),
        "adopted": False,
    }
    if adopted:
        ctx["adopted"] = True
        ctx["note"] = "signed financial register available as company-mode bridge context; not a valuation"
    else:
        ctx["note"] = "UNSIGNED or preview: financial context not adopted"
    return ctx


def adapt_viability(reg: dict | None, gaps: list, flags: list, adopted: bool) -> dict | None:
    """A4: analog_range for assumption checks; options name scenarios only."""
    if reg is None:
        gaps.append(gap("viability register", "not supplied; analog peak and commercial scenarios unavailable", SKILL_VIABILITY, rule_ids=["A4"]))
        return None
    if reg.get("recommended_option") is not None:
        raise Hard(E_USAGE, "recommended_option must be null")
    if reg.get("commercial_decision") not in (None, "HUMAN ONLY"):
        raise Hard(E_USAGE, "commercial_decision must be HUMAN ONLY")
    if reg.get("forecast_error_band") is not None:
        flags.append(flag(G_CHECK, "forecast_error_band must stay null ([CHECK] disabled)", ["H-R3", "H-R10"], "forecast_error_band"))
        # do not fill — force null in output
    options = []
    for opt in reg.get("options") or []:
        if opt.get("recommended") is not False:
            raise Hard(E_USAGE, "viability options.recommended must be false")
        options.append({
            "option": opt.get("option"),
            "recommended": False,
            "names_scenario": True,
            "evidence_for": opt.get("evidence_for"),
            "evidence_against": opt.get("evidence_against"),
            "rule_ids": ["A4", "H-R1"],
        })
    analog = reg.get("analog_range")
    analog_out = None
    if analog is None:
        gaps.append(gap("analog_range", "null on viability register", SKILL_VIABILITY, "analog_range", ["H-R1", "A4"]))
    elif isinstance(analog, dict):
        if analog.get("n", 0) < 3:
            gaps.append(gap("analog_range", "n<3 is GAP under H-R1", SKILL_VIABILITY, "analog_range", ["H-R1"]))
        else:
            analog_out = {
                "low": analog["low"],
                "high": analog["high"],
                "median_carried_not_used_as_point": analog.get("median"),
                "n": analog["n"],
                "currency": analog.get("currency"),
                "geography": analog.get("geography"),
                "source_refs": list(analog.get("source_refs") or []),
                "rule_ids": ["H-R1", "A4"],
            }
    return {
        "role": "context_only",
        "adopted": bool(adopted),
        "analog_peak_sales": analog_out,
        "scenario_options": options,
        "conditions": reg.get("conditions"),
        "forecast_error_band": None,
        "rule_ids": ["A4"],
    }


def build_dcf_inputs(revenue_ccy: dict, currency: str, valuation_date: str | None, exclusivity_scenarios: list) -> dict:
    scenarios = []
    for name in ("low", "mid", "high"):
        series = revenue_ccy.get("scenarios", {}).get(name) or []
        scenarios.append({
            "name": name,
            "net_revenue": [{"year": r["year"], "value": r["value"]} for r in series],
            "cost_structure": None,  # team-supplied later; not from TE
            "source_rule_ids": ["A1", "R-R25"],
        })
    return {
        "asset": {"name": revenue_ccy.get("asset_name")},
        "valuation_date": valuation_date,
        "currency": currency,
        "timing": "end_year",
        "discount_rates": None,
        "terminal": None,
        "scenarios": scenarios,
        "exclusivity_views": exclusivity_scenarios,
        "peak_net_revenue": revenue_ccy.get("peak_net_revenue"),
        "adapters": {"rule_ids": ["A1", FV_DATE_TO_YEAR]},
    }


def maybe_combine(per_currency: dict, fx: dict | None, combine: bool, gaps: list) -> dict | None:
    """A1: combine only with dated FX table."""
    if not combine:
        return None
    if len(per_currency) <= 1:
        return None
    if not fx:
        raise Hard(E_FX_MIXED, "mixed currencies present; supply fx_table with date and source_ref to combine, or run per currency (A1)", "A1")
    if not fx.get("date") or not fx.get("source_ref"):
        raise Hard(E_FX_TABLE, "fx_table requires date and source_ref", "A1")
    if not ISO_DATE.match(str(fx["date"])):
        raise Hard(E_FX_TABLE, "fx_table.date must be ISO YYYY-MM-DD", "A1")
    base = fx.get("base_currency")
    rates = fx.get("rates") or {}
    if not base or base not in rates and base not in per_currency:
        # base may be identity
        pass
    combined = {"currency": base, "scenarios": {"low": {}, "mid": {}, "high": {}}, "fx": {"date": fx["date"], "source_ref": fx["source_ref"], "rule_ids": ["A1"]}}
    for ccy, block in per_currency.items():
        if ccy == base:
            rate = 1.0
        else:
            if ccy not in rates:
                raise Hard(E_FX_TABLE, f"fx_table.rates missing {ccy}", "A1")
            rate = float(rates[ccy])
        for scen, series in (block.get("scenarios") or {}).items():
            bucket = combined["scenarios"].setdefault(scen, {})
            for row in series:
                y = row["year"]
                bucket[y] = bucket.get(y, 0.0) + float(row["value"]) * rate
    combined["scenarios"] = {
        s: [{"year": y, "value": combined["scenarios"][s][y]} for y in sorted(combined["scenarios"][s])]
        for s in combined["scenarios"]
    }
    return combined


def run(manifest: dict, base: Path) -> dict:
    gaps: list = []
    flags: list = []
    preview = bool(manifest.get("preview"))

    def path_for(key: str) -> Path | None:
        p = manifest.get(key)
        if not p:
            return None
        path = Path(p) if Path(p).is_absolute() else base / p
        return path

    req = {}
    for key, label in (
        ("revenue_register", "revenue"),
        ("timeline_estimate", "timeline"),
        ("exclusivity_register", "exclusivity"),
    ):
        p = path_for(key)
        if not p:
            gaps.append(gap(label, f"manifest.{key} missing", {
                "revenue": SKILL_REVENUE, "timeline": SKILL_TIMELINE, "exclusivity": SKILL_EXCLUSIVITY
            }[label]))
            req[key] = None
        else:
            req[key] = load_json(p, label)

    fin_p = path_for("financial_register")
    via_p = path_for("viability_register")
    financial = load_json(fin_p, "financial") if fin_p else None
    viability = load_json(via_p, "viability") if via_p else None

    # UNSIGNED handling
    adopted = {}
    for key, reg, skill in (
        ("revenue", req["revenue_register"], SKILL_REVENUE),
        ("timeline", req["timeline_estimate"], SKILL_TIMELINE),
        ("exclusivity", req["exclusivity_register"], SKILL_EXCLUSIVITY),
        ("financial", financial, SKILL_FINANCIAL),
        ("viability", viability, SKILL_VIABILITY),
    ):
        if reg is None:
            adopted[key] = False
            continue
        unsigned = is_unsigned(reg)
        if unsigned and not preview:
            raise Hard(E_UNSIGNED, f"{key} register is UNSIGNED (reviewer null or status UNSIGNED); refuse as adopted input", "A-guard")
        if unsigned and preview:
            flags.append(flag(E_UNSIGNED, f"{key} UNSIGNED; preview mode — not adopted", field=key))
            adopted[key] = False
        else:
            adopted[key] = True

    # Pass through CHECK/GAP markers from source
    for label, reg in (("revenue", req["revenue_register"]), ("timeline", req["timeline_estimate"]),
                       ("exclusivity", req["exclusivity_register"]), ("financial", financial), ("viability", viability)):
        if not reg:
            continue
        for m in collect_check_markers(reg):
            if m.get("kind") == "CHECK":
                flags.append(flag(G_CHECK, f"{label} contains [CHECK] at {m['path']}; not filled", field=m["path"]))

    revenue_out = adapt_revenue(req["revenue_register"], gaps, flags, adopted["revenue"]) if req["revenue_register"] else {"currencies": {}}
    timeline_out = adapt_timeline(req["timeline_estimate"], gaps, flags, manifest.get("stage_costs") or []) if req["timeline_estimate"] else {"stages": [], "cumulative_pos": None}
    excl_out = adapt_exclusivity(req["exclusivity_register"], gaps, flags) if req["exclusivity_register"] else []
    fin_out = adapt_financial(financial, gaps, flags, adopted.get("financial", False))
    via_out = adapt_viability(viability, gaps, flags, adopted.get("viability", False))

    valuation_date = manifest.get("valuation_date") or revenue_out.get("reference_date")
    asset_name = manifest.get("asset_name") or revenue_out.get("asset") or (req["timeline_estimate"] or {}).get("asset")

    per_currency = {}
    for ccy, block in (revenue_out.get("currencies") or {}).items():
        block = dict(block)
        block["asset_name"] = asset_name
        dcf = build_dcf_inputs(block, ccy, valuation_date, excl_out)
        dcf["asset"]["name"] = asset_name
        # rNPV partial: stages + scenarios without filling costs if GAP
        stages = []
        for st in timeline_out.get("stages") or []:
            stages.append({
                "name": st["name"],
                "years": st.get("years"),
                "duration_years": st.get("duration_years"),
                "cost": st.get("cost"),
                "prob_success": st.get("prob_success"),
                "source_ref": f"{SKILL_TIMELINE}:{st['name']}",
            })
        rnpv = {
            "asset": {"name": asset_name},
            "valuation_date": valuation_date,
            "currency": ccy,
            "timing": "end_year",
            "discount_rates": None,
            "terminal": None,
            "stages": stages,
            "scenarios": dcf["scenarios"],
            "cumulative_pos": timeline_out.get("cumulative_pos"),
        }
        assumptions = {
            "asset": {"name": asset_name},
            "reference_date": valuation_date,
            "benchmarks": {
                "cumulative_pos": timeline_out.get("cumulative_pos"),
                "analog_peak_sales": (via_out or {}).get("analog_peak_sales"),
                "exclusivity_scenarios": excl_out,
            },
            "peak_net_revenue": block.get("peak_net_revenue"),
            "rule_ids": ["A2", "A3", "A4", FV_DATE_TO_YEAR],
        }
        drivers = []
        if block.get("peak_net_revenue"):
            drivers.append({
                "name": "peak_net_revenue",
                "unit": block["peak_net_revenue"].get("unit"),
                "low": block["peak_net_revenue"]["low"],
                "high": block["peak_net_revenue"]["high"],
                "source_ref": block["peak_net_revenue"].get("source_field"),
                "rule_ids": block["peak_net_revenue"].get("rule_ids"),
            })
        if timeline_out.get("cumulative_pos"):
            drivers.append({
                "name": "probability_of_success",
                "unit": "fraction",
                "low": timeline_out["cumulative_pos"]["low"],
                "high": timeline_out["cumulative_pos"]["high"],
                "source_ref": "pos.range_overall",
                "rule_ids": ["B-R5", "A2"],
            })
        per_currency[ccy] = {
            "dcf_input": dcf,
            "rnpv_input": rnpv,
            "assumptions_input": assumptions,
            "scenario_drivers": drivers,
        }

    fx = manifest.get("fx_table")
    combine = bool(manifest.get("combine_currencies"))
    combined_series = maybe_combine(revenue_out.get("currencies") or {}, fx, combine, gaps)

    result = {
        "ok": True,
        "adapter": "adapt_te_registers",
        "version": "0.2.0",
        "rulings": ["A1", "A2", "A3", "A4"],
        "engineering_rules": [
            {
                "id": FV_DATE_TO_YEAR,
                "statement": "Integer exclusivity end year is the calendar year of the ISO date (YYYY of YYYY-MM-DD); no fiscal-year shift.",
                "reason": "TE effective_dates use calendar ISO dates; valuation erosion uses integer years; a silent fiscal shift would invent a year the register does not state.",
            }
        ],
        "adopted": adopted,
        "gaps": gaps,
        "flags": flags,
        "per_currency": per_currency,
        "combined_currency_series": combined_series,
        "exclusivity_scenarios": excl_out,
        "timeline": {
            "cumulative_pos": timeline_out.get("cumulative_pos"),
            "timeline_months": timeline_out.get("timeline_months"),
            "stages": timeline_out.get("stages"),
            "final_number_status": timeline_out.get("final_number_status"),
        },
        "context": {
            "financial": fin_out,
            "commercial": via_out,
        },
        "recommended_valuation": None,
        "adopted_valuation": "HUMAN ONLY",
    }
    return result


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("manifest")
    ap.add_argument("--out")
    ap.add_argument("--pretty", action="store_true")
    args = ap.parse_args(argv[1:])
    man_path = Path(args.manifest)
    try:
        manifest = json.loads(man_path.read_text())
    except Exception as ex:
        print(f"{E_FILE}: cannot read manifest: {ex}", file=sys.stderr)
        return 2
    try:
        out = run(manifest, man_path.parent)
    except Hard as ex:
        payload = {"ok": False, "error": ex.code, "message": str(ex), "rule_id": ex.rule_id, "recommended_valuation": None, "adopted_valuation": "HUMAN ONLY"}
        text = json.dumps(payload, indent=2 if args.pretty else None)
        if args.out:
            Path(args.out).write_text(text + "\n")
        print(text)
        return 1
    text = json.dumps(out, indent=2 if args.pretty else None)
    if args.out:
        Path(args.out).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
