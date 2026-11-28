#!/usr/bin/env python3
"""Revenue and price range calculator for skill R (deal-level, unrisked, undiscounted). Deterministic, offline.

Usage: forecast_range.py input.json [--pretty] [--rules PATH]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

What it computes, per country (US, DE, FR, IT, ES, UK; each in its own currency) and per calendar year:
  gross revenue = patients x share(t) x adherence x list price per patient-year
  net revenue   = gross revenue x net-to-list ratio                    (the ratio is a deal-team assumption, never a default)
  loss-of-exclusivity (LOE) factor applied from the exclusivity end year when the team supplies erosion parameters:
      f(Y) = clamp((Y - end year) / years_to_floor, 0, 1); price x (1 - f x price decline); volume x (1 - f x volume decline)
Scenarios pair the low case of every driver (latest launch, highest erosion) into "low", the mid cases into "mid", and the high cases
(earliest launch, lowest erosion) into "high". A sensitivity table varies each driver alone, low to high, around mid.
Probability of success is displayed alongside and NEVER applied: no risk adjustment, no discounting (rules R-R2, FC-NO-RISK-ADJUSTMENT, FC-NO-DISCOUNTING); the keys
discount_rate, wacc, npv, risk_adjust and the like are rejected. Market Access outputs, when supplied, appear in side-by-side columns
and are never merged. The adopted forecast is HUMAN ONLY.

Input: asset {name}, reference_date (from the inputs) or, when the inputs give none, run_date with reference_date absent or null (R-R23, R-ENG9:
  the output then reads reference_date "[GAP] not supplied; run date YYYY-MM-DD used as the as-of date for the price-date check"), horizon_years (required; the deal team sets it, rule FC-HORIZON-TEAM-SET), report_currency (optional),
  fx {date, source, rates {CUR: units of report currency per unit}},
  probability_of_success {low, mid, high, source_ref} | null,
  comparison_cases [{label, country, metric (peak_gross | peak_net), currency, value {low, mid, high} | {point}, source_ref, date}] (optional; shown side by side, never merged),
  countries [{country, currency, launch_year {early, mid, late}, launch_year_basis (optional text, for example "EU approval year"; flagged, used as given, R-R10),
      patients {low, mid, high},
      patient_growth {low, mid, high (percent per year), source_ref} | null   (legacy patient_growth_pct accepted only as 0 = not supplied),
      uptake {basis [refs], path [{year, low, mid, high}], hold_after_last_year {set_by, reason} | absent},
      competitor_entries [{agent, pipeline_ref, entry_year {early, mid, late}, share_loss {low, mid, high}, source_ref}] | [] with competitor_entries_none_reason | absent,
      adherence {low, mid, high}, list_price {per_patient_year {low, mid, high}, source {ref, date}, public},
      price_events [{kind, from_year {early, mid, late}, price_change {low, mid, high}, source_ref, set_by}] (team-supplied statutory or negotiated price changes),
      de_negotiated_amount {ratio_to_launch_price {low, mid, high}, source_ref, set_by} (DE only), us_ira {approval_date, modality (drug | biological)} (US only),
      net_price {ratio {low, mid, high}, set_by, date, elements [{name, considered, note}]}, exclusivity_end,
      loe {price_decline, volume_decline {low, mid, high}, years_to_floor, source_ref},
      market_access_cross_check {pack_state, peak_net_revenue {low, mid, high} | null, source_ref}}]
When erosion is applied, cumulative revenue is also reported without erosion (cumulative_*_unadjusted, R-R25); every gap carries a rule id.
A field set to null is a GAP with a stated consequence; the calculator never estimates it. The calculator ships no default weight,
threshold, curve or ratio: every parameter is a team input with a source reference, or a [CHECK] rule that is disabled.

Rules (references/rules/forecast-rules.json). A rule computes only if its status is VERIFIED or ENGINEERING RULE; a [CHECK] rule is
disabled: the script prints a [CHECK] message and does not apply it (no default uptake curve, net ratio, erosion curve or share loss per entrant).
Date and year conventions (CONVENTION, ENGINEERING RULE): calendar years; launch is taken at the start of the launch year; after the last
supplied year the share path is held at its last value only as a flagged extrapolation (a GAP unless the team states hold_after_last_year);
erosion starts the year after the exclusivity end year (f = 0 in the end year); patient growth compounds from the launch year; a competitor
entry reduces the share from its entry year onward; a price event changes the price from its from_year onward; the German negotiated
amount applies from the seventh month after first marketing (SGB V paragraph 130b(3a), VP-R-080), so launch year 1 carries six months at the
launch price and six at the negotiated amount.
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["asset.name", "reference_date", "horizon_years"]
HERE = Path(__file__).resolve().parent
RULES_FILE = HERE.parent / "references" / "rules" / "forecast-rules.json"
COUNTRIES = {"US": "USD", "DE": "EUR", "FR": "EUR", "IT": "EUR", "ES": "EUR", "UK": "GBP"}
CURRENCIES = {"USD", "EUR", "GBP"}
FORBIDDEN_KEYS = {"discount_rate": "E_DISCOUNT", "wacc": "E_DISCOUNT", "npv": "E_DISCOUNT", "rnpv": "E_DISCOUNT", "discount_factor": "E_DISCOUNT",
                  "risk_adjust": "E_RISK_ADJUST", "risk_adjusted": "E_RISK_ADJUST", "pos_weight": "E_RISK_ADJUST", "probability_weighted": "E_RISK_ADJUST"}
DRIVERS = ["patients", "patient_growth", "uptake", "competitor_entry", "adherence", "list_price", "price_events", "net_ratio", "launch_year", "loe_decline"]
IRA_YEARS = {"drug": 7, "biological": 11}        # 42 U.S.C. 1320f-1(e)(1)(A)(ii) and (B)(ii), VP-R-070, VP-R-071
IRA_FIRST_YEAR = 2026                             # 42 U.S.C. 1320f(b)(1), VP-R-073
DE_SWITCH_MONTH = 7                               # SGB V paragraph 130b(3a), VP-R-080
MA_PACK_STATE = "draft 0.1.0, not Released"       # the Market Access pack state recorded in SKILL.md connectors (R-ENG8); update when the pack is Released
SC = ("low", "mid", "high")
GAP_RULE = [("patient_growth", "FC-PATIENT-GROWTH"), ("uptake.path", "FC-SHARE-HOLD"), ("uptake", "FC-UPTAKE-DEFAULT"), ("competitor_entries", "FC-ENTRY-LINK"),
            ("list_price", "FC-LIST-DATED"), ("de_negotiated_amount", "FC-DE-NEGOTIATED-AMOUNT-TIMING"), ("us_ira", "FC-US-IRA-TIMING"),
            ("net_price", "FC-NET-ASSUMPTION"), ("exclusivity_end", "R-R9")]


class RuleError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code, self.message = code, message


class Rules:
    def __init__(self, path=None):
        self.data = {r["id"]: r for r in json.loads(Path(path or RULES_FILE).read_text())["rules"]}

    def on(self, rid):
        return self.data[rid]["status"] in ("VERIFIED", "CORRECTED", "VERIFIED-REOPENED", "ENGINEERING RULE")

    def check_msg(self, rid):
        r = self.data[rid]
        return f"[CHECK] rule {rid} is disabled (status {r['status']}); nothing computed with it"


def pdate(v, field):
    if v is None:
        return None
    try:
        y, m, d = (int(x) for x in str(v).split("-"))
        return date(y, m, d)
    except Exception:
        raise RuleError("E_DATE", f"{field}: expected YYYY-MM-DD, got {v!r}")


def num(v, field):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise RuleError("E_RANGE", f"{field}: a number is required")
    return float(v)


def rng(o, field, lo=None, hi=None, required=True):
    if o is None:
        if required:
            raise RuleError("E_RANGE", f"{field}: low, mid and high are required")
        return None
    if not isinstance(o, dict) or any(k not in o for k in SC):
        raise RuleError("E_RANGE", f"{field}: low, mid and high are required")
    v = {k: num(o[k], f"{field}.{k}") for k in SC}
    if not (v["low"] <= v["mid"] <= v["high"]):
        raise RuleError("E_RANGE", f"{field}: need low <= mid <= high; the agent does not reorder a supplied range silently: ask the setter, or sort it low to high and label it 'sorted by the agent; setter to confirm' with a question to the setter [R-R22]")
    if lo is not None and v["low"] < lo or hi is not None and v["high"] > hi:
        raise RuleError("E_RANGE", f"{field}: outside {lo} to {hi}")
    return v


def scan_forbidden(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k.lower() in FORBIDDEN_KEYS:
                code = FORBIDDEN_KEYS[k.lower()]
                what = "discounting" if code == "E_DISCOUNT" else "risk adjustment"
                raise RuleError(code, f"{path}.{k}: {what} is not done in this skill; it belongs to the deal valuation capability, a future capability that this plugin does not contain [R-R2, R-R24]")
            scan_forbidden(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            scan_forbidden(v, f"{path}[{i}]")


def pick(rg, sc, inverse=False):
    """Value of a range in a scenario. inverse=True pairs the low-revenue case with the high value (erosion)."""
    if inverse:
        return rg[{"low": "high", "mid": "mid", "high": "low"}[sc]]
    return rg[sc]


def share_at(path, t):
    """Step function over supplied years; after the last supplied year the last value is held (flagged by the caller); None before launch."""
    if t < 1:
        return None
    last = None
    for p in path:
        if p["year"] <= t:
            last = p
    return last if last is not None else path[0]


def yrange(o, field):
    """A year range early <= mid <= late, returned in scenario order (low revenue = latest is NOT assumed here; callers pick)."""
    if not isinstance(o, dict) or any(k not in o for k in ("early", "mid", "late")):
        raise RuleError("E_RANGE", f"{field}: early, mid and late are required")
    e, m, l_ = (int(o[k]) for k in ("early", "mid", "late"))
    if not (e <= m <= l_):
        raise RuleError("E_RANGE", f"{field}: need early <= mid <= late")
    return {"early": e, "mid": m, "late": l_}


def ira_earliest_year(approval, modality):
    """Earliest initial price applicability year the statute allows: at least 7 (drug) or 11 (biological) years must have elapsed since
    approval as of the selected drug publication date, February 1 of the year that begins 2 years before that year (VP-R-070 to VP-R-073).
    Selection itself also depends on criteria of the statute that are not checked here; this is an earliest-possible year, never a prediction."""
    n = IRA_YEARS[modality]
    try:
        d = approval.replace(year=approval.year + n)
    except ValueError:                       # 29 February
        d = approval.replace(year=approval.year + n, day=28)
    pub_year = d.year if d <= date(d.year, 2, 1) else d.year + 1
    return max(pub_year + 2, IRA_FIRST_YEAR)


def country_inputs(c, ref, flags, gaps, rules, fx_used):
    code = c.get("country")
    if code not in COUNTRIES:
        raise RuleError("E_MARKET", f"country {code!r} is a [GAP]: only US, DE, FR, IT, ES and UK are in scope, country by country (no 'EU' price)")
    cur = c.get("currency")
    if cur not in CURRENCIES:
        raise RuleError("E_CURRENCY", f"{code}: currency {cur!r} is not one of USD, EUR, GBP")
    if cur != COUNTRIES[code]:
        raise RuleError("E_CURRENCY", f"{code}: currency {cur} differs from the country's own currency {COUNTRIES[code]}; nothing is converted")
    d = {"country": code, "currency": cur, "missing": []}
    ly = c.get("launch_year")
    if ly is None:
        d["missing"].append("launch_year")
    else:
        y = yrange(ly, f"{code}.launch_year")
        d["launch"] = {"low": y["late"], "mid": y["mid"], "high": y["early"]}
        lb = str(c.get("launch_year_basis") or "")
        if "approval" in lb.lower():
            flags.append(f"{code}: the team states the launch years are {lb}; they are used as given and computed, labelled so; the timeline owner confirms {code}'s own reimbursed availability year; no access delay is added (no source on country access delays is registered: [CHECK]) [R-R10, FC-COUNTRY-ONLY]")
    d["patients"] = rng(c.get("patients"), f"{code}.patients", lo=0, required=False)
    if d["patients"] is None:
        d["missing"].append("patients")
    # patient growth (rule FC-PATIENT-GROWTH): a sourced range or a GAP; a single unsourced figure is refused
    pg = c.get("patient_growth")
    legacy = c.get("patient_growth_pct")
    if pg is not None:
        if not isinstance(pg, dict) or not (pg.get("source_ref") or "").strip():
            raise RuleError("E_GROWTH", f"{code}.patient_growth: a low, mid and high range in percent per year with a source_ref is required")
        d["growth"] = {k: v / 100.0 for k, v in rng(pg, f"{code}.patient_growth", lo=-100).items()}
        d["growth_source"] = pg["source_ref"]
    elif legacy not in (None, 0, 0.0):
        raise RuleError("E_GROWTH", f"{code}.patient_growth_pct: a single growth figure is not accepted; supply patient_growth as low, mid and high with a source_ref")
    else:
        d["growth"] = None
        gaps.append({"country": code, "field": "patient_growth", "consequence": "no sourced patient growth range: patient numbers are held at the market register figure for every year of the horizon; the sensitivity row patient_growth is a GAP"})
    up = c.get("uptake")
    if up is None:
        d["missing"].append("uptake")
        d["uptake"] = None
        gaps.append({"country": code, "field": "uptake", "consequence": "no share path from sourced analogs: revenue cannot be computed; the rule FC-UPTAKE-DEFAULT is [CHECK] and ships no default curve"})
        flags.append(rules.check_msg("FC-UPTAKE-DEFAULT"))
    else:
        if not up.get("basis"):
            raise RuleError("E_UPTAKE", f"{code}.uptake: a basis (analog or source references) is required")
        path = []
        prev = 0
        for i, p in enumerate(up.get("path") or []):
            y = int(p["year"])
            if y <= prev or (i == 0 and y != 1):
                raise RuleError("E_UPTAKE", f"{code}.uptake.path: years must start at 1 and increase")
            prev = y
            path.append({"year": y, **rng({k: p.get(k) for k in SC}, f"{code}.uptake.path[{i}]", lo=0, hi=1)})
        if not path:
            raise RuleError("E_UPTAKE", f"{code}.uptake.path: at least one point is required")
        hold = up.get("hold_after_last_year")
        if hold is not None and not ((hold or {}).get("set_by") and (hold or {}).get("reason")):
            raise RuleError("E_UPTAKE", f"{code}.uptake.hold_after_last_year: set_by and reason are required")
        d["uptake"] = {"basis": up["basis"], "path": path, "hold": hold}
    # competitor entries (rule FC-ENTRY-LINK); no default share loss per entrant (FC-ENTRY-ORDER-DEFAULT is [CHECK])
    ce = c.get("competitor_entries")
    if ce is None:
        d["entries"] = None
        gaps.append({"country": code, "field": "competitor_entries", "consequence": "pipeline competitors from the market register are not linked to the share path: the share path does not respond to any competitor entry; the sensitivity row competitor_entry is a GAP"})
        flags.append(rules.check_msg("FC-ENTRY-ORDER-DEFAULT"))
    else:
        if not isinstance(ce, list):
            raise RuleError("E_ENTRY", f"{code}.competitor_entries: a list is required")
        if not ce and not (c.get("competitor_entries_none_reason") or "").strip():
            raise RuleError("E_ENTRY", f"{code}.competitor_entries: an empty list needs competitor_entries_none_reason (who states that no competitor enters, and why)")
        ents = []
        for i, e in enumerate(ce):
            if not (e.get("source_ref") or "").strip() or not (e.get("pipeline_ref") or "").strip():
                raise RuleError("E_ENTRY", f"{code}.competitor_entries[{i}]: pipeline_ref (the market register row) and source_ref (the share-loss source or team assumption) are required")
            ents.append({"agent": e.get("agent"), "pipeline_ref": e["pipeline_ref"], "year": yrange(e.get("entry_year"), f"{code}.competitor_entries[{i}].entry_year"),
                         "loss": rng(e.get("share_loss"), f"{code}.competitor_entries[{i}].share_loss", lo=0, hi=1), "source_ref": e["source_ref"]})
        d["entries"] = ents
        d["entries_none_reason"] = c.get("competitor_entries_none_reason")
    d["adherence"] = rng(c.get("adherence"), f"{code}.adherence", lo=0, hi=1, required=False)
    if d["adherence"] is None:
        d["adherence"] = {k: 1.0 for k in SC}
        d["adherence_missing"] = True
        flags.append(f"{code}: adherence not supplied; not applied (factor 1.0); revenue is per treated patient-year [FC-FUNNEL]")
    lp = c.get("list_price")
    if lp is None:
        d["missing"].append("list_price")
        d["list"] = None
        gaps.append({"country": code, "field": "list_price", "consequence": "no list price from a dated public source: gross and net revenue cannot be computed for this country"})
    else:
        src = lp.get("source") or {}
        if not src.get("ref") or not src.get("date"):
            raise RuleError("E_PRICE_SOURCE", f"{code}.list_price: needs source.ref and source.date (dated public source, or a team assumption marked public false)")
        sd = pdate(src["date"], f"{code}.list_price.source.date")
        if sd > ref:
            raise RuleError("E_PRICE_SOURCE", f"{code}.list_price: source dated after the reference date")
        if lp.get("public") is False:
            flags.append(f"{code}: list price is a team assumption, not a public dated source (labelled) [FC-LIST-DATED]")
        d["list"] = rng(lp.get("per_patient_year"), f"{code}.list_price.per_patient_year", lo=0)
        d["list_source"] = {"ref": src["ref"], "date": src["date"], "public": lp.get("public", True)}
    # price events (rule FC-PRICE-EVENTS): team-supplied statutory or negotiated price changes from a year onward
    evs = []
    for i, e in enumerate(c.get("price_events") or []):
        if not (e.get("source_ref") or "").strip() or not (e.get("set_by") or "").strip():
            raise RuleError("E_PRICE_EVENT", f"{code}.price_events[{i}]: source_ref and set_by are required")
        evs.append({"kind": e.get("kind"), "year": yrange(e.get("from_year"), f"{code}.price_events[{i}].from_year"),
                    "change": rng(e.get("price_change"), f"{code}.price_events[{i}].price_change", lo=0, hi=1), "source_ref": e["source_ref"]})
    d["events"] = evs
    d["de_amount"] = None
    d["ira"] = None
    if code == "DE":
        dn = c.get("de_negotiated_amount")
        if dn is None:
            gaps.append({"country": "DE", "field": "de_negotiated_amount", "consequence": "the negotiated reimbursement amount applies from the seventh month after first marketing (SGB V paragraph 130b(3a), VP-R-080); without the deal team's range for it, the launch price is applied in every year and German revenue after month six rests on the launch price"})
        else:
            if not (dn.get("source_ref") or "").strip() or not (dn.get("set_by") or "").strip():
                raise RuleError("E_PRICE_EVENT", "DE.de_negotiated_amount: source_ref and set_by are required (a team assumption, labelled so)")
            d["de_amount"] = rng(dn.get("ratio_to_launch_price"), "DE.de_negotiated_amount.ratio_to_launch_price", lo=0, hi=1)
    elif c.get("de_negotiated_amount") is not None:
        raise RuleError("E_PRICE_EVENT", f"{code}.de_negotiated_amount: applies to DE only")
    if code == "US":
        ira = c.get("us_ira")
        if ira:
            mod = ira.get("modality")
            if mod not in IRA_YEARS:
                raise RuleError("E_PRICE_EVENT", "US.us_ira.modality must be drug or biological")
            ad = pdate(ira.get("approval_date"), "US.us_ira.approval_date")
            if ad is None:
                raise RuleError("E_PRICE_EVENT", "US.us_ira.approval_date is required (actual or assumed approval date, labelled)")
            d["ira"] = {"modality": mod, "approval_date": ad.isoformat(), "earliest_initial_price_applicability_year": ira_earliest_year(ad, mod)}
            for e in evs:
                if e["kind"] == "US-IRA" and e["year"]["early"] < d["ira"]["earliest_initial_price_applicability_year"]:
                    raise RuleError("E_PRICE_EVENT", f"US price event US-IRA starts in {e['year']['early']}, before the earliest year the statute allows ({d['ira']['earliest_initial_price_applicability_year']}; VP-R-070 to VP-R-073)")
        if not any(e["kind"] == "US-IRA" for e in evs) and not (c.get("us_ira_none_reason") or "").strip():
            gaps.append({"country": "US", "field": "us_ira", "consequence": "Medicare drug price negotiation is not addressed: a drug can be selected once at least 7 years (drug) or 11 years (biological) have elapsed since approval as of the selected drug publication date (42 U.S.C. 1320f-1(e)(1), 1320f(b)(3); VP-R-070 to VP-R-072); without a team-supplied price event or a stated reason, US late-life revenue rests on the list price path"})
    npz = c.get("net_price")
    if npz is None:
        d["net"] = None
        gaps.append({"country": code, "field": "net_price", "consequence": "net price is an assumption range the deal team must set; without it net revenue is not computed (no default ratio: rule FC-NET-DEFAULT-RATIO is [CHECK])"})
        flags.append(rules.check_msg("FC-NET-DEFAULT-RATIO"))
    else:
        if not (npz.get("set_by") or "").strip():
            raise RuleError("E_NET", f"{code}.net_price: set_by (the named deal-team member) is required: net is an assumption, labelled as such")
        d["net"] = rng(npz.get("ratio"), f"{code}.net_price.ratio", lo=0, hi=1)
        d["net_set_by"] = npz["set_by"]
        names = " ".join(str((e or {}).get("name", "")) for e in (npz.get("elements") or [])).lower()
        if code == "US" and "medicaid" not in names:
            flags.append("US: the net assumption does not state whether the Medicaid basic rebate is reflected (the greater of AMP minus best price or the minimum rebate percentage of AMP, 23.1 percent; 42 U.S.C. 1396r-8(c)(1), VP-R-090, VP-R-091); list the net elements considered in net_price.elements [FC-US-MEDICAID-REBATE-ELEMENT]")
        if not npz.get("elements"):
            flags.append(f"{code}: net_price.elements is empty: the gross-to-net components behind the ratio are not listed; one ratio is used for every year [FC-NET-ASSUMPTION]")
    xe = c.get("exclusivity_end")
    d["excl_end"] = pdate(xe, f"{code}.exclusivity_end")
    loe = c.get("loe")
    if d["excl_end"] is None:
        gaps.append({"country": code, "field": "exclusivity_end", "consequence": "the exclusivity end date (skill C) is not supplied: loss-of-exclusivity timing cannot be placed and no erosion is applied"})
        d["loe"] = None
    elif loe is None:
        flags.append(rules.check_msg("FC-LOE-DEFAULT-CURVE"))
        flags.append(f"{code}: erosion parameters not supplied; revenue after the exclusivity end year ({d['excl_end'].year}) is NOT eroded (shown as unadjusted), so revenue after {d['excl_end'].year} may be overstated: erosion can only lower revenue, never raise it; read pre_loe_cumulative for the years up to the exclusivity end [FC-LOE-DEFAULT-CURVE, R-R26, R-ENG7]")
        d["loe"] = None
    else:
        if not loe.get("source_ref"):
            raise RuleError("E_LOE", f"{code}.loe: source_ref is required (sourced erosion range or a team assumption named as such)")
        ytf = loe.get("years_to_floor")
        if not isinstance(ytf, (int, float)) or ytf <= 0:
            raise RuleError("E_LOE", f"{code}.loe.years_to_floor must be a positive number")
        d["loe"] = {"price": rng(loe.get("price_decline"), f"{code}.loe.price_decline", lo=0, hi=1),
                    "volume": rng(loe.get("volume_decline"), f"{code}.loe.volume_decline", lo=0, hi=1), "ytf": float(ytf), "source_ref": loe["source_ref"]}
    d["cross"] = c.get("market_access_cross_check")
    return d


YEAR_PICK = {"low": "late", "mid": "mid", "high": "early"}      # a later event or launch is the low-revenue case
EARLY_PICK = {"low": "early", "mid": "mid", "high": "late"}     # an earlier competitor or price cut is the low-revenue case


def series(d, sc, over=None, erosion=True):
    """Year -> (gross, net, loe_factor_applied). over replaces drivers by name with a scenario label (sensitivity).
    erosion=False returns the same path without the loss-of-exclusivity factor (the unadjusted comparison, R-R25)."""
    over = over or {}
    g = lambda name: over.get(name, sc)
    ly = d["launch"][g("launch_year")]
    out = {}
    first = d["launch"]["high"]
    for Y in range(first, first + d["_horizon"]):
        t = Y - ly + 1
        if t < 1:
            out[Y] = (0.0, 0.0 if d["net"] is not None else None, False)
            continue
        sp = share_at(d["uptake"]["path"], t)[g("uptake")]
        for e in d["entries"] or []:
            lab = g("competitor_entry")
            if Y >= e["year"][EARLY_PICK[lab]]:
                sp *= 1 - pick(e["loss"], lab, inverse=True)
        growth = d["growth"][g("patient_growth")] if d["growth"] else 0.0
        pat = d["patients"][g("patients")] * (1 + growth) ** (t - 1)
        price = d["list"][g("list_price")]
        lab = g("price_events")
        if d["de_amount"] is not None:
            neg = price * pick(d["de_amount"], lab)
            months_launch = max(0, min(12, DE_SWITCH_MONTH - 1 - (t - 1) * 12))
            price = (months_launch * price + (12 - months_launch) * neg) / 12.0
        for e in d["events"]:
            if Y >= e["year"][EARLY_PICK[lab]]:
                price *= 1 - pick(e["change"], lab, inverse=True)
        gross = pat * sp * d["adherence"][g("adherence")] * price
        net = gross * d["net"][g("net_ratio")] if d["net"] is not None else None
        applied = False
        if erosion and d["excl_end"] is not None and d["loe"] is not None:
            f = min(1.0, max(0.0, (Y - d["excl_end"].year) / d["loe"]["ytf"]))
            ld = g("loe_decline")
            pf = 1 - f * pick(d["loe"]["price"], ld, inverse=True)
            vf = 1 - f * pick(d["loe"]["volume"], ld, inverse=True)
            gross, net = gross * pf * vf, (net * pf * vf if net is not None else None)
            applied = f > 0
        out[Y] = (gross, net, applied)
    return out


def summarize(s, excl_year):
    ys = sorted(s)
    basis = 1 if all(s[y][1] is not None for y in ys) else 0   # use net when available
    peak_y = max(ys, key=lambda y: (s[y][basis] or 0.0))
    cum = lambda f, to=None: sum((s[y][f] or 0.0) for y in ys if to is None or y <= to)
    r = {"peak_year": peak_y, "peak_gross": s[peak_y][0], "peak_net": s[peak_y][1], "cumulative_gross": cum(0), "cumulative_net": cum(1) if basis else None}
    if excl_year is not None:
        r["pre_loe_cumulative_gross"] = cum(0, excl_year)
        r["pre_loe_cumulative_net"] = cum(1, excl_year) if basis else None
    return r


def driver_state(d, drv, loe_applied):
    """None when the driver can be swept; otherwise (state, reason)."""
    if drv == "net_ratio" and d["net"] is None:
        return "GAP", "net price assumption not supplied"
    if drv == "loe_decline" and not loe_applied:
        if d["excl_end"] is not None:
            return "GAP", "exclusivity end date known but no sourced erosion parameters supplied (FC-LOE-DEFAULT-CURVE is [CHECK])"
        return "not applicable", "no exclusivity end date supplied, so no erosion is placed"
    if drv == "adherence" and d.get("adherence_missing"):
        return "GAP", "adherence not supplied; factor 1.0 used, so the driver cannot be swept"
    if drv == "patient_growth" and d["growth"] is None:
        return "GAP", "no sourced patient growth range; patient numbers held flat"
    if drv == "competitor_entry":
        if d["entries"] is None:
            return "GAP", "competitor entries not linked to the share path"
        if not d["entries"]:
            return "not applicable", "the team states no competitor enters: " + (d.get("entries_none_reason") or "")
    if drv == "price_events" and not d["events"] and d["de_amount"] is None:
        if d["country"] in ("US", "DE"):
            return "GAP", "no statutory or negotiated price event supplied (US: Medicare negotiation; DE: negotiated amount from month seven)"
        return "not applicable", "no price event supplied; no statutory price event is registered for this country [CHECK]"
    return None


def compute_country(d):
    res = {"country": d["country"], "currency": d["currency"]}
    if d["missing"] or d["uptake"] is None or d["list"] is None or d["patients"] is None:
        res["state"] = "GAP"
        res["missing"] = sorted(set(d["missing"]))
        res["consequence"] = "not computed: " + ", ".join(sorted(set(d["missing"]))) + " missing; the calculator never estimates a missing driver"
        return res
    res["state"] = "computed"
    excl_year = d["excl_end"].year if d["excl_end"] else None
    scen = {sc: series(d, sc) for sc in SC}
    summ = {sc: summarize(scen[sc], excl_year) for sc in SC}
    res["years"] = {sc: [{"year": y, "gross": round(v[0], 2), "net": (round(v[1], 2) if v[1] is not None else None), "loe_applied": v[2]} for y, v in sorted(scen[sc].items())] for sc in SC}
    res["launch_year"] = {"early": d["launch"]["high"], "mid": d["launch"]["mid"], "late": d["launch"]["low"]}
    res["peak_year"] = {sc: summ[sc]["peak_year"] for sc in SC}
    res["peak_gross_range"] = {sc: round(summ[sc]["peak_gross"], 2) for sc in SC}
    res["peak_net_range"] = {sc: (round(summ[sc]["peak_net"], 2) if summ[sc]["peak_net"] is not None else None) for sc in SC} if d["net"] is not None else {"state": "GAP"}
    res["cumulative_gross_range"] = {sc: round(summ[sc]["cumulative_gross"], 2) for sc in SC}
    res["cumulative_net_range"] = {sc: round(summ[sc]["cumulative_net"], 2) for sc in SC} if d["net"] is not None else {"state": "GAP"}
    if excl_year is not None:
        res["pre_loe_cumulative_gross"] = {sc: round(summ[sc]["pre_loe_cumulative_gross"], 2) for sc in SC}
        res["pre_loe_cumulative_net"] = {sc: round(summ[sc]["pre_loe_cumulative_net"], 2) for sc in SC} if d["net"] is not None else {"state": "GAP"}
        res["exclusivity_end_year"] = excl_year
    res["loe_applied"] = d["loe"] is not None and d["excl_end"] is not None
    if res["loe_applied"]:
        # the same ranges without erosion, shown next to the eroded ones so the reader sees what erosion removes (R-R25)
        un = {sc: summarize(series(d, sc, erosion=False), excl_year) for sc in SC}
        res["cumulative_gross_unadjusted"] = {sc: round(un[sc]["cumulative_gross"], 2) for sc in SC}
        res["cumulative_net_unadjusted"] = {sc: round(un[sc]["cumulative_net"], 2) for sc in SC} if d["net"] is not None else {"state": "GAP"}
        res["unadjusted_note"] = "cumulative revenue over the horizon with no erosion applied, for comparison only; the eroded figures are cumulative_gross_range and cumulative_net_range [R-R25, FC-LOE-RAMP]"
    if d["net"] is not None:
        res["net_price_set_by"] = d["net_set_by"]
        res["net_price_label"] = "net price: ASSUMPTION range set by the deal team (not a public figure)"
    if d["ira"]:
        res["us_ira"] = {**d["ira"], "note": "earliest year the statute allows a negotiated price to apply (VP-R-070 to VP-R-073); selection is not predicted and no price effect is applied unless the team supplies a US-IRA price event"}
    if d["entries"]:
        res["competitor_entries"] = [{"agent": e["agent"], "pipeline_ref": e["pipeline_ref"], "entry_year": e["year"], "share_loss": e["loss"], "source_ref": e["source_ref"]} for e in d["entries"]]
    # sensitivity: one driver at a time, low to high, others mid; metrics = peak-year revenue and horizon cumulative revenue (net when available, else gross)
    pk, cu = ("peak_net", "cumulative_net") if d["net"] is not None else ("peak_gross", "cumulative_gross")
    mid_s = summ["mid"]
    rows = []
    for drv in DRIVERS:
        st = driver_state(d, drv, res["loe_applied"])
        if st:
            rows.append({"driver": drv, "state": st[0], "reason": st[1]})
            continue
        sm = {lab: summarize(series(d, "mid", {drv: lab}), excl_year) for lab in ("low", "high")}
        rows.append({"driver": drv, "state": "computed", "basis": "net" if d["net"] is not None else "gross",
                     "peak_at_low_driver": round(sm["low"][pk], 2), "peak_at_mid": round(mid_s[pk], 2), "peak_at_high_driver": round(sm["high"][pk], 2),
                     "peak_swing": round(abs(sm["high"][pk] - sm["low"][pk]), 2),
                     "cumulative_at_low_driver": round(sm["low"][cu], 2), "cumulative_at_mid": round(mid_s[cu], 2), "cumulative_at_high_driver": round(sm["high"][cu], 2),
                     "cumulative_swing": round(abs(sm["high"][cu] - sm["low"][cu]), 2)})
    res["sensitivity"] = sorted(rows, key=lambda r: -r.get("cumulative_swing", -1))
    top = [r["driver"] for r in res["sensitivity"] if r["state"] == "computed"][:2]
    res["what_would_change_the_picture"] = {"top_drivers_by_cumulative_swing": top,
                                            "note": "the drivers whose low-to-high sweep moves cumulative revenue most, others at mid; ranking stability is read from this table"}
    if d["cross"]:
        cx = d["cross"]
        counted = cx.get("pack_state") == "Released" and bool(cx.get("peak_net_revenue"))
        res["market_access_cross_check"] = {"shown_side_by_side_not_merged": True, "pack_state": cx.get("pack_state"), "source_ref": cx.get("source_ref"),
                                            "peak_net_revenue": cx.get("peak_net_revenue"), "counted": counted,
                                            "note": ("counted: the pack state is Released and it carries records" if counted else
                                                     f"not counted: the pack state supplied is {cx.get('pack_state')!r} (this skill records the pack as {MA_PACK_STATE})")
                                                    + "; counts only when the Market Access pack is Released and carries records; never combined with the range above [R-R7, R-ENG8, FC-MA-CROSSCHECK]"}
    else:
        res["market_access_cross_check"] = {"shown_side_by_side_not_merged": True, "pack_state": MA_PACK_STATE, "source_ref": None,
                                            "peak_net_revenue": None, "counted": False,
                                            "note": "no Market Access pack output supplied for this country; the pack is recorded as " + MA_PACK_STATE
                                                    + ", so an output would not be counted until the pack is Released; the range above stands without it [R-R7, R-ENG8]"}
    return res


def path_flags(d, flags, gaps):
    """Share held flat after the last supplied year (FC-SHARE-HOLD) and horizon shorter than the erosion floor (FC-HORIZON-TEAM-SET)."""
    if d["uptake"] is None or "launch" not in d:
        return
    last = d["uptake"]["path"][-1]["year"]
    span = d["_horizon"] - (d["launch"]["mid"] - d["launch"]["high"])        # years from mid launch to the horizon end
    if span > last:
        if d["uptake"]["hold"]:
            flags.append(f"{d['country']}: share held at its year-{last} value after year {last}, as stated by {d['uptake']['hold']['set_by']} ({d['uptake']['hold']['reason']}) [FC-SHARE-HOLD]")
        else:
            flags.append(f"{d['country']}: share held flat from year {last + 1} to the horizon end (extrapolated, [CHECK] FC-UPTAKE-DEFAULT): the analogs cover years 1 to {last} only [FC-SHARE-HOLD]")
            gaps.append({"country": d["country"], "field": "uptake.path after year " + str(last), "consequence": f"the share path stops at year {last}; later years repeat the year-{last} share, which is an implicit plateau no source supports; supply the path to the horizon or state hold_after_last_year"})
    if d["excl_end"] is not None:
        end = d["launch"]["high"] + d["_horizon"] - 1
        floor = d["excl_end"].year + (int(-(-d["loe"]["ytf"] // 1)) if d["loe"] else 0)
        if end < floor:
            flags.append(f"{d['country']}: the horizon ends in {end}, before the exclusivity end or erosion floor year {floor}; cumulative revenue excludes the later years [FC-HORIZON-TEAM-SET]")


def eu_launch_flag(ds, flags):
    eu = [d for d in ds if d["country"] in ("DE", "FR", "IT", "ES") and "launch" in d]
    if len(eu) >= 2 and len({tuple(sorted(d["launch"].items())) for d in eu}) == 1:
        flags.append("launch years are identical for " + ", ".join(d["country"] for d in eu) + ": confirm each is that country's own reimbursed availability year, not the EU approval year (no source on country access delays is registered: [CHECK]); the supplied years are used as given and computed [R-R10, FC-COUNTRY-ONLY]")


def comparisons(inp, results):
    """Seller case or consensus shown side by side (FC-COMPARISON-SIDE-BY-SIDE); never merged; positioned against this skill's range."""
    out = []
    by = {r["country"]: r for r in results if r["state"] == "computed"}
    for i, cc in enumerate(inp.get("comparison_cases") or []):
        if not (cc.get("source_ref") and cc.get("date") and cc.get("label")):
            raise RuleError("E_COMPARISON", f"comparison_cases[{i}]: label, source_ref and date are required")
        pdate(cc["date"], f"comparison_cases[{i}].date")
        metric = cc.get("metric")
        if metric not in ("peak_gross", "peak_net"):
            raise RuleError("E_COMPARISON", f"comparison_cases[{i}].metric must be peak_gross or peak_net")
        r = by.get(cc.get("country"))
        if r and cc.get("currency") != r["currency"]:
            raise RuleError("E_COMPARISON", f"comparison_cases[{i}]: currency {cc.get('currency')} differs from {r['currency']}; nothing is converted")
        v = cc.get("value") or {}
        ref_v = v.get("mid", v.get("point"))
        if not isinstance(ref_v, (int, float)):
            raise RuleError("E_COMPARISON", f"comparison_cases[{i}].value needs low, mid and high, or point")
        row = {"label": cc["label"], "country": cc.get("country"), "metric": metric, "currency": cc.get("currency"), "value": v,
               "source_ref": cc["source_ref"], "date": cc["date"], "shown_side_by_side_not_merged": True,
               "value_as_supplied": (f"{cc.get('currency')} {v['point']:,} ({cc['label']}, point figure as supplied; not this skill's figure) [comparison_cases[{i}].value]"
                                     if "point" in v else
                                     f"{cc.get('currency')} {v.get('low'):,} to {v.get('high'):,}, mid {v.get('mid'):,} ({cc['label']}, as supplied; not this skill's figure) [comparison_cases[{i}].value]")}
        ours = (r or {}).get(metric + "_range") or {}
        if r is None or ours.get("state") == "GAP":
            row["position"] = "not compared: this skill's range for that country and metric is a GAP"
        else:
            row["position"] = "above this skill's high" if ref_v > ours["high"] else "below this skill's low" if ref_v < ours["low"] else "within this skill's low to high"
        row["context"] = "published forecasts have run high (VP-H-001, VP-H-010, VP-R-101); the difference is shown, not reconciled, and is a question for the named reviewer"
        out.append(row)
    return out


def totals(results, inputs, report_cur, fx):
    done = [r for r in results if r["state"] == "computed"]
    if not done:
        return {"state": "GAP", "consequence": "no country computed"}
    curs = {r["currency"] for r in done}
    if len(curs) > 1 and not report_cur:
        return {"state": "GAP", "consequence": "countries are in different currencies and no dated rate was supplied: no total across countries is computed (nothing is converted)"}
    rate = (lambda cur: 1.0) if len(curs) == 1 and not report_cur else (lambda cur: 1.0 if cur == report_cur else fx["rates"][cur])
    out = {"state": "computed", "currency": report_cur or next(iter(curs)), "fx": (fx if report_cur else None)}
    yrs = sorted({y["year"] for r in done for y in r["years"]["mid"]})
    out["years"] = {}
    for sc in SC:
        rows = []
        for y in yrs:
            gt = sum(rate(r["currency"]) * next((x["gross"] for x in r["years"][sc] if x["year"] == y), 0.0) for r in done)
            nets = [next((x["net"] for x in r["years"][sc] if x["year"] == y), 0.0) for r in done]
            nt = None if any(n is None for n in nets) else sum(rate(r["currency"]) * n for r, n in zip(done, nets))
            rows.append({"year": y, "gross": round(gt, 2), "net": (round(nt, 2) if nt is not None else None)})
        out["years"][sc] = rows
    out["peak_gross_range"] = {sc: max(x["gross"] for x in out["years"][sc]) for sc in SC}
    out["peak_net_range"] = {sc: max((x["net"] for x in out["years"][sc] if x["net"] is not None), default=None) for sc in SC} if all(x["net"] is not None for x in out["years"]["mid"]) else {"state": "GAP"}
    return out


def run(inp, rules_path=None):
    rules = Rules(rules_path)
    scan_forbidden(inp)
    if not (inp.get("asset") or {}).get("name"):
        raise RuleError("E_ASSET", "asset.name is required")
    ref = pdate(inp.get("reference_date"), "reference_date")
    ref_basis = "input"
    if ref is None:                                  # R-R23, R-ENG9: never invented, never carried from another request
        ref = pdate(inp.get("run_date"), "run_date")
        if ref is None:
            raise RuleError("E_DATE", "reference_date is not in the inputs: ask for it (R-R23); to proceed without it, pass run_date (the date of this run) and the header reads reference date [GAP]")
        ref_basis = "run date (reference date not supplied)"
    ref_text = inp["reference_date"] if ref_basis == "input" else f"[GAP] not supplied; run date {ref.isoformat()} used as the as-of date for the price-date check [R-R23, R-ENG9]"
    if inp.get("horizon_years") in (None, ""):
        raise RuleError("E_RANGE", "horizon_years is required: the deal team sets the horizon (rule FC-HORIZON-TEAM-SET); no default is used")
    hz = int(inp["horizon_years"])
    if not 1 <= hz <= 40:
        raise RuleError("E_RANGE", "horizon_years must be 1 to 40")
    report_cur, fx = inp.get("report_currency"), inp.get("fx")
    if report_cur:
        if report_cur not in CURRENCIES:
            raise RuleError("E_CURRENCY", f"report_currency {report_cur!r} is not one of USD, EUR, GBP")
        if not fx or not fx.get("date") or not fx.get("source") or not isinstance(fx.get("rates"), dict):
            raise RuleError("E_CURRENCY", "a currency conversion needs fx with a date, a source and the rates; none is assumed")
        if pdate(fx["date"], "fx.date") > ref:
            raise RuleError("E_CURRENCY", "fx.date is after the reference date")
    countries = inp.get("countries")
    if not isinstance(countries, list) or not countries:
        raise RuleError("E_MARKET", "countries: at least one of US, DE, FR, IT, ES, UK is required")
    if len({c.get("country") for c in countries}) != len(countries):
        raise RuleError("E_MARKET", "a country appears twice")
    flags, gaps = [], []
    ds = []
    for c in countries:
        d = country_inputs(c, ref, flags, gaps, rules, None)
        d["_horizon"] = hz
        path_flags(d, flags, gaps)
        ds.append(d)
    eu_launch_flag(ds, flags)
    for g in gaps:                                   # every gap carries the id of the rule that makes it a gap (R-R14)
        g.setdefault("rule", next((r for k, r in GAP_RULE if g["field"].startswith(k)), "R-R9"))
    if report_cur:
        for d in ds:
            if d["currency"] != report_cur and d["currency"] not in fx["rates"]:
                raise RuleError("E_CURRENCY", f"fx.rates has no rate for {d['currency']}")
    results = [compute_country(d) for d in ds]
    # a computed country needs launch year; a GAP in launch year is already caught via missing
    pos = inp.get("probability_of_success")
    out = {"asset": inp["asset"]["name"], "reference_date": ref_text, "reference_date_basis": ref_basis, "as_of_date": ref.isoformat(), "status": "UNSIGNED",
           "basis": "UNRISKED and UNDISCOUNTED ranges; list and net kept separate; country by country; ranges only, never a point",
           "adopted_forecast": "HUMAN ONLY", "recommended_forecast": None,
           "probability_of_success": ({**{k: pos[k] for k in SC}, "source_ref": pos.get("source_ref"), "applied": False,
                                       "note": "shown alongside for the reader; not applied to any revenue figure [R-R2, FC-NO-RISK-ADJUSTMENT]"} if pos else
                                      {"state": "GAP", "consequence": "no probability of success supplied from skill B; the ranges stay unrisked and the reader sees no probability beside them"}),
           "horizon_years": hz, "horizon_note": "set by the deal team [FC-HORIZON-TEAM-SET]; cumulative revenue covers this horizon only",
           "range_construction": "low = every driver at its low-revenue value at once (latest launch, earliest competitor entry, highest erosion); high = every driver at its high-revenue value at once. The ranges are corner combinations, not probability intervals [FC-RANGE-CORNERS].",
           "countries": results, "total": totals(results, ds, report_cur, fx),
           "comparison_cases": comparisons(inp, results),
           "gaps": gaps, "flags": flags, "checks": sorted({f for f in flags if f.startswith("[CHECK]")}),
           "context": "Forecasts of sales are known to run high: see VP-H-001 to VP-H-005 (one country's dossiers), VP-H-010 and VP-R-100 to VP-R-102 (sell-side consensus); no error band is applied."}
    out["flags"] = [f for f in flags if not f.startswith("[CHECK]")]
    return out


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    rp = None
    if "--rules" in argv:
        rp = argv[argv.index("--rules") + 1]
        args = [a for a in args if a != rp]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        inp = json.loads(Path(args[0]).read_text())
        res = run(inp, rp)
    except RuleError as ex:
        print(json.dumps({"ok": False, "error": ex.code, "message": ex.message}), file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError) as ex:
        print(f"E_FILE: {ex!r}", file=sys.stderr)
        return 2
    print(json.dumps(res, indent=2 if "--pretty" in argv else None, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
