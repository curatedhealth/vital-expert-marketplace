#!/usr/bin/env python3
"""Analog peak-sales range for skill H. Deterministic, offline.

Usage: analog_range.py input.json [--pretty] [--rules PATH]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

Method (no published standard exists for analog-based peak-sales ranges; this is a documented-practice method of this skill):
  - the person supplies, or sources with dates, analog launches: each analog states why it is comparable, its peak annual sales,
    currency, peak year, geography and a source with a date on or before the reference date;
  - the output is a RANGE from the included analogs: the lowest, the median and the highest, with n, and the range recomputed
    leaving each analog out; there is never a single point and never a forecast;
  - an analog with no peak year stays in the sales range but is left out of the year-dependent views; this is stated as a gap;
  - analogs must share one currency and one geography; nothing is converted or inflated;
  - fewer than three included analogs is a GAP and no range is shown;
  - an optional scaled view multiplies each analog's peak sales by (asset addressable population / analog population); it rests on an
    unvalidated assumption that sales scale linearly with population, is labelled so, and is never the headline;
  - a forecast-error band is applied only if its primary source is VERIFIED in references/rules/viability-rules.json.
    The error results of the cited study were behind a paywall and were not read, so the band is disabled and the script prints [CHECK].
Price, coverage and access are not modelled here; the output says the range is not adjusted for them.
No uplift, haircut, premium or multiplier is applied (rule H-R11); output texts carry rule and passage ids (rule H-R9).
"""
import datetime as dt
import json
import statistics
import sys
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["asset.name"]
HERE = Path(__file__).resolve().parent
DEFAULT_RULES = HERE.parent / "references" / "rules" / "viability-rules.json"
# ENGINEERING RULE ANALOG-MIN-3: fewer than three included analogs gives no range. Gap stated: no source sets this number; practitioner guidance on analog
#   selection gives criteria but no count (VP-H-030 to VP-H-032). It is a floor against a range drawn from one or two launches.
MIN_ANALOGS = 3
GEOS = ("US", "EU", "worldwide")


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


class Rules:
    def __init__(self, path):
        data = json.loads(Path(path).read_text())
        self.rules = {r["id"]: r for r in data["rules"]}
        self.messages = []

    def get(self, rid):
        r = self.rules.get(rid)
        if r is None or r.get("status") != "VERIFIED":
            msg = f"[CHECK] rule {rid} is disabled (status {r.get('status') if r else 'absent'}); not applied"
            if msg not in self.messages:
                self.messages.append(msg)
            return None
        return r


def parse_date(v, field):
    try:
        return dt.date.fromisoformat(str(v))
    except (TypeError, ValueError):
        raise InputError("E_DATE", f"{field}: {v!r} is not an ISO date (YYYY-MM-DD)")


def summarize(vals):
    vals = sorted(vals)
    return {"low": vals[0], "median": statistics.median(vals), "high": vals[-1], "n": len(vals)}


def run(inp, rules_path=None):
    rules = Rules(rules_path or DEFAULT_RULES)
    ref = parse_date(inp.get("reference_date"), "reference_date")
    if not (inp.get("asset") or {}).get("name"):
        raise InputError("E_ASSET", "asset.name is required")
    gaps, flags = [], []
    analogs = inp.get("analogs") or []
    included, excluded = [], []
    cur, geo = None, None
    for a in analogs:
        name = a.get("name")
        if not (a.get("similarity_basis") or "").strip():
            raise InputError("E_ANALOG", f"analog {name}: needs a stated basis for why it is comparable")
        s = a.get("source") or {}
        if not s.get("ref") or not s.get("date"):
            raise InputError("E_ANALOG", f"analog {name}: needs a source with a ref and a date")
        if parse_date(s["date"], f"analog {name} source.date") > ref:
            raise InputError("E_ANALOG", f"analog {name}: source dated after the reference date")
        if a.get("origin") not in ("supplied_by_person", "sourced"):
            raise InputError("E_ANALOG", f"analog {name}: origin must be supplied_by_person or sourced")
        if a.get("geography") not in GEOS:
            raise InputError("E_GEO", f"analog {name}: geography {a.get('geography')!r}; US, EU or worldwide only")
        try:
            peak = float(a["peak_annual_sales"])
        except (KeyError, TypeError, ValueError):
            raise InputError("E_ANALOG", f"analog {name}: peak_annual_sales must be a number")
        if peak < 0:
            raise InputError("E_ANALOG", f"analog {name}: peak_annual_sales is negative")
        py = a.get("peak_year")
        if py is None or (isinstance(py, str) and not py.strip()):
            py = None
        else:
            try:
                py = int(py)
            except (TypeError, ValueError):
                raise InputError("E_ANALOG", f"analog {name}: peak_year must be a year (YYYY) or left empty")
            if py > ref.year:
                raise InputError("E_ANALOG", f"analog {name}: peak_year after the reference date")
        if a.get("included", True) is False:
            if not (a.get("exclusion_reason") or "").strip():
                raise InputError("E_ANALOG", f"analog {name}: an excluded analog needs a written reason")
            excluded.append({"name": name, "reason": a["exclusion_reason"]})
            continue
        if cur is None:
            cur, geo = a.get("currency"), a["geography"]
        if a.get("currency") != cur:
            raise InputError("E_BASIS", f"analog {name}: currency {a.get('currency')!r} differs from {cur!r}; nothing is converted")
        if a["geography"] != geo:
            raise InputError("E_BASIS", f"analog {name}: geography {a['geography']!r} differs from {geo!r}; nothing is combined")
        included.append({**a, "peak_annual_sales": peak, "peak_year": py})
    out = {"asset": inp["asset"]["name"], "reference_date": ref.isoformat(), "status": "UNSIGNED", "currency": cur, "geography": geo,
           "excluded": excluded, "gaps": gaps, "flags": flags,
           "not_a_forecast": "This is a range drawn from the included analogs. It is not a forecast, not a point estimate and not a deal value. It is not adjusted for price, coverage or access."}
    if len(included) < MIN_ANALOGS:
        gaps.append({"field": "analogs", "consequence": f"fewer than {MIN_ANALOGS} included analogs ({len(included)}); no range is shown, and no peak-sales view can inform the decision "
                     f"[H-R1; ANALOG-MIN-3 is an ENGINEERING RULE of this skill: no published source sets the number {MIN_ANALOGS}]"})
        out["range"] = None
    else:
        out["range"] = summarize([a["peak_annual_sales"] for a in included])
        out["included"] = [{"name": a["name"], "peak_annual_sales": a["peak_annual_sales"], "peak_year": a["peak_year"]} for a in included]
        out["range"]["spread_high_over_low"] = round(out["range"]["high"] / out["range"]["low"], 2) if out["range"]["low"] > 0 else None
        out["leave_one_out"] = []
        for i, a in enumerate(included):
            rest = [x["peak_annual_sales"] for j, x in enumerate(included) if j != i]
            if len(rest) >= MIN_ANALOGS:
                r = summarize(rest)
                out["leave_one_out"].append({"without": a["name"], "low": r["low"], "median": r["median"], "high": r["high"]})
            else:
                out["leave_one_out"].append({"without": a["name"], "note": f"fewer than {MIN_ANALOGS} analogs would remain; no range or median is computed from them "
                                                                          f"[H-R1; ANALOG-MIN-3, ENGINEERING RULE, no published source]"})
        # A missing peak year is a stated gap, never a crash: the analog stays in the sales range (its peak sales are sourced),
        # but it is left out of every year-dependent view (peak-year span, year-spread check) and the reason is written down.
        no_year = [a["name"] for a in included if a["peak_year"] is None]
        years = [a["peak_year"] for a in included if a["peak_year"] is not None]
        for n in no_year:
            gaps.append({"field": f"analog {n} peak_year",
                         "consequence": "no peak year is stated; this analog is kept in the sales range but left out of the peak-year span and the year-spread check"})
        if years:
            out["peak_years"] = {"min": min(years), "max": max(years), "n": len(years), "excluded_for_missing_peak_year": no_year}
        else:
            out["peak_years"] = None
        lim = inp.get("max_year_spread")
        if lim is not None and years and max(years) - min(years) > int(lim):
            flags.append(f"peak years span {max(years) - min(years)} years, over the buyer's limit of {lim} [input: max_year_spread]; amounts are nominal and unadjusted [H-R2]")
        if lim is not None and no_year:
            flags.append(f"the year-spread check covers {len(years)} of {len(included)} included analogs; {len(no_year)} have no peak year: " + ", ".join(no_year))
        # Rule H-R17: amounts stay nominal in the source currency; the time basis is a [GAP] until the decision owner chooses an index,
        # an exchange rate and a rate date as inputs (gate H-GOV8). Stated on every range so a request to restate amounts finds it.
        out["time_basis"] = {
            "state": "nominal, as sourced; not converted, inflated or deflated [H-R2, H-R17]",
            "gap": "[GAP] time basis: no price index, exchange rate or rate date is an input or a registered source [H-R17]",
            "blocks": "any restatement of the analog amounts in another year's money or another currency, and any range combined across currencies [H-R17]",
            "question": "Decision owner: if amounts in one year's money or one currency are wanted, which official price index, exchange rate and rate date do you choose, recorded as an input with its source [H-R17, H-GOV8]? Until then amounts stay nominal.",
            "who_decides": "decision owner [H-GOV8]",
            "peak_years": (f"{min(years)} to {max(years)}" if years else "[GAP] no peak years supplied")}
        # ENGINEERING RULE SCALED-VIEW-LINEAR: the optional scaled view multiplies each analog's peak sales by (asset population / analog
        #   population). Gap stated: no source on file validates linear scaling with population; it is labelled so and is never the headline.
        pop = inp.get("asset_addressable_population")
        if inp.get("scaled_view") and pop:
            scaled, skipped = [], []
            for a in included:
                ap = a.get("eligible_population")
                if ap and float(ap) > 0:
                    scaled.append(a["peak_annual_sales"] * float(pop) / float(ap))
                else:
                    skipped.append(a["name"])
            if len(scaled) >= MIN_ANALOGS:
                out["scaled_view"] = {**summarize(scaled), "skipped_for_missing_population": skipped,
                                      "warning": "ENGINEERING ASSUMPTION, not validated: sales are assumed to scale linearly with the addressable population. Shown for comparison only; never the headline."}
            else:
                gaps.append({"field": "analog populations", "consequence": "the scaled view needs a sourced eligible population for at least three analogs; it is not shown [SCALED-VIEW-LINEAR, ANALOG-MIN-3; each an engineering rule with no published source]"})
    band = rules.get("CHA-ERROR-BAND")
    if inp.get("apply_forecast_error_band") and band is None:
        flags.append("a forecast-error band was requested; its source is not verified, so none is applied")
    if rules.get("MKT-OVERESTIMATE-CONTEXT"):
        out["context_note"] = ("Context only: in one published analysis, 54 of 260 drugs ('outliers') had consensus forecasts more than 160% higher than actual revenues "
                               "and were excluded from subsequent analyses [VP-H-010]. The passage does not say the forecasts were pre-launch or of peak sales, so neither is claimed. No band is applied [H-R3].")
    if rules.get("KOSSMEIER-CONTEXT"):
        out["forecast_error_context"] = ("Context only, not a band: in one study of 102 forecasts in Austrian reimbursement applications (2005 to 2014) the median overestimation was 33%, "
                                         "the forecast was more than 100% too high or more than 50% too low for 55.9% of products, and the error was larger in saturated markets (median ratio 2.15). "
                                         "Accuracy did not show systematic change over the decade and was not discernibly influenced by reimbursement status, the degree of therapeutic benefit or the therapeutic area [VP-H-001 to VP-H-005]. "
                                         "The source is one country's reimbursement dossiers; no error band is applied to this asset or to another market without a stated assumption [H-R3].")
        out["product_adjustment_note"] = ("No uplift, haircut, premium or multiplier is applied to the range [H-R11]. In the Austrian dossier study, forecast accuracy was not discernibly influenced "
                                          "by the degree of therapeutic benefit or the therapeutic area [VP-H-005; one country, 102 drugs], so the registered evidence gives no basis for adjusting "
                                          "the range for a product feature such as first in class; a request for one is a question for the decision owner. The passage is about the accuracy of sales "
                                          "forecasts only; it says nothing about price, reimbursement level, coverage or uptake, which come from C-RV and the Market Access pack [H-R6, H-R12].")
    if rules.get("BRODER-CONTEXT"):
        out["forecast_error_context_us"] = ("Context only, not a band: in one peer-reviewed study of 25 pre-launch estimates of the US budget impact of new drugs "
                                            "(a small, non-random sample; funded by a manufacturer), for every $5.5 of predicted cost there was $1 of actual sales, "
                                            "and formal, documented methods were no more accurate than informal sources [VP-H-060 to VP-H-064]. The study measured budget-impact estimates, not peak-sales forecasts [VP-H-060, VP-H-061]. "
                                            "No error band is applied to this asset [H-R3].")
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
