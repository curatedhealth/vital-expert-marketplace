#!/usr/bin/env python3
"""Cash runway, dilution arithmetic and Section 382 ownership flag for skill E. Deterministic, offline.

Usage: runway.py input.json [--pretty] [--rules PATH]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

Rules (references/rules/finance-rules.json). A rule computes only if its status is VERIFIED-REOPENED;
otherwise the script prints a [CHECK] message and does not apply it.
Date conventions the sources do not fix are CONVENTION: calendar months counted from the period end,
events dated inside a month are applied at that month's end, the cash-out point inside a month is linear.
Nothing here is an accounting, quality-of-earnings, net-debt or tax opinion (all HUMAN ONLY).

Inputs added 9 November 2026 (all optional; absent inputs become GAPs, never zeros):
  reporting_framework   "US" (default: SEC filer, Item 303 and AS 2415 horizons) or "IFRS" (IAS 1.26 horizon, FIN-IAS1-12M)
  filing_date           ISO date the statements were filed or issued (issuance_date is read if filing_date is absent); the
                        script prints the months from that date to each cash-out date as CONVENTION arithmetic, with no flag
  debt[].minimum_liquidity_covenant   cash a lender requires the company to hold; the largest one is deducted from liquid
                        cash (ENGINEERING RULE); debt[].covenant_status "compliant" | "breach" | "waived" | "not supplied"
  dilution.overhang     {options_warrants_rights, convertible_shares, source}: added to the outstanding shares as arithmetic

Inputs added in round 2 (rule ids are SKILL.md E-R ids):
  scenarios[].multiplier_source   where a burn_multiplier other than 1.0 comes from (the person's request at intake, an input field or
                        a cited rule). Without it the row is computed but runway.open_items names the missing source [E-R13]; the register
                        validator rejects the row (E_SENSITIVITY), so an invented step never reaches the register.
Outputs added in round 2:
  scenarios[].horizon_position / months_vs_12_month_horizon   the runway against the 12-month horizon, naming the short-term versus
                        long-term split of Item 303(b)(1) (VP-E-001) for an SEC filer or the IAS 1.26 twelve months for an IFRS reporter [E-R17]
  runway.undated_items  items without a date: left out of every scenario, never placed at an assumed date; the amount and its
                        equivalent in months of the stated burn (amount / monthly burn, no date used) are printed [E-R12]
  runway.open_items     scenarios whose sensitivity step has no stated source [E-R13]
  a burn GAP names what is blocked: runway months, cash-out date, horizon flags and the 12-month comparison [E-R3]
  dilution.overhang     overhang_total_shares and overhang_pct_of_outstanding beside the fully diluted figures [E-R20]
Round 2b:
  tax.jurisdiction      optional text (for example "US" or an EU member state). The US Section 382 and Section 172 flags are printed only
                        when US federal tax law is the stated jurisdiction: tax.jurisdiction "US", or no jurisdiction with
                        reporting_framework "US". Any other jurisdiction, or an IFRS reporter without tax.jurisdiction "US", gets no US flag:
                        a [GAP] names the jurisdiction question and the EU member-state loss rules that have no registered source [E-R7].
  investor mode         the three scenarios must differ in definition (burn_multiplier, include_contingent_outflows,
                        include_expected_inflows); a row repeating another row's definition under a new name is not counted [E-R23]
Round 3 (ids are SKILL.md E-R, E-ENG and E-GOV ids; outputs cite the id, never this file's name):
  burn.chosen_by_buyer  false when the buyer has not chosen a basis: the runway is a [GAP] and nothing is computed on any candidate
                        (burn.candidates are echoed with basis, monthly figure and source only) [E-R25]
  convention strings    carry their ids: [E-ENG1] month convention, [E-ENG2] filing-date months, [E-ENG4] covenant cash,
                        [E-ENG7] restricted cash; a runway beyond the ceiling prints ">60" with runway_ceiling_rule E-ENG3
"""
import calendar
import datetime as dt
import json
import sys
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["period_end"]
HERE = Path(__file__).resolve().parent
DEFAULT_RULES = HERE.parent / "references" / "rules" / "finance-rules.json"
INPUT_SCHEMA = HERE.parent / "templates" / "runway-input.schema.json"
# ENGINEERING RULE: MAX_MONTHS is the search ceiling [E-ENG3] of the month-by-month runway loop; a runway beyond it prints ">60". No source sets a ceiling; the reason is
#   that a runway of more than five years is not decision-relevant against a 12-month filing horizon (VP-E-001) and an unbounded loop would not stop. Gap stated.
MAX_MONTHS = 60
BURN_BASES = {"operating_cash_flow_trailing", "company_guidance", "management_budget", "analyst_assumption"}
FRAMEWORKS = ("US", "IFRS")
COVENANT_STATES = ("compliant", "breach", "waived", "not supplied")


def schema_errors(doc, schema, path="$"):
    """Minimal JSON Schema subset (type, required, properties, items, enum, const, minLength, minItems). No network, no library."""
    out = []
    types = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None), "number": (int, float), "integer": int}
    t = schema.get("type")
    if t:
        tt = t if isinstance(t, list) else [t]
        if not any(isinstance(doc, types[x]) and not (x in ("number", "integer") and isinstance(doc, bool)) for x in tt):
            return [f"{path}: expected {t}"]
    if "const" in schema and doc != schema["const"]:
        out.append(f"{path}: must be {schema['const']!r}")
    if "enum" in schema and doc not in schema["enum"]:
        out.append(f"{path}: must be one of {schema['enum']}")
    if isinstance(doc, str) and len(doc) < schema.get("minLength", 0):
        out.append(f"{path}: too short")
    if isinstance(doc, dict):
        for k in schema.get("required", []):
            if k not in doc:
                out.append(f"{path}: missing {k}")
        for k, sub in (schema.get("properties") or {}).items():
            if k in doc:
                out += schema_errors(doc[k], sub, f"{path}.{k}")
    if isinstance(doc, list):
        if len(doc) < schema.get("minItems", 0):
            out.append(f"{path}: needs at least {schema['minItems']} items")
        if "items" in schema:
            for i, v in enumerate(doc):
                out += schema_errors(v, schema["items"], f"{path}[{i}]")
    return out


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def parse_date(v, field):
    if v in (None, ""):
        return None
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        raise InputError("E_DATE", f"{field}: {v!r} is not an ISO date (YYYY-MM-DD)")


def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


class Rules:
    def __init__(self, path):
        data = json.loads(Path(path).read_text())
        self.rules = {r["id"]: r for r in data["rules"]}
        self.messages = []

    def get(self, rid):
        r = self.rules.get(rid)
        if r is None or r.get("status") != "VERIFIED-REOPENED":
            msg = f"[CHECK] rule {rid} is disabled (status {r.get('status') if r else 'absent'}); not applied"
            if msg not in self.messages:
                self.messages.append(msg)
            return None
        return r


def burn_gap_blocked(framework):
    """E-R3: what a missing burn blocks, named by rule id. Text only; no figure."""
    flags = "FIN-IAS1-12M" if framework == "IFRS" else "FIN-HORIZON-12M and FIN-AUDITOR-1Y"
    horizon = ("the twelve months from the end of the reporting period (IAS 1.26, VP-E-091)" if framework == "IFRS"
               else "the 12-month short-term horizon of Item 303(b)(1) (VP-E-001)")
    return (f"Blocked: the runway in months, the cash-out date, the months from the filing date and the horizon flags ({flags}) cannot be produced, "
            f"and the runway cannot be compared with {horizon}. Request: a sourced monthly burn or operating cash flow with its basis.")


def _events(inp, key, sink, period_end, include_flag, undated=None, monthly=None):
    out = []
    for e in inp.get(key, []) or []:
        d = parse_date(e.get("date"), f"{key}.{e.get('name')}.date")
        if d is None:
            # E-R12: a [GAP] date is never placed at an assumed date, not even as a labeled bound. The item is left out of every scenario;
            #   the amount and its equivalent in months of the stated burn are arithmetic on supplied figures (no date is used).
            amt = e.get("amount")
            eq = round(float(amt) / monthly, 2) if amt not in (None, "") and monthly else None
            if undated is not None:
                undated.append({"name": e.get("name"), "kind": key[:-1], "amount": float(amt) if amt not in (None, "") else None, "status": e.get("status"),
                                "months_of_stated_burn": eq, "rule": "E-R12",
                                "note": "date is a [GAP]: left out of every scenario; no cash-out date with this item can be computed until the date is supplied; "
                                        "months_of_stated_burn is amount / monthly burn, arithmetic without a date, not a runway"})
            sink.append({"field": f"{key}.{e.get('name')}.date", "rule": "E-R12",
                         "consequence": ("this item is left out of every scenario; the runway shown may be overstated and the cash-out date with this item is blocked until its date is supplied"
                                         if key != "inflows" else "this item is left out of every scenario; the cash-out date with this item is blocked until its date is supplied")})
            continue
        if d <= period_end:
            raise InputError("E_DATE", f"{key}.{e.get('name')}: dated {d} on or before the period end {period_end}; it is already in the balance")
        out.append({"name": e.get("name"), "date": d, "amount": float(e["amount"]), "status": e.get("status")})
    return out


def runway(inp, rules):
    gaps, flags = [], []
    period_end = parse_date(inp.get("period_end"), "period_end")
    if period_end is None:
        raise InputError("E_DATE", "period_end is required")
    framework = inp.get("reporting_framework", "US")
    if framework not in FRAMEWORKS:
        raise InputError("E_FRAMEWORK", f"reporting_framework must be one of {FRAMEWORKS}")
    cash = inp.get("cash") or {}
    # E-ENG9: a [GAP] or a figure the input itself calls unsourced does not enter the runway. A number the input supplies is that number.
    def _blocked_figure(v):
        if not isinstance(v, str):
            return False
        t = v.strip().lower()
        return t in {"", "[gap]", "gap", "unsourced", "no source", "none", "not sourced"} or "[gap]" in t or "unsourced" in t
    for key in ("cash_and_equivalents", "marketable_securities", "restricted", "source"):
        if _blocked_figure(cash.get(key)):
            raise InputError("E_UNSOURCED", f"cash.{key} is [GAP] or unsourced and cannot enter the runway [E-ENG9]")
    liquid = float(cash.get("cash_and_equivalents", 0)) + float(cash.get("marketable_securities", 0))
    restricted = float(cash.get("restricted", 0))
    # ENGINEERING RULE: cash a lender requires the company to hold under a minimum-liquidity covenant cannot fund operations without a
    #   breach, so the largest supplied covenant amount is deducted from liquid cash. No source prescribes this deduction; covenant
    #   breaches and waivers are disclosed under Regulation S-X Rule 4-08(c) (VP-E-100). Gap stated: no standard for the deduction.
    covenant_hold, cov_flags = 0.0, []
    debts = inp.get("debt", []) or []
    for dbt in debts:
        mlc = dbt.get("minimum_liquidity_covenant")
        if mlc not in (None, ""):
            covenant_hold = max(covenant_hold, float(mlc))
        st = dbt.get("covenant_status")
        if st is None:
            gaps.append({"field": f"debt.{dbt.get('name')}.covenant_status", "consequence": "covenant terms not supplied: a minimum-cash covenant or an existing breach would shorten the runway shown"})
        elif st not in COVENANT_STATES:
            raise InputError("E_COVENANT", f"debt.{dbt.get('name')}.covenant_status must be one of {COVENANT_STATES}")
        elif st == "not supplied":
            gaps.append({"field": f"debt.{dbt.get('name')}.covenant_status", "consequence": "covenant terms not supplied: a minimum-cash covenant or an existing breach would shorten the runway shown"})
        elif st in ("breach", "waived"):
            cov_flags.append(dbt.get("name"))
    liquid_before_covenant = liquid
    liquid = liquid - covenant_hold
    burn = inp.get("burn") or {}
    basis, monthly = burn.get("basis"), burn.get("monthly_burn")
    if burn.get("chosen_by_buyer") is False:
        # E-R25: a candidate basis the buyer has not chosen feeds nothing; it is listed for the accountant's choice [E-GOV2] without arithmetic.
        cands = [{k: c.get(k) for k in ("basis", "monthly_burn", "source")} for c in (burn.get("candidates") or []) if isinstance(c, dict)]
        if basis and monthly not in (None, ""):
            cands.append({"basis": basis, "monthly_burn": monthly, "source": burn.get("basis_source")})
        gaps.append({"field": "burn", "rule": "E-R25", "consequence": "the buyer has not chosen a burn basis (intake item 4): no runway is computed on any candidate basis "
                     "and no break-even burn is derived; the accountant chooses the basis [E-GOV2]. " + burn_gap_blocked(framework)})
        return {"period_end": period_end.isoformat(), "reporting_framework": framework, "liquid_cash": liquid, "restricted_cash_excluded": restricted, "covenant_cash_excluded": covenant_hold,
                "burn_candidates_not_chosen": cands, "scenarios": [], "undated_items": [], "open_items": [], "gaps": gaps, "flags": flags}
    if basis not in BURN_BASES or not burn.get("basis_source") or monthly in (None, "") or float(monthly) <= 0:
        gaps.append({"field": "burn", "rule": "E-R3", "consequence": "no runway can be computed: a burn needs a basis (one of " + ", ".join(sorted(BURN_BASES)) + "), a source and a positive monthly figure. "
                     + burn_gap_blocked(framework)})
        return {"period_end": period_end.isoformat(), "reporting_framework": framework, "liquid_cash": liquid, "restricted_cash_excluded": restricted, "covenant_cash_excluded": covenant_hold,
                "scenarios": [], "undated_items": [], "open_items": [], "gaps": gaps, "flags": flags}
    monthly = float(monthly)
    undated = []
    outs = _events(inp, "outflows", gaps, period_end, None, undated, monthly)
    for dbt in debts:
        d = parse_date(dbt.get("due"), f"debt.{dbt.get('name')}.due")
        if d is None:
            gaps.append({"field": f"debt.{dbt.get('name')}.due", "consequence": "maturity unknown; debt repayment is left out of the runway"})
        elif d > period_end:
            outs.append({"name": f"debt: {dbt.get('name')}", "date": d, "amount": float(dbt["amount"]), "status": "scheduled"})
    ins = _events(inp, "inflows", gaps, period_end, None, undated, monthly)
    if framework == "US":
        h12 = rules.get("FIN-HORIZON-12M")
        a1y = rules.get("FIN-AUDITOR-1Y")
        ias = None
    else:
        h12 = a1y = None
        ias = rules.get("FIN-IAS1-12M")
    rules.get("FIN-ASC205-40-ISSUE")  # disabled: message only
    filed = parse_date(inp.get("filing_date") or inp.get("issuance_date"), "filing_date")
    if filed is not None and filed < period_end:
        raise InputError("E_DATE", f"filing_date {filed} is before the period end {period_end}")
    if filed is None:
        gaps.append({"field": "filing_date", "consequence": "months of runway remaining from the filing date cannot be shown; a runway of 12 to about 15 months from the period end may still end inside one year of the filing"})
    cov_rule = rules.get("FIN-COVENANT-DEFAULT")
    if cov_flags and cov_rule:
        flags.append({"rule": "FIN-COVENANT-DEFAULT", "message": f"debt items {cov_flags} are marked in breach or waived: Regulation S-X Rule 4-08(c) requires the facts and amounts in the notes (and the waiver period); read the note and ask the accountant and counsel whether acceleration is possible"})
    scen = inp.get("scenarios") or [{"name": "base", "burn_multiplier": 1.0}]
    res, open_items = [], []
    for sc in scen:
        mult = float(sc.get("burn_multiplier", 1.0))
        msrc = (sc.get("multiplier_source") or "").strip()
        if mult != 1.0 and (not msrc or msrc.upper() in ("[CHECK]", "[GAP]", "CHECK", "GAP", "ANALYST", "ANALYST ASSUMPTION")):
            # E-R13: a sensitivity step comes from the person's request at intake, an input field or a cited rule. The script cannot tell who
            #   chose a step, so it computes the row and names the missing source as an open item; the register validator rejects a row whose
            #   multiplier_source is absent or not a source (E_SENSITIVITY), so a step the agent chose never reaches the register.
            open_items.append({"scenario": sc.get("name"), "burn_multiplier": mult, "rule": "E-R13",
                               "message": "multiplier_source not stated: record where the step comes from (the person's request at intake, an input field or a cited rule); "
                                          "a step chosen by the agent is not a register row and is listed as an open item instead"})
        inc_c = bool(sc.get("include_contingent_outflows"))
        inc_e = bool(sc.get("include_expected_inflows"))
        sched = [o for o in outs if o["status"] == "scheduled" or (inc_c and o["status"] == "contingent")]
        recv = [i for i in ins if i["status"] == "closed" or (inc_e and i["status"] == "expected")]
        bal, months_ran, cash_out, rm = liquid, None, None, None
        for m in range(1, MAX_MONTHS + 1):
            prev, bound = add_months(period_end, m - 1), add_months(period_end, m)
            o = sum(x["amount"] for x in sched if prev < x["date"] <= bound)
            i = sum(x["amount"] for x in recv if prev < x["date"] <= bound)
            net = monthly * mult + o - i
            after = bal - net
            if after <= 0:
                f = bal / net if net > 0 else 1.0
                rm = (m - 1) + f
                cash_out = prev + dt.timedelta(days=round(f * (bound - prev).days))
                break
            bal = after
        row = {"name": sc.get("name"), "burn_multiplier": mult, "includes_contingent_outflows": inc_c, "includes_expected_inflows": inc_e,
               "runway_months": round(rm, 2) if rm is not None else f">{MAX_MONTHS}", "cash_out_date": cash_out.isoformat() if cash_out else None,
               "convention": "CONVENTION [E-ENG1]: calendar months from the period end; events applied at month end; linear inside the cash-out month", "convention_rule": "E-ENG1", "flags": []}
        if rm is None:
            row["runway_ceiling_rule"] = "E-ENG3"
        if msrc:
            row["multiplier_source"] = msrc
        row.update(horizon_position(rm, framework))
        if filed is not None and cash_out is not None:
            row["months_from_filing_date_to_cash_out"] = round((cash_out - filed).days / (365.25 / 12), 2)
            row["filing_date_convention"] = "CONVENTION [E-ENG2]: days from the filing date to the cash-out date divided by 30.4375 (365.25 / 12); arithmetic only, no flag (the ASC 205-40 issuance look-ahead stays disabled [E-R4])"
            row["filing_date_convention_rule"] = "E-ENG2"
        short = rm is not None and rm < 12.0
        if short and ias:
            row["flags"].append({"rule": "FIN-IAS1-12M", "message": "cash is exhausted inside the twelve months from the end of the reporting period that IAS 1.26 sets as the minimum look-ahead; read the filed going-concern and material-uncertainty disclosure (IAS 1.25)"})
        if short and h12:
            row["flags"].append({"rule": "FIN-HORIZON-12M", "message": "cash is exhausted inside the next 12 months from the period end (the short-term horizon of Item 303(b)(1)); the filing must discuss the course of action"})
        if short and a1y:
            row["flags"].append({"rule": "FIN-AUDITOR-1Y", "message": "cash is exhausted inside one year beyond the financial-statement date, the period an auditor evaluates for going-concern doubt (AS 2415.02); read the filed going-concern language"})
        res.append(row)
    if restricted:
        flags.append(f"restricted cash of {restricted:g} is excluded from liquid cash [E-ENG7]")
    if covenant_hold:
        flags.append(f"minimum-liquidity covenant cash of {covenant_hold:g} is excluded from liquid cash [E-ENG4]")
    return {"period_end": period_end.isoformat(), "reporting_framework": framework, "liquid_cash_before_covenant": liquid_before_covenant, "liquid_cash": liquid,
            "restricted_cash_excluded": restricted, "covenant_cash_excluded": covenant_hold, "burn_basis": basis, "monthly_burn": monthly,
            "filing_date": filed.isoformat() if filed else None, "scenarios": res, "undated_items": undated, "open_items": open_items, "gaps": gaps, "flags": flags}


def horizon_position(rm, framework):
    """E-R17: the runway against the 12-month horizon, naming the split the passage sets. Arithmetic only; no viability view."""
    if framework == "IFRS":
        if rm is None:
            return {"horizon_position": "beyond the twelve months from the end of the reporting period (IAS 1.26, VP-E-091; FIN-IAS1-12M)", "months_vs_12_month_horizon": f">{MAX_MONTHS - 12}"}
        inside = rm < 12.0
        return {"horizon_position": ("inside" if inside else "beyond") + " the twelve months from the end of the reporting period (IAS 1.26, VP-E-091; FIN-IAS1-12M)",
                "months_vs_12_month_horizon": round(rm - 12.0, 2)}
    if rm is None:
        return {"horizon_position": "long-term: beyond the next 12 months from the period end (Item 303(b)(1) short-term versus long-term split, VP-E-001; FIN-HORIZON-12M)",
                "months_vs_12_month_horizon": f">{MAX_MONTHS - 12}"}
    if rm < 12.0:
        pos = "short-term: cash runs out inside the next 12 months from the period end (Item 303(b)(1) short-term versus long-term split, VP-E-001; FIN-HORIZON-12M)"
    else:
        pos = "long-term: cash lasts beyond the next 12 months from the period end, into the long-term period of the Item 303(b)(1) short-term versus long-term split (VP-E-001; FIN-HORIZON-12M)"
    return {"horizon_position": pos, "months_vs_12_month_horizon": round(rm - 12.0, 2)}


def dilution(inp):
    d = inp.get("dilution")
    if not d:
        return None
    out, retained = [], 1.0
    outstanding = float(d["shares_outstanding_start"])
    raised = 0.0
    for r in d.get("rounds", []):
        new = float(r["shares_issued"])
        pct = new / (outstanding + new)
        retained *= 1 - pct
        outstanding += new
        row = {"name": r.get("name"), "date": r.get("date"), "shares_issued": new, "dilution_pct": round(pct * 100, 2),
               "shares_outstanding_after": outstanding, "start_holders_retained_pct": round(retained * 100, 2)}
        if r.get("price_per_share") is not None:
            row["gross_proceeds"] = round(new * float(r["price_per_share"]), 2)
            raised += row["gross_proceeds"]
        out.append(row)
    res = {"rounds": out, "total_gross_proceeds_priced_rounds": round(raised, 2), "note": "arithmetic on the supplied share counts; no accounting rule applied"}
    ov = d.get("overhang")
    if not ov:
        res["gaps"] = [{"field": "dilution.overhang", "consequence": "options, warrants, rights and convertibles not supplied: dilution of the starting holders is understated (Item 201(d) column (a) gives the plan count)"}]
        return res
    if not ov.get("source"):
        raise InputError("E_SOURCE", "dilution.overhang needs a source (for example the Item 201(d) table and the equity notes)")
    extra = float(ov.get("options_warrants_rights", 0)) + float(ov.get("convertible_shares", 0))
    fd = outstanding + extra
    res["overhang"] = {"options_warrants_rights": float(ov.get("options_warrants_rights", 0)), "convertible_shares": float(ov.get("convertible_shares", 0)),
                       "overhang_total_shares": extra, "shares_outstanding": outstanding,
                       "overhang_pct_of_outstanding": round(extra / outstanding * 100, 2) if outstanding else None,
                       "fully_diluted_shares": fd, "overhang_pct_of_fully_diluted": round(extra / fd * 100, 2) if fd else None,
                       "start_holders_retained_pct_fully_diluted": round(retained * outstanding / fd * 100, 2) if fd else None,
                       "rule": "FIN-OVERHANG-ITEM201D", "source": ov.get("source"),
                       "note": "every listed instrument counted as if exercised or converted (ENGINEERING RULE); no treasury stock method (ASC 260 not opened: [CHECK]); whether out-of-the-money instruments count is the accountant's call"}
    return res


US_NAMES = ("US", "USA", "UNITED STATES", "U.S.")


def tax_flag(inp, rules):
    t = inp.get("tax")
    if t is None:
        return None
    out = {"specialist": "HUMAN ONLY", "flags": [], "gaps": []}
    jur = t.get("jurisdiction")
    us_tax = (isinstance(jur, str) and jur.strip().upper() in US_NAMES) or (jur in (None, "") and inp.get("reporting_framework", "US") == "US")
    if not us_tax:
        # E-R7: Section 382 and Section 172 are US federal tax law; an IFRS reporter's losses are not shown to be US losses by the input, and EU
        #   member-state loss-forfeiture rules have no registered source. No US flag is printed and no total is shown.
        out["gaps"].append({"field": "tax.jurisdiction", "rule": "E-R7",
                            "consequence": ("the input does not state that US federal tax law governs these losses (reporting framework "
                                            f"{inp.get('reporting_framework', 'US')}, tax.jurisdiction {jur or 'not given'}): the Section 382 ownership flag "
                                            "(TAX-382-OWNERSHIP-50PT) and the Section 172 80 percent flag (TAX-172-NOL-80PCT) are not printed; EU member-state "
                                            "loss-forfeiture rules are a [GAP] until a source is registered [E-R7]")})
        if t.get("net_operating_losses_present") is None:
            out["gaps"].append({"field": "tax.net_operating_losses_present", "consequence": "loss carryforwards cannot be flagged for specialist review"})
        out["specialist_question"] = ("Which jurisdiction's rules govern the supplied tax losses, and does any change-of-ownership or loss-forfeiture rule "
                                      "of that jurisdiction apply with this deal? [E-R7]")
        return out
    if t.get("net_operating_losses_present") is None:
        out["gaps"].append({"field": "tax.net_operating_losses_present", "consequence": "loss carryforwards cannot be flagged for specialist review"})
        return out
    if not t["net_operating_losses_present"]:
        out["flags"].append("no loss carryforward reported on the supplied input; the specialist confirms against the returns")
        return out
    r_own, r_test = rules.get("TAX-382-OWNERSHIP-50PT"), rules.get("TAX-382-TESTING-3Y")
    hist, txn = t.get("ownership_shift_points_3y"), t.get("transaction_shift_points")
    if hist is None:
        out["gaps"].append({"field": "tax.ownership_shift_points_3y", "consequence": "whether an ownership change has already occurred in the testing period cannot be flagged"})
    if r_own and r_test:
        if hist is None or txn is None:
            out["flags"].append({"rule": "TAX-382-OWNERSHIP-50PT", "message": "cannot tell: one of the ownership-shift inputs is missing, so no total is shown; a tax specialist decides"})
        else:
            total = float(hist) + float(txn)
            if total > 50.0:
                out["flags"].append({"rule": "TAX-382-OWNERSHIP-50PT", "message": f"supplied shifts total {total:g} percentage points inside the 3-year testing period, more than 50: Section 382 may limit the use of pre-change losses; a tax specialist decides"})
            else:
                out["flags"].append({"rule": "TAX-382-OWNERSHIP-50PT", "message": f"supplied shifts total {total:g} points, not more than 50; the specialist still confirms the 5-percent-shareholder aggregation and the testing period"})
        if txn is None:
            out["gaps"].append({"field": "tax.transaction_shift_points", "consequence": "the effect of the proposed transaction on the ownership test is not flagged"})
    if rules.get("TAX-172-NOL-80PCT"):
        out["flags"].append({"rule": "TAX-172-NOL-80PCT", "message": "for a taxable year beginning after December 31, 2020, the deduction for net operating losses arising in taxable years beginning after December 31, 2017 is limited to 80 percent of taxable income computed without that deduction (26 U.S.C. 172(a)(2)(B), VP-E-026, VP-E-024); a tax specialist confirms which losses and years"})
    out["rate_source"] = "The long-term tax-exempt rate used in the section 382 limitation is published monthly by the IRS in a Revenue Ruling (for example Rev. Rul. 2019-04, Table 3, VP-E-025). This script uses no rate value."
    out["specialist_question"] = "Does an ownership change (more than 50 percentage points over the lowest holding in the 3-year testing period) already exist or arise with this deal, and what annual limitation (value of the old loss corporation times the long-term tax-exempt rate) would apply?"
    return out


def run(inp, rules_path=None):
    rules = Rules(rules_path or DEFAULT_RULES)
    mode = inp.get("mode")
    if mode not in ("company", "asset", "investor"):
        raise InputError("E_MODE", "mode must be company, asset or investor")
    if parse_date(inp.get("period_end"), "period_end") is None:
        raise InputError("E_DATE", "period_end is required")
    errs = schema_errors(inp, json.loads(INPUT_SCHEMA.read_text()))
    if errs:
        raise InputError("E_SCHEMA", "; ".join(errs))
    out = {"mode": mode, "status": "UNSIGNED", "runway": runway(inp, rules)}
    if mode in ("company", "investor"):
        out["dilution"] = dilution(inp)
        out["tax"] = tax_flag(inp, rules)
    elif inp.get("dilution") or inp.get("tax"):
        raise InputError("E_SCOPE", "asset mode covers the counterparty's ability to perform and inherited license obligations only; dilution and tax are out of scope")
    no_burn = any(g.get("field") == "burn" for g in out["runway"].get("gaps", []))
    rows = out["runway"].get("scenarios", [])
    distinct = {(r["burn_multiplier"], r["includes_contingent_outflows"], r["includes_expected_inflows"]) for r in rows}
    if mode == "investor" and len(distinct) < 3 and not no_burn:
        raise InputError("E_INVESTOR", "investor mode needs at least three runway scenarios that differ in definition (burn_multiplier, "
                                       "include_contingent_outflows, include_expected_inflows); a repeated definition under a new name is not counted [E-R23]")
    out["checks"] = rules.messages
    out["disclaimer"] = "Quality of earnings, net debt definition, accounting opinions and tax opinions are HUMAN ONLY. This output is arithmetic on supplied inputs."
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
        out = run(inp, rp)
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
