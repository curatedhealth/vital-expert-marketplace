#!/usr/bin/env python3
"""Market-register arithmetic and checks for skill G. Deterministic, offline.

Usage: market_check.py input.json [--pretty] [--rules PATH]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

What it computes (no sales, no price, no coverage, no probability):
  - addressable patients per market = population figure x each sourced share (low, central, high where supplied);
    every factor must carry a source, a year and a geography equal to the market's geography;
  - an orphan-threshold flag from the statutory definitions (US: less than 200,000 persons; EU: not more than 5 in 10,000);
    the flag is arithmetic on the supplied prevalence, never a designation;
  - pipeline entries: every entry needs a dated source on or before the reference date; registry-only entries are flagged;
  - differentiation claims: counted as supported only if they point to an evidence-register (A) or mechanism-register (F) row
    and rest on a head-to-head or indirect comparison; sponsor statements and cross-trial comparisons are not counted.
A rule applies only if its status in references/rules/market-rules.json is VERIFIED; otherwise the
script prints a [CHECK] message and does not apply it. A population or share figure from another geography makes that market a GAP
(code E_GEO, with the consequence) and the run continues with the other markets; a population, share or denominator figure with no
source, year or geography does the same (codes E_SOURCE, E_YEAR, E_GEO recorded as GAPs, matching intake.md); exit 1 is kept for
malformed input only (bad dates, a year after the reference date, a share outside 0 to 1, an unknown market or unit).
Funnel factors: each share may name its kind (diagnosed, treated, eligible_by_label, line_of_therapy, biomarker, other); the kinds not
supplied are listed per market so the reader sees which narrowing steps the addressable figure does not include. Pricing, reimbursement and access inputs come from the
Market Access pack and are never computed here: they are shown as a GAP with the consequence stated.

Round 2 rules (ids in SKILL.md; every message carries its rule or passage id):
  - a figure whose source is the marker [CHECK] (or a [CHECK]/[GAP] value) never feeds the arithmetic: the market is a GAP
    (code E_CHECK) and the message says what is blocked [G-R9];
  - a share given only as low and high has no central value: the central scenario is not computed and no midpoint is taken [G-R10];
  - flags quote the figure of the passage they rest on (16.2%, VP-G-050; 31%, VP-G-052) and the full clause (VP-G-011 spatial
    variation; VP-G-013 systematic review) [G-R12];
  - the GATHER / COMP reporting items (uncertainty, limitations, sensitivity) are questions asked by analogy, never a pass/fail
    test, because no published market-sizing standard exists [G-R6];
  - differentiation: a result against placebo shows the TPP attribute and is not differentiation; an indirect comparison counts only
    when anchored (VP-G-070, VP-G-071), and a MAIC or STC only when its effect modifiers are reported (VP-G-072, VP-G-073) [G-R2].

Round 2b (script gaps closed; same rule ids):
  - a rate (per_100000 or per_10000) without a sourced denominator makes that market a GAP (code E_UNIT) and the run continues with
    the other markets, as intake.md item 4 states; an unknown unit is still malformed input (exit 1) [G-R1];
  - a denominator whose geography is not the market's own is a GAP (E_GEO), never a proxy (for example an EU total used for one
    country) [G-R1];
  - a source given as one object with a ref is accepted like a one-item list;
  - a pipeline entry whose expected timing is marked [CHECK] or [GAP], or that has no timing but another field marked [CHECK] or
    [GAP] (for example a start date), records the timing as a GAP and says the marked value is not used to compute, bound or
    describe any date or window [G-R9];
  - every flag carries a rule id, a passage id or an input field [G-R8].

Round 3 (ids for engineering rules and governance gates in SKILL.md):
  - every age and limit message carries [G-ENG4] and its input field (max_figure_age_years, pipeline_max_age_days);
  - the reporting questions are asked for every population figure supplied, also one set aside as another geography [G-R6];
  - other_figures on a market: each is listed under conflicting_sources when it is over the buyer's age limit [G-ENG4], its
    case definition does not match the TPP population (case_definition_matches_tpp false) [G-R13] or its geography is not the
    market's [G-R1]; otherwise it is a candidate for the case-definition gate [G-GOV1]; a conflicting source never feeds anything;
  - a country market (DE, FR, IT, ES, UK) counted in persons with a sourced denominator of the same geography also shows its rate
    per 10,000, for comparison only; no orphan threshold is applied to one country [G-ENG6];
  - pipeline rows carry the status as read (input field status) [G-R3];
  - differentiation totals add not_counted_placebo (results against placebo, listed as TPP attributes shown) [G-R2];
  - a missing reference date is a [GAP]; it is never taken from the run date (E_DATE, exit 1) [G-ENG9].
"""
import datetime as dt
import json
import sys
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["reference_date", "asset.name"]
HERE = Path(__file__).resolve().parent
DEFAULT_RULES = HERE.parent / "references" / "rules" / "market-rules.json"
MARKETS = {"US": "United States", "EU": "European Union", "DE": "Germany", "FR": "France", "IT": "Italy", "ES": "Spain", "UK": "United Kingdom"}
COUNTRIES = ("US", "DE", "FR", "IT", "ES", "UK")      # the six markets the revenue skill reads country by country (added 7 November 2026)
BASIS_KINDS = ("evidence_register", "mechanism_register", "sponsor_statement", "publication")
COMPARISONS = ("head_to_head", "indirect", "cross_trial", "none")
PRICE_KEYS = ("price", "launch_price", "net_price", "reimbursement", "coverage", "formulary", "access_share", "listing_date", "peak_sales", "revenue")
PACK = "vital-pharma-market-access"
FUNNEL_KINDS = ("diagnosed", "treated", "eligible_by_label", "line_of_therapy", "biomarker", "other")
RATE_UNITS = {"per_100000": 100000.0, "per_10000": 10000.0}   # unit conversion only; no rule is applied


class GeographyGap(Exception):
    """A figure from another geography: the market becomes a GAP; the run continues (G4-10)."""
    def __init__(self, field, found, want):
        super().__init__(field)
        self.field, self.found, self.want = field, found, want


class FieldGap(Exception):
    """A population, share or denominator figure without its source, year or geography: the market becomes a GAP with the
    consequence stated and the run continues with the other markets (intake.md: a figure not given is a [GAP], never an estimate)."""
    def __init__(self, code, field, missing):
        super().__init__(field)
        self.code, self.field, self.missing = code, field, missing


class CheckValue(Exception):
    """A figure marked [CHECK] or [GAP]: it never feeds the arithmetic (G-R9); the market is a GAP and the run continues."""
    def __init__(self, field):
        super().__init__(field)
        self.field = field


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def parse_date(v, field):
    if field == "reference_date" and v in (None, ""):
        raise InputError("E_DATE", "reference_date is a [GAP]: it comes from intake item 1 and is never invented or taken from the run date; "
                                   "the source-date and age checks are not computed until it is supplied [G-ENG9]")
    try:
        return dt.date.fromisoformat(str(v))
    except (TypeError, ValueError):
        raise InputError("E_DATE", f"{field}: {v!r} is not an ISO date (YYYY-MM-DD)")


class Rules:
    def __init__(self, path):
        data = json.loads(Path(path).read_text())
        self.rules = {r["id"]: r for r in data["rules"]}
        self.messages = []

    def get(self, rid):
        r = self.rules.get(rid)
        if r is None or r.get("status") not in ("VERIFIED", "CORRECTED", "VERIFIED-REOPENED"):
            msg = f"[CHECK] rule {rid} is disabled (status {r.get('status') if r else 'absent'}); not applied"
            if msg not in self.messages:
                self.messages.append(msg)
            return None
        return r


def _val(f, which):
    """Value of a figure or share for one scenario. A range without a central value has no central scenario (None):
    no midpoint is taken (G-R10)."""
    if isinstance(f, dict):
        if which in f:
            return float(f[which])
        if "central" in f:
            return float(f["central"])
        return None
    return float(f)


def _is_marked(v):
    return isinstance(v, str) and ("[CHECK]" in v or "[GAP]" in v)


def _marked_deep(v):
    if isinstance(v, dict):
        return any(_marked_deep(x) for x in v.values())
    if isinstance(v, list):
        return any(_marked_deep(x) for x in v)
    return _is_marked(v)


def _need_source(x, label):
    s = x.get("source")
    if s == "[CHECK]" or _is_marked(x.get("figure")) or _is_marked(x.get("fraction")) or _is_marked(x.get("population")):
        raise CheckValue(label)
    if isinstance(s, dict) and s.get("ref"):
        s = [s]                      # one source object is accepted like a one-item list
    if not s or not (isinstance(s, list) and all(isinstance(e, dict) and e.get("ref") for e in s)):
        raise FieldGap("E_SOURCE", label, "source (or the marker [CHECK])")
    if x.get("year") in (None, ""):
        raise FieldGap("E_YEAR", label, "year of the figure")
    if not x.get("geography"):
        raise FieldGap("E_GEO", label, "geography of the figure")


def population(m, ref, rules, gaps, flags, reporting_q=None):
    if reporting_q is None:
        reporting_q = []
    market, geo = m["market"], MARKETS[m["market"]]
    pop = m.get("population")
    if not pop:
        gaps.append({"market": market, "field": "population", "consequence": "no addressable population can be computed for this market"})
        return None
    _need_source(pop, f"{market} population")
    # Population-figure reporting checks (EMA COMP points to consider on prevalence, used by analogy for market sizing, VP-G-010 to VP-G-013; GATHER, VP-G-001 to VP-G-003).
    # The field names are the plugin's; the questions come from the sources.
    pm = rules.get("PREVALENCE-REPORTING")
    set_aside = pop.get("geography") != geo
    if pm:
        if pop.get("measure") not in ("complete_prevalence", "partial_prevalence", "incidence", "other"):
            gaps.append({"market": market, "field": "population.measure", "consequence": "whether the figure is complete prevalence, partial prevalence or incidence is not stated; the COMP points to consider separate them (VP-G-010)"})
        if pop.get("extrapolated") is True and not (pop.get("extrapolation_justification") or "").strip():
            flags.append(f"{market}: the figure is extrapolated from another region or year without a stated justification; the COMP points to consider say extrapolation assumptions have to be made and justified, and that spatial variations may affect prevalence and should be considered and accounted for (VP-G-011, by analogy [G-R6])")
        if pop.get("source_kind") == "textbook":
            flags.append(f"{market}: the figure rests on a textbook or monograph statement, which the COMP points to consider call insufficient; they add that a systematic review of available literature is often sufficient for a reliable prevalence estimate (VP-G-013, by analogy [G-R6])")
        asks = []
        if not pop.get("uncertainty_interval"):
            asks.append("a quantitative measure of uncertainty, such as an uncertainty interval, for this figure (GATHER item 16, VP-G-002)")
        if not (pop.get("limitations") or "").strip():
            asks.append("a discussion of the limitations of the estimate, including modelling assumptions and data limitations (GATHER item 18, VP-G-003)")
        if not pop.get("sensitivity_analysis"):
            asks.append("a sensitivity analysis varying the most critical assumptions (COMP 4.4, VP-G-012)")
        if asks:
            reporting_q.append({"market": market, "ask_for": asks,
                                "note": "reporting items asked by analogy; no published market-sizing standard exists [G-R6], so these are questions for the source owner and the reviewer, not a pass/fail test"
                                        + ("; asked for the figure as supplied, which is set aside for this market as another geography [G-R1]" if set_aside else "")})
    if pop["geography"] != geo:
        raise GeographyGap(f"{market} population", pop["geography"], geo)
    max_age = m.get("max_figure_age_years")
    factors = [("population", pop)]
    shares = m.get("shares") or []
    for s in shares:
        _need_source(s, f"{market} share {s.get('name')}")
        if s["geography"] != geo:
            raise GeographyGap(f"{market} share {s.get('name')}", s["geography"], geo)
        if s.get("kind") is not None and s["kind"] not in FUNNEL_KINDS:
            raise InputError("E_SHARE", f"{market} share {s.get('name')}: kind {s['kind']!r} is not one of {', '.join(FUNNEL_KINDS)}")
        f = s["fraction"]
        if isinstance(f, dict) and not ("low" in f and "high" in f) and "central" not in f:
            raise InputError("E_SHARE", f"{market} share {s.get('name')}: a range needs low and high, or a central value")
        for w in ("low", "central", "high"):
            v = _val(f, w) if isinstance(f, dict) else float(f)
            if v is None:
                continue
            if not 0.0 <= v <= 1.0:
                raise InputError("E_SHARE", f"{market} share {s.get('name')}: {v} is outside 0 to 1")
        factors.append((s["name"], s))
    ages = {}
    for name, x in factors:
        y = int(x["year"])
        if y > ref.year:
            raise InputError("E_YEAR", f"{market} {name}: year {y} is after the reference date")
        ages[name] = ref.year - y
        if max_age is not None and ref.year - y > int(max_age):
            flags.append(f"{market} {name}: figure from {y} is {ref.year - y} years old, over the buyer's limit of {max_age} years [G-ENG4; input field max_figure_age_years]")
    unit = pop.get("unit", "persons")
    denom = m.get("denominator")
    if unit != "persons" and unit not in RATE_UNITS:
        raise InputError("E_UNIT", f"{market}: unit {unit!r} is not persons, {' or '.join(RATE_UNITS)}")
    if unit in RATE_UNITS:
        if not denom:
            # intake.md item 4: a missing denominator is a [GAP], not a stop; the other markets continue [G-R1]
            raise FieldGap("E_UNIT", f"{market} population", f"sourced {geo} denominator population (the figure is a rate {unit.replace('_', ' ')}; "
                           f"no total population is assumed and no other geography's total is used)")
        _need_source(denom, f"{market} denominator")
        if denom["geography"] != geo:
            raise GeographyGap(f"{market} denominator", denom["geography"], geo)
    def persons(which):
        v = _val(pop["figure"], which)
        if v is None:
            return None
        if unit in RATE_UNITS:
            return v * float(denom["population"]) / RATE_UNITS[unit]
        return v
    out = {"basis": pop.get("basis"), "figure_year": pop["year"], "geography": geo, "age_years": ages, "scenarios": {}}
    no_central = []
    for which in ("low", "central", "high"):
        n = persons(which)
        for s in shares:
            f = s["fraction"]
            v = _val(f, which) if isinstance(f, dict) else float(f)
            if v is None:
                no_central.append(s["name"])
                n = None
            if n is not None:
                n *= v
        out["scenarios"][which] = None if n is None else round(n)
    if out["scenarios"]["central"] is None:
        names = sorted(set(no_central)) or ["population"]
        gaps.append({"market": market, "field": "central scenario", "code": "NO_CENTRAL",
                     "consequence": f"the source gives a range without a central value for {', '.join(names)}: the central addressable figure is not computed and no midpoint is taken; low and high stand [G-R10]"})
    out["factors"] = ["population"] + [s["name"] for s in shares]
    kinds = {s.get("kind") for s in shares if s.get("kind")}
    if kinds:
        out["funnel_factors_not_supplied"] = [k for k in FUNNEL_KINDS[:-1] if k not in kinds]
    if not shares:
        gaps.append({"market": market, "field": "shares", "consequence": "diagnosed and treated shares are not supplied; the figure is the prevalent or incident population, not the addressable one"})
    # orphan-threshold flag (arithmetic, never a designation)
    if market == "US":
        r = rules.get("ORPHAN-US-200K")
        if r and pop.get("basis") == "prevalence" and persons("central") is None:
            out["orphan_threshold"] = {"state": "not computed", "note": "the prevalence has no central value; no midpoint is taken [G-R10]"}
        elif r and pop.get("basis") == "prevalence":
            p = persons("central")
            out["orphan_threshold"] = {"rule": "ORPHAN-US-200K", "persons": round(p), "below_200000": p < 200000, "note": "arithmetic on the supplied prevalence; designation is the regulator's act (ORPHAN-US-200K, VP-G-020)"}
    elif market == "EU":
        r = rules.get("ORPHAN-EU-5PER10K")
        if r and pop.get("basis") == "prevalence":
            if denom and persons("central") is None:
                out["orphan_threshold"] = {"state": "not computed", "note": "the prevalence has no central value; no midpoint is taken [G-R10]"}
            elif not denom:
                gaps.append({"market": market, "field": "denominator", "consequence": "the EU orphan criterion (not more than 5 in 10,000) cannot be checked without a sourced total population"})
            elif (_need_source(denom, f"{market} denominator") or denom["geography"]) != geo:
                gaps.append({"market": market, "field": "denominator", "code": "E_GEO",
                             "consequence": f"the denominator is for {denom['geography']}, not {geo}: the EU orphan criterion is not checked; a total from another geography is not a proxy [G-R1]"})
            else:
                per10k = persons("central") / float(denom["population"]) * 10000.0
                out["orphan_threshold"] = {"rule": "ORPHAN-EU-5PER10K", "per_10000": round(per10k, 2), "not_more_than_5": per10k <= 5.0, "note": "arithmetic on the supplied prevalence; designation is the regulator's act (ORPHAN-EU-5PER10K, VP-G-021)"}
    elif pop.get("basis") == "prevalence":
        out["orphan_threshold"] = {"state": "not computed", "note": "the statutory orphan definitions apply to the US and to the EU as a whole; no single-country check is made (ORPHAN-US-200K, ORPHAN-EU-5PER10K)"}
    if market in ("DE", "FR", "IT", "ES", "UK") and unit == "persons" and denom:
        try:
            _need_source(denom, f"{market} denominator")
            if denom["geography"] != geo:
                raise GeographyGap(f"{market} denominator", denom["geography"], geo)
            rate = {w: (None if persons(w) is None else round(persons(w) / float(denom["population"]) * 10000.0, 3)) for w in ("low", "central", "high")}
            out["rate_per_10000"] = {"rule": "G-ENG6", "values": rate, "denominator_year": denom["year"],
                                     "note": "count / sourced denominator x 10,000, for comparison only; no orphan threshold is applied to one country (ORPHAN-US-200K, ORPHAN-EU-5PER10K) [G-ENG6]"}
        except (FieldGap, GeographyGap, CheckValue) as ex:
            gaps.append({"market": market, "field": "rate per 10,000",
                         "consequence": f"the denominator cannot be used ({type(ex).__name__}): the rate per 10,000 is not computed; the count of persons stands [G-ENG6, G-R1]"})
    return out


def other_figures(m, ref, conflicts):
    """Further population figures supplied for one market: each is a conflicting source (not used, never a candidate) when it is
    over the buyer's age limit [G-ENG4], off the TPP case definition [G-R13] or from another geography [G-R1]; otherwise a
    candidate for the case-definition gate [G-GOV1]. Nothing here feeds the arithmetic [G-R9]."""
    market, geo = m["market"], MARKETS[m["market"]]
    max_age = m.get("max_figure_age_years")
    for f in m.get("other_figures") or []:
        reasons = []
        y = f.get("year")
        if max_age is not None and y not in (None, "") and ref.year - int(y) > int(max_age):
            reasons.append(f"{int(y)} is {ref.year - int(y)} years before the reference date, over the buyer's limit of {max_age} years [G-ENG4; input field max_figure_age_years]")
        if f.get("case_definition_matches_tpp") is False:
            reasons.append(f"case definition {f.get('case_definition') or '(as supplied)'} differs from the population the TPP claims; not used as the TPP population [G-R13]")
        if f.get("geography") and f["geography"] != geo:
            reasons.append(f"geography {f['geography']} is not {geo}: not a proxy [G-R1]")
        if y in (None, "") or not f.get("source"):
            reasons.append("no year or source: not used [G-R1]")
        row = {"market": market, "figure": f.get("figure"), "year": y, "source": f.get("source")}
        if reasons:
            row.update({"state": "conflicting source, not used", "reasons": reasons,
                        "note": "not averaged, substituted or offered as a candidate; not a driver of what would change the picture [G-R13, G-R9]"})
        else:
            row.update({"state": "candidate", "note": "meets the age limit and the TPP case definition as supplied; the named reviewer chooses the population count [G-GOV1]"})
        conflicts.append(row)


def pipeline(inp, ref, rules, gaps):
    rows = []
    ctx = rules.get("REG-STATUS-CONTEXT")
    max_age = inp.get("pipeline_max_age_days")
    for p in inp.get("pipeline", []) or []:
        src = p.get("source") or {}
        if not src.get("ref") or not src.get("date"):
            raise InputError("E_PIPELINE", f"pipeline entry {p.get('agent')}: needs a source with a ref and a date")
        d = parse_date(src["date"], f"pipeline {p.get('agent')} source.date")
        if d > ref:
            raise InputError("E_PIPELINE", f"pipeline entry {p.get('agent')}: source dated {d}, after the reference date")
        timing = p.get("expected_timing")
        marked = sorted(k for k, v in p.items() if k != "expected_timing" and _marked_deep(v))
        timing_marked = _marked_deep(timing)
        row = {"agent": p.get("agent"), "phase": p.get("phase"), "status": p.get("status") or "[GAP] status not supplied [G-R3]",
               "expected_timing": None if timing_marked else timing, "timing_basis": p.get("timing_basis"),
               "source_age_days": (ref - d).days, "flags": []}
        if max_age is not None:
            row["source_age_note"] = f"{(ref - d).days} days; limit {max_age} days [G-ENG4; input field pipeline_max_age_days]"
        if p.get("timing_basis") == "company_statement":
            row["flags"].append(f"timing basis: dated company statement of {src['date']}; this skill accepts it as a timing basis and labels it so; it is not the regulatory record [G-R3]")
        if p.get("timing_basis") == "registry" or p.get("registry_only"):
            if ctx:
                row["flags"].append("registry-only entry: in a random sample of registered phase 2 to 4 trials, 125 (31%) had an incorrect recruitment status or a delay of more than one year in updating it; registry recruitment status is often outdated or wrong (REG-STATUS-CONTEXT, VP-G-052); confirm with a company or regulator source [G-R3]")
            if rules.get("REG-CROSSCHECK") and int(p.get("registries_checked") or 0) < 2:
                row["flags"].append("status read from fewer than two registries: completion status was discrepant between ClinicalTrials.gov and the EU register for 16.2% of dual-registered trials (VP-G-050); completion status on registries is commonly inaccurate (VP-G-051); cross-check the other registry (REG-CROSSCHECK) [G-R3]")
        if rules.get("REG-CROSSCHECK") and p.get("registries_disagree"):
            row["flags"].append("the registries read disagree on this entry's status: neither status is stated as fact; in one study 16.2% of trials registered on both ClinicalTrials.gov and the EU register were discrepant on completion status (VP-G-050), and completion status on registries is commonly inaccurate (VP-G-051); confirm with a company or regulator source (REG-CROSSCHECK) [G-R3]")
        if max_age is not None and (ref - d).days > int(max_age):
            row["flags"].append(f"source is {(ref - d).days} days old, over the buyer's limit of {max_age} days [G-ENG4; input field pipeline_max_age_days]")
        if timing_marked or (not timing and marked):
            what = "the expected timing" if timing_marked else ", ".join(marked)
            gaps.append({"field": f"pipeline {p.get('agent')} expected timing", "code": "E_CHECK",
                         "consequence": f"{what} is marked [CHECK] or [GAP]: it is not used to compute, bound or describe any date or window, so no "
                                        f"timing is derived; this competitor's launch timing cannot be placed against the asset's until a dated source states it [G-R9]"})
        elif not timing:
            gaps.append({"field": f"pipeline {p.get('agent')} expected timing", "consequence": "this competitor's launch timing cannot be placed against the asset's [G-R3]"})
        rows.append(row)
    if not rows:
        gaps.append({"field": "pipeline", "consequence": "competing pipeline is not on record; competitive timing cannot be judged"})
    return rows


def differentiation(inp):
    out = {"claims": [], "supported": 0, "not_counted": 0, "not_counted_placebo": 0, "tpp_attributes_shown": [],
           "counts_note": "only claims put forward are counted; not_counted includes not_counted_placebo, the results against placebo listed as TPP attributes shown [G-R2]"}
    for c in inp.get("differentiation", []) or []:
        comp = c.get("comparison_type")
        if comp not in COMPARISONS:
            raise InputError("E_COMPARISON", f"claim {c.get('claim')!r}: comparison_type {comp!r}")
        basis = c.get("basis") or []
        for b in basis:
            if b.get("kind") not in BASIS_KINDS:
                raise InputError("E_BASIS", f"claim {c.get('claim')!r}: basis kind {b.get('kind')!r}")
        reg = [b for b in basis if b["kind"] in ("evidence_register", "mechanism_register") and b.get("ref")]
        if not reg:
            state, why = "not counted", "no row of the clinical evidence register (A) or the mechanism register (F) supports it; a sponsor statement or publication alone is not enough [G-R2]"
        elif comp == "cross_trial":
            state, why = "not counted", "rests on a cross-trial comparison; trials run under different conditions cannot be compared directly (FDA 2006 statement, adverse-reaction rates; ISPOR ITC VP-G-080/081/082: naïve arm-vs-arm / broken randomization; NICE DSU TSD 18 VP-G-070/071: unanchored population adjustment only when no connected network — do not count raw cross-trial differentiation) [G-R2]"
        elif comp == "none":
            state, why = "not counted", "no comparison is stated [G-R2]"
        elif c.get("comparator_kind") == "placebo":
            state, why = "not counted", "the comparison is against placebo: it shows the TPP attribute, not an advantage over a competitor or the standard of care; listed under tpp_attributes_shown [G-R2]"
            out["tpp_attributes_shown"].append({"claim": c.get("claim"), "tpp_attribute": c.get("tpp_attribute"), "basis": [b["ref"] for b in reg]})
        elif comp == "indirect" and (c.get("anchored") is False or str(c.get("adjustment") or "").lower() == "unanchored"):
            state, why = "not counted", "an unanchored indirect comparison: where connected evidence with a common comparator exists only anchored forms may be used, and unanchored methods should not be used when anchored methods can be applied (NICE DSU TSD 18, VP-G-070, VP-G-071) [G-R2]"
        elif comp == "indirect" and str(c.get("adjustment") or "").lower() in ("maic", "stc") and (c.get("anchored") is not True or c.get("effect_modifiers_reported") is not True):
            state, why = "not counted", "an anchored population-adjusted comparison (MAIC or STC) must bring evidence that the adjustment is likely to reduce bias (VP-G-073), and all effect modifiers should be adjusted for (VP-G-072); the effect modifiers and their imbalance are not reported [G-R2]"
        else:
            state, why = "supported", f"points to {', '.join(b['ref'] for b in reg)} on a {comp} comparison [G-R2]"
            if comp == "indirect" and c.get("anchored") is None:
                why += "; anchoring is not stated: the reviewer confirms the comparison runs through a common comparator (VP-G-070)"
            if comp == "head_to_head" and c.get("comparator_kind") not in ("active", "standard_of_care"):
                why += "; the comparator kind is not stated: the reviewer confirms it is an active comparator, not placebo"
        out["claims"].append({"claim": c.get("claim"), "tpp_attribute": c.get("tpp_attribute"), "state": state, "reason": why})
        out["supported" if state == "supported" else "not_counted"] += 1
        if state == "not counted" and c.get("comparator_kind") == "placebo" and reg and comp not in ("cross_trial", "none"):
            out["not_counted_placebo"] += 1
    return out


def country_patients(inp, markets, gaps):
    """Addressable patients per country for the revenue skill: low, mid, high with source, year and geography.
    Emitted only when the input asks for countries (country_scope) or holds a country market; a country without a sourced figure is a GAP."""
    asked = [c for c in (inp.get("country_scope") or []) if c in COUNTRIES]
    present = [m.get("market") for m in inp.get("markets", []) or [] if m.get("market") in COUNTRIES]
    if not asked and not [c for c in present if c != "US"]:
        return None            # a US-only (or US and EU) input keeps its earlier output unchanged
    out = {}
    for c in [c for c in COUNTRIES if c in asked or c in present]:
        res = markets.get(c)
        if res is None or res.get("state") == "GAP":
            gaps.append({"market": c, "field": "country_patients", "consequence": f"no sourced addressable patients for {MARKETS[c]}: the revenue skill cannot compute this country and records it as a GAP"})
            out[c] = {"state": "GAP", "consequence": f"no sourced figure for {MARKETS[c]}; a figure from another geography is not a proxy"}
            continue
        sc = res["scenarios"]
        out[c] = {"state": "supplied", "geography": res["geography"], "figure_year": res["figure_year"], "factors": res["factors"],
                  "patients": {"low": sc["low"], "mid": sc["central"], "high": sc["high"]}, "unit": "persons",
                  "note": "low / central / high of the market register, read by the revenue skill as low / mid / high"}
    return out


def run(inp, rules_path=None):
    rules = Rules(rules_path or DEFAULT_RULES)
    ref = parse_date(inp.get("reference_date"), "reference_date")
    for k in PRICE_KEYS:
        if k in inp or any(k in (m or {}) for m in inp.get("markets", []) or []):
            raise InputError("E_PRICING", f"{k!r}: price, coverage, access and sales inputs come from the Market Access pack and are never held here")
    if not (inp.get("asset") or {}).get("name"):
        raise InputError("E_ASSET", "asset.name is required")
    gaps, flags, reporting_q, conflicts = [], [], [], []
    markets = {}
    for m in inp.get("markets", []) or []:
        if m.get("market") not in MARKETS:
            raise InputError("E_MARKET", f"market {m.get('market')!r} is a [GAP]; this skill covers US, EU, DE, FR, IT, ES and UK [G-R7]")
        try:
            other_figures(m, ref, conflicts)
            markets[m["market"]] = population(m, ref, rules, gaps, flags, reporting_q)
        except CheckValue as cv:
            msg = (f"{cv.field} is marked [CHECK] or [GAP]: it is not used to compute, bound or describe any figure; the addressable "
                   f"population of this market is blocked until the value is confirmed with its source, year and geography [G-R9]")
            markets[m["market"]] = {"state": "GAP", "code": "E_CHECK", "consequence": msg}
            gaps.append({"market": m["market"], "field": cv.field, "code": "E_CHECK", "consequence": msg})
        except GeographyGap as gg:
            msg = (f"the figure is for {gg.found}, not {gg.want}: a figure from another geography is a GAP, not a proxy [G-R1]; prevalence may "
                   f"vary by place, and the COMP points to consider say spatial variations should be considered and any extrapolation justified "
                   f"(VP-G-011, by analogy [G-R6]); no addressable population is computed for this market; supply a {gg.want} figure with source and year")
            markets[m["market"]] = {"state": "GAP", "code": "E_GEO", "consequence": msg}
            gaps.append({"market": m["market"], "field": gg.field, "code": "E_GEO", "consequence": msg})
        except FieldGap as fg:
            msg = (f"{fg.field} has no {fg.missing}: the figure cannot be used and is not estimated; no addressable population is "
                   f"computed for this market; supply the {fg.missing} with the figure [G-R1]; the other markets continue [G-ENG2]")
            markets[m["market"]] = {"state": "GAP", "code": fg.code, "consequence": msg}
            gaps.append({"market": m["market"], "field": fg.field, "code": fg.code, "consequence": msg})
    if not markets:
        gaps.append({"field": "markets", "consequence": "no market in scope has a population figure"})
    cp = country_patients(inp, markets, gaps)
    ctx = rules.get("MKT-OVERESTIMATE-CONTEXT")
    out = {"asset": inp["asset"]["name"], "reference_date": ref.isoformat(), "status": "UNSIGNED", "markets": markets, "pipeline": pipeline(inp, ref, rules, gaps),
           "differentiation": differentiation(inp), "flags": flags, "gaps": gaps,
           "access_inputs": {"state": "GAP", "consequence": f"price, coverage and access assumptions come from the Market Access pack ({PACK}); pack state supplied: {inp.get('market_access_pack_state') or 'none supplied'}. Until that pack is Released they are not used and the viability skill cannot adjust for them."},
           "no_sales_figure": "This register states no peak-sales, revenue, price or access figure [G-R4]. Route: determine-commercial-viability builds a peak-sales range from analogs and reads the revenue register of forecast-revenue-and-price-ranges for price and revenue; price, coverage and access come from the Market Access pack.",
           "scope": "markets covered: US, EU, DE, FR, IT, ES and UK; another market is a [GAP] [G-R7]",
           "reporting_questions": reporting_q,
           "conflicting_sources": conflicts,
           "standard_note": "No published standard exists for market sizing or competitive positioning; the arithmetic and checks are engineering rules of this skill, and the reporting expectations (GATHER, EMA COMP) are applied by analogy as questions, not as a pass/fail test [G-R6]."}
    if ctx:
        out["context_note"] = "Context only: in one published analysis of consensus forecasts available in the year pre-launch, forecasts for 54 of 260 drugs were more than 160% above actual revenues (VP-G-060, VP-G-061); consensus forecasts for drugs outside the large companies tended to be systematically overestimated, particularly in the peri-launch years (VP-G-062). No band is applied to any figure here."
    if cp is not None:
        out["country_patients"] = cp
    out["checks"] = rules.messages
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
        out = run(json.loads(Path(args[0]).read_text()), rp)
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
