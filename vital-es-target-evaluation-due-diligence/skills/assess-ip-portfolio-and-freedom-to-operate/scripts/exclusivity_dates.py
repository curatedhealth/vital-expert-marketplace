#!/usr/bin/env python3
"""Exclusivity and patent-term calculator (US and EU). Deterministic, offline.

Usage: exclusivity_dates.py input.json [--pretty]
Exit 0 ok, 1 rule violation in the input, 2 usage or file error.

Every period and formula comes from references/rules/exclusivity-rules.json. A rule whose status is not
VERIFIED is disabled: the script prints a [CHECK] message and does not compute with it.
The script computes dates only. It never states that an asset is free to operate; that is a legal opinion
for counsel. Date conventions that the sources do not fix (stated in each result) are marked CONVENTION.
A value that is a GAP or a disabled rule never computes, bounds or describes another date (skill rule C-R11).
Expiry: the supplied expiry is used; only when none is supplied is the statutory term computed from the filing date
(US-TERM-20Y, US-TERM-URAA, EP-TERM-20Y; skill rule C-R9) and labeled "computed".

Input (all dates YYYY-MM-DD; null means not provided and becomes a GAP, the word "unknown" is rejected):
  asset: {name, type: small_molecule|biologic}
  markets: ["US","EU"]
  as_of_date: the date the documents were read (date|null); needed to say whether a window has closed
  patents: [{id, family, jurisdiction: US|EP, claim_types:[composition|method_of_use|formulation|process|other],
             expiry (as supplied by the register or seller; null = not supplied), issue_date, filing_date,
             earliest_referenced_filing_date (US: earliest application referred to under 120, 121, 365(c) or 386(c);
                                            null = none referred to; key absent = not given),
             listed (bool|null), pediatric_extends (bool),
             expiry_includes_pta (bool|null; whether the supplied expiry already includes the 154(b) adjustment; absent = not stated),
             pta_days (int|null; US patent term adjustment under 154(b) not already in expiry),
             terminal_disclaimer_date (date|null; US terminal disclaimer date),
             US patents other than the one named in us.pte, for the alternative extension and window status:
             pte_application_date, issued_after_enactment, previously_extended, applicant_is_owner_of_record}]
  us: {approval_date, first_licensure_date, nce, new_clinical_investigation, orphan, pediatric_exclusivity_granted,
       ind_effective_date, application_submitted_date,
       pte: {patent_id, application_date, issued_after_enactment (optional: read off the issue date by US-PTE-ENACTMENT),
             diligence_reduction_testing_days, diligence_reduction_approval_days,
             due_diligence_petition ("none filed" = no petition on the inputs: both reductions are zero, VP-C-011, VP-C-220),
             first_permitted_marketing (bool|null), previously_extended (bool|null), applicant_is_owner_of_record (bool|null)},
       paragraph_iv: [{patent_id, notice_received_date, suit_filed_date}],
       bpcia: {acceptance_notice_date, application_provided_date, sponsor_list_date, notice_of_commercial_marketing_date,
               biosimilar_application_submitted_date}}
  patent_list_complete: true when the inputs say the patent list is complete (bool|null)
  eu: {ma_date, spc_first_authorisation_date, new_indication_significant_benefit, new_indication_date,
       orphan_designated, pip_compliance_statement, orphan_reduced_to_six,
       spc: {basic_patent_id, application_date, authorised_all_member_states, pip_complied,
             one_year_extension_taken_for_paediatric_indication},
       oppositions: [{patent_id, grant_mention_date, opposition_filed_date, grounds}]}
Engineering rules (ids from SKILL.md): C-ENG1 conventions (whole days, calendar months, both 60-day counting readings);
C-ENG2 input date order check; C-ENG3 a [GAP] patent leaves its view INCOMPLETE; C-ENG4 period status only against
as_of_date; C-ENG5 a supplied expiry that equals the computed term plus pta_days already includes the adjustment.
"""
import calendar
import json
import sys
from datetime import date, timedelta
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["approval_date"]
HERE = Path(__file__).resolve().parent
RULES_FILE = HERE.parent / "references" / "rules" / "exclusivity-rules.json"
EU_PATENT = {"EP", "EU"}


class RuleError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def parse_date(v, field):
    if v is None:
        return None
    if isinstance(v, str) and v.strip().lower() == "unknown":
        raise RuleError("E_UNKNOWN", f"{field}: the value 'unknown' is rejected; use null so the gap is recorded")
    try:
        y, m, d = (int(x) for x in str(v).split("-"))
        return date(y, m, d)
    except Exception:
        raise RuleError("E_DATE", f"{field}: expected YYYY-MM-DD, got {v!r}")


def add_months(d, months):
    """CONVENTION: calendar months; a day past the end of the target month moves to that month's last day."""
    idx = d.year * 12 + (d.month - 1) + months
    y, m = divmod(idx, 12)
    m += 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def add_years(d, years):
    return add_months(d, 12 * years)


class Rules:
    def __init__(self, path=None):
        self.data = json.loads(Path(path or RULES_FILE).read_text())
        self.by_id = {r["id"]: r for r in self.data["rules"]}
        self.checks = []
        self.decisions = []

    def get(self, rid):
        r = self.by_id[rid]
        if r["status"] != "VERIFIED":
            msg = f"[CHECK] rule {rid} is disabled (status {r['status']}); no date computed with it"
            if msg not in self.checks:
                self.checks.append(msg)
            return None
        return r


AS_OF = {"date": None}


def period(r, label, start, end, extra=None):
    out = {"rule": r["id"], "label": label, "start": start.isoformat(), "end": end.isoformat(), "status": r["status"], "source": r["source"],
           "scope": r.get("scope", "asset")}
    if extra:
        out.update(extra)
    out["status_as_of"] = status_as_of(end)
    return out


def status_as_of(end):
    """C-ENG4: whether a period or window has ended is said only against the supplied as_of_date, never the run date."""
    a = AS_OF["date"]
    if a is None:
        return "[GAP] as_of_date not given: whether this period has ended is not stated (C-ENG4)"
    return (f"ended on or before {a.isoformat()} (as_of_date; C-ENG4)" if end < a else f"running as of {a.isoformat()} (as_of_date; C-ENG4)")


def us_market(inp, rules, patents, gaps, flags):
    us = inp.get("us") or {}
    asset = inp.get("asset") or {}
    typ = asset.get("type")
    approval = parse_date(us.get("approval_date"), "us.approval_date")
    periods, reg_ends = [], []
    ped = bool(us.get("pediatric_exclusivity_granted"))
    if approval is None:
        gaps.append({"market": "US", "field": "us.approval_date", "consequence": "no US regulatory exclusivity or patent term extension can be computed"})
    elif typ == "biologic":
        r = rules.get("US-BIO-12Y")
        lic = parse_date(us.get("first_licensure_date"), "us.first_licensure_date") or approval
        if us.get("first_licensure_date") is None:
            flags.append("US first licensure date not given; the approval date was used (CONVENTION: confirm they are the same)")
        # 42 U.S.C. 262(m)(2) (VP-C-033): with accepted pediatric studies the 4-year and 12-year periods become 4y6m and 12y6m and the orphan 7-year period 7y6m
        rbp = rules.get("US-BIO-PED") if ped else None
        padd = rbp["months"] if rbp else 0
        def pex_for(rule, start):
            b = add_years(start, rule["years"])
            x = {"base_end": b.isoformat(), "base_rule": rule["id"], "additions": []}
            if padd:
                x["pediatric_six_months_added"] = True
                x["additions"].append({"rule": rbp["id"], "months": padd, "end_after": add_months(b, padd).isoformat()})
            return x
        if r:
            end = add_months(add_years(lic, r["years"]), padd)
            periods.append(period(r, "Reference product exclusivity (12 years from first licensure)", lic, end, pex_for(r, lic)))
            reg_ends.append((end, r.get("scope", "asset")))
        r4 = rules.get("US-BIO-4Y-FILING")
        if r4:
            periods.append(period(r4, "No biosimilar application may be submitted before", lic, add_months(add_years(lic, r4["years"]), padd), dict({"kind": "filing_bar"}, **pex_for(r4, lic))))
        if ped and not rbp:
            gaps.append({"market": "US", "field": "biologic pediatric extension", "consequence": "the pediatric six-month addition for biologics is not computed (rule disabled, [CHECK])"})
        if us.get("qidp"):
            gaps.append({"market": "US", "field": "GAIN extension for a biologic", "consequence": "the GAIN five-year extension does not apply to an application under section 262(a) (21 U.S.C. 355f(c), VP-C-042); none is added"})
        if us.get("orphan"):
            r = rules.get("US-ODE-7Y")
            if r:
                end = add_months(add_years(approval, r["years"]), padd)
                periods.append(period(r, "Orphan drug exclusivity (7 years)", approval, end, pex_for(r, approval)))
                reg_ends.append((end, r.get("scope", "asset")))
    else:
        for flag, rid, label in (("nce", "US-NCE-5Y", "New chemical entity exclusivity (5 years)"),
                                 ("new_clinical_investigation", "US-NCI-3Y", "New clinical investigation exclusivity (3 years)"),
                                 ("orphan", "US-ODE-7Y", "Orphan drug exclusivity (7 years)")):
            if not us.get(flag):
                continue
            r = rules.get(rid)
            if not r:
                continue
            gain = rules.get("US-GAIN-5Y") if us.get("qidp") else None
            base_end = add_years(approval, r["years"])
            end = add_years(approval, r["years"] + (gain["years"] if gain else 0))  # 21 U.S.C. 355f(a): the periods are extended by 5 years (VP-C-040)
            extra = {"base_end": base_end.isoformat(), "base_rule": r["id"], "additions": []}
            if gain:
                extra.update({"gain_five_years_added": True})
                extra["additions"].append({"rule": gain["id"], "years": gain["years"], "end_after": end.isoformat()})
            if us.get("qidp") and not gain:
                gaps.append({"market": "US", "field": "GAIN extension", "consequence": "the GAIN five-year extension is not computed (rule disabled)"})
            if ped:
                rp = rules.get("US-PED-6M-EXCL")
                if rp:
                    end = add_months(end, rp["months"])
                    extra["pediatric_six_months_added"] = True
                    extra["additions"].append({"rule": rp["id"], "months": rp["months"], "end_after": end.isoformat()})
            periods.append(period(r, label, approval, end, extra))
            reg_ends.append((end, r.get("scope", "asset")))
        if us.get("nce"):
            rules.get("US-NCE1-4Y")
    # patent term extension on one patent
    ptecfg = us.get("pte")
    patent_rows = []
    pte_patent_id = (ptecfg or {}).get("patent_id")
    no_pta = []
    for p in patents:
        if p["jurisdiction"] != "US":
            continue
        exp, basis = resolve_expiry(p, rules, gaps, "US")
        row = {"id": p["id"], "family": p.get("family"), "claim_types": p.get("claim_types", []), "base_expiry": exp.isoformat() if exp else None,
               "extension": None, "final_expiry": exp.isoformat() if exp else None, "notes": [], "expiry_basis": basis}
        if exp is not None:
            row["term_expiry"] = exp.isoformat()
            exp = base_with_pta(p, exp, rules, row, no_pta)
        if ptecfg and p["id"] == pte_patent_id and exp:
            row["extension"] = pte_extension(ptecfg, p, exp, approval, us, rules, gaps, flags, row)
            if row["extension"] and row["extension"].get("new_expiry"):
                row["final_expiry"] = row["extension"]["new_expiry"]
        if ped and exp and p.get("pediatric_extends"):
            rp = rules.get("US-PED-6M-PATENT")
            if rp:
                fe = date.fromisoformat(row["final_expiry"])
                row["final_expiry"] = add_months(fe, rp["months"]).isoformat()
                row["notes"].append("six months added (pediatric); attaches only to patents the user marked pediatric_extends; counsel confirms which patents qualify")
        elif ped and p.get("listed") is None:
            row["notes"].append("[GAP] listing status not given; whether the pediatric six months attaches to this patent is not computed")
        patent_rows.append(row)
    if no_pta:
        gaps.append({"market": "US", "field": "pta_days for " + ", ".join(no_pta),
                     "consequence": "patent term adjustment not given: the expiry is taken as supplied; if it excludes an adjustment granted under 154(b), "
                                    "the patent date and any extension start later (156(a), VP-C-200)"})
    pte_windows(inp, us, approval, ptecfg, patents, patent_rows, rules, gaps)
    challenges = us_challenges(inp, us, typ, rules, gaps)
    return periods, reg_ends, patent_rows, challenges


def pte_windows(inp, us, approval, cfg, patents, rows, rules, gaps):
    """156(d)(1) (VP-C-015) and 156(c)(4) (VP-C-014). For every US patent: the 60-day window, whether an application is on
    file, whether the window has closed as of as_of_date, and for patents other than the named one the extension it would
    get if it were the one extended (ALTERNATIVE only). Which patent is extended is a human decision (C-R4)."""
    rdl, rone = rules.get("US-PTE-DEADLINE-60D"), rules.get("US-PTE-ONE-PATENT")
    if approval is None or rdl is None:
        return
    first_day = approval
    last_a = approval + timedelta(days=rdl["days"] - 1)
    last_b = approval + timedelta(days=rdl["days"])
    as_of = parse_date(inp.get("as_of_date"), "as_of_date")
    by_id = {p["id"]: p for p in patents}
    named = (cfg or {}).get("patent_id")
    any_open_question = False
    for row in rows:
        p = by_id[row["id"]]
        is_named = row["id"] == named
        app = parse_date((cfg or {}).get("application_date") if is_named else p.get("pte_application_date"),
                         f"patent {row['id']} pte application date")
        w = {"rule": rdl["id"], "first_day": first_day.isoformat(), "last_day_if_approval_is_day_1": last_a.isoformat(),
             "last_day_if_counted_after_approval": last_b.isoformat(),
             "convention": "CONVENTION: the sixty-day period begins on the approval date (VP-C-015); both counting readings are shown; counsel confirms to the day"}
        if app is not None:
            w["application_date"] = app.isoformat()
            w["status"] = ("filed inside the 60-day period" if app <= last_a else
                           "[CHECK] filed on the day only the later counting reading includes; counsel confirms" if app <= last_b else
                           "filed after the 60-day period (156(d)(1)); APPLICATION LATE")
        elif as_of is None:
            w["status"] = "[GAP] no application recorded and as_of_date not given: whether the 60-day period has closed is not stated"
            any_open_question = True
        elif as_of > last_b:
            w["status"] = (f"CLOSED: no application recorded for this patent and the 60-day period ended on or before {last_b.isoformat()} "
                           "(156(d)(1), VP-C-015); no extension is available for this patent on this approval as filed")
        elif as_of <= last_a:
            w["status"] = f"OPEN as of {as_of.isoformat()}: no application recorded; the period ends {last_a.isoformat()} (or {last_b.isoformat()} on the later reading)"
        else:
            w["status"] = "[CHECK] as_of_date falls on the day only the later counting reading includes; counsel confirms"
        if app is None:
            w["consequence"] = ("such an application may only be submitted within the sixty-day period beginning on the approval date (156(d)(1), VP-C-015; "
                                "US-PTE-DEADLINE-60D): with no application inside that period, no extension is available for this patent on this approval")
        elif app > last_b:
            w["consequence"] = ("the application is outside the sixty-day period in which it may only be submitted (156(d)(1), VP-C-015; US-PTE-DEADLINE-60D); "
                                "whether any exception applies is a question for counsel")
        row["pte_window"] = w
        if is_named or not cfg or row.get("term_expiry") is None or rone is None:
            continue
        alt_cfg = {"patent_id": row["id"], "application_date": p.get("pte_application_date"),
                   "issued_after_enactment": p.get("issued_after_enactment"),
                   "diligence_reduction_testing_days": cfg.get("diligence_reduction_testing_days"),
                   "diligence_reduction_approval_days": cfg.get("diligence_reduction_approval_days"),
                   "first_permitted_marketing": cfg.get("first_permitted_marketing"),
                   "previously_extended": p.get("previously_extended"),
                   "applicant_is_owner_of_record": p.get("applicant_is_owner_of_record")}
        lg, lf = [], []
        base = date.fromisoformat(row["base_expiry"])
        alt = pte_extension(alt_cfg, p, base, approval, us, rules, lg, lf, {"pta_days": row.get("pta_days")} if "pta_days" in row else {})
        row["alternative_extension"] = {
            "status": f"ALTERNATIVE only: only one patent is extended for the same regulatory review period ({rone['id']}, VP-C-014); "
                      f"{named} is the patent named for extension; this is the extension {row['id']} would get if it were the one extended; window: {w['status']}",
            "new_expiry": (alt or {}).get("new_expiry"), "binding_cap": (alt or {}).get("binding_cap"),
            "eligibility": (alt or {}).get("eligibility"), "not_computed_because": [g["field"] + ": " + g["consequence"] for g in lg] if not (alt and alt.get("new_expiry")) else [],
            "open_inputs": [g["field"] for g in lg], "rules": (alt or {}).get("rules", [])}
    if rone and (named or len(rows) > 1):
        rules.decisions.append({"decision": "which US patent is extended for this regulatory review period"
                                            + (f" ({named} is named in the input; alternatives for the other US patents are shown)" if named else ""),
                                "deciding_role": "patent counsel (named) with the owner",
                                "rule": f"{rone['id']} (VP-C-014); skill rule C-R4"})
    return any_open_question


def statutory_term(p, rules):
    """Skill rule C-R9: used only when no expiry is supplied. US: 35 U.S.C. 154(a)(2), (a)(3) (VP-C-213, VP-C-214) and the
    154(c)(1) transition (VP-C-215, VP-C-216). EU: EPC Art 63(1) (VP-C-217). Returns (date or None, info)."""
    filing = parse_date(p.get("filing_date"), f"patent {p['id']} filing_date")
    us = p["jurisdiction"] == "US"
    r = rules.get("US-TERM-20Y" if us else "EP-TERM-20Y")
    if r is None or filing is None:
        return None, None
    notes, status, rids = [], "computed", [r["id"]]
    start = filing
    if us:
        if "earliest_referenced_filing_date" not in p:
            # C-R11: the start of the term is itself a [GAP]; it never feeds a date
            return None, {"basis": "not computed", "status": "[GAP]", "rules": rids,
                          "notes": ["no expiry supplied, and whether the application refers to an earlier application under section 120, 121, "
                                    "365(c) or 386(c) is not given, so the start of the statutory term is a [GAP] and no expiry is computed "
                                    "(US-TERM-20Y, VP-C-213; C-R9, C-R11); ask the seller or counsel for the expiry or the earliest referenced filing date"]}
        else:
            erf = parse_date(p.get("earliest_referenced_filing_date"), f"patent {p['id']} earliest_referenced_filing_date")
            if erf is not None:
                if erf > filing:
                    raise RuleError("E_TERM_START", f"patent {p['id']}: earliest_referenced_filing_date is after filing_date")
                start = erf
        notes.append("priority under section 119, 365(a), 365(b), 386(a) or 386(b) is not taken into account (VP-C-214)")
        notes.append("subject to the payment of fees (VP-C-213): whether every fee was paid is a question for counsel")
    else:
        notes.append("[CHECK] for a European application filed as an international (PCT) application or as a divisional application, which "
                     "date counts as the date of filing (EPC Art 153, Art 76) is not registered; counsel confirms")
    end = add_years(start, r["years"])
    if us:
        ru = rules.get("US-TERM-URAA")
        if ru:
            cutoff = add_months(date.fromisoformat(ru["enactment_date"]), ru["months_after_enactment"])
            if filing < cutoff:
                issue = None if p.get("issue_date_check") else parse_date(p.get("issue_date"), f"patent {p['id']} issue_date")
                rids.append(ru["id"])
                if issue is None:
                    return None, {"basis": "not computed", "status": "[GAP]", "rules": rids,
                                  "notes": notes + [f"application filed before {cutoff.isoformat()} (US-TERM-URAA, VP-C-215, VP-C-216): the term is the greater of "
                                                    "20 years from filing or 17 years from grant; the issue date is not given, so no expiry is computed"]}
                end = max(end, add_years(issue, ru["years"]))
                notes.append(f"application filed before {cutoff.isoformat()}: the greater of 20 years from filing or 17 years from grant, "
                             "subject to any terminal disclaimer (US-TERM-URAA, VP-C-215, VP-C-216)")
    notes.append("CONVENTION: the same calendar date the stated number of years later; counsel confirms to the day")
    return end, {"basis": f"computed from the filing date ({', '.join(rids)}); not supplied", "status": status, "rules": rids, "notes": notes}


def resolve_expiry(p, rules, gaps, market):
    """C-R9: the supplied expiry wins; with none supplied the statutory term is computed and labeled. A supplied expiry that
    differs from the computed statutory term is flagged for counsel, never silently replaced."""
    sup = parse_date(p.get("expiry"), f"patent {p['id']} expiry")
    comp, info = statutory_term(p, rules)
    if sup is not None:
        basis = {"basis": "supplied", "rules": []}
        pta = p.get("pta_days")
        if p.get("expiry_includes_pta") is None and comp is not None and isinstance(pta, int) and pta > 0 and comp + timedelta(days=pta) == sup:
            p["expiry_includes_pta"] = True
            basis["notes"] = [f"the supplied expiry {sup.isoformat()} equals the statutory term {comp.isoformat()} ({', '.join(info['rules'])}) plus pta_days {pta}: "
                              "it already includes the adjustment, which is not added again (C-ENG5; VP-C-200); counsel confirms"]
        elif comp is not None and comp != sup:
            basis["notes"] = [f"[CHECK] the statutory term computed from the filing date, {comp.isoformat()} ({', '.join(info['rules'])}), differs from the supplied "
                              f"expiry {sup.isoformat()}; counsel confirms which is right (continuity, disclaimer, correction). The [CHECK] marks the computed term "
                              "and the difference only: the supplied expiry is used for every date (C-R9)"]
            basis["computed_term_check"] = comp.isoformat()
        return sup, basis
    if comp is None:
        cons = "this patent is left out of the patent-based date"
        if info:
            cons = info["notes"][-1] + "; " + cons
        else:
            cons = "no expiry supplied and no filing date to compute the statutory term (C-R9); " + cons
        gaps.append({"market": market, "field": f"patent {p['id']} expiry", "consequence": cons})
        return None, info
    return comp, info


def base_with_pta(p, exp, rules, row, no_pta):
    """156(a) (VP-C-200): the original expiration date includes any patent term adjustment; 154(b)(2)(B) (VP-C-203):
    no adjustment beyond a terminal disclaimer date. The expiry the user gives is the date before adjustment."""
    if p.get("expiry_includes_pta") is True:
        base = exp
        if p.get("pta_days") is not None:
            row["pta_days"] = int(p["pta_days"])
        row["notes"].append("the supplied expiry already includes the patent term adjustment; it is not added again (C-ENG5; VP-C-200)")
    elif "pta_days" not in p or p.get("pta_days") is None:
        no_pta.append(p["id"])
        base = exp
    else:
        r = rules.get("US-PTA-IN-BASE")
        days = int(p["pta_days"])
        if days < 0:
            raise RuleError("E_PTA", f"patent {p['id']}: pta_days must be zero or more")
        base = exp + timedelta(days=days) if r else exp
        row["pta_days"] = days
        if r and days:
            row["notes"].append(f"patent term adjustment of {days} days added to the supplied expiry (US-PTA-IN-BASE; 156(a), 154(b))")
    td = parse_date(p.get("terminal_disclaimer_date"), f"patent {p['id']} terminal_disclaimer_date")
    if td is not None:
        rt = rules.get("US-TD-LIMIT")
        row["terminal_disclaimer_date"] = td.isoformat()
        if rt and base > td:
            base = td
            row["notes"].append(f"limited to the terminal disclaimer date {td.isoformat()} (US-TD-LIMIT; 154(b)(2)(B), 253(b))")
        row["notes"].append("[CHECK] whether the terminal disclaimer also limits a 156 extension is not stated in the registered passages; counsel confirms")
    row["base_expiry"] = base.isoformat()
    row["final_expiry"] = base.isoformat()
    return base


def us_challenges(inp, us, typ, rules, gaps):
    """Paragraph IV 30-month stay (355(j)(5)(B)(iii)) and BPCIA exchange windows (262(l)). Status facts and statutory
    windows only: no outcome is predicted and no validity or infringement view is stated."""
    rows = []
    as_of = parse_date(inp.get("as_of_date"), "as_of_date")
    piv = us.get("paragraph_iv") or []
    r = rules.get("US-PIV-30M-STAY") if piv else None
    for i, c in enumerate(piv):
        nr = parse_date(c.get("notice_received_date"), f"paragraph_iv[{i}].notice_received_date")
        sf = parse_date(c.get("suit_filed_date"), f"paragraph_iv[{i}].suit_filed_date")
        row = {"kind": "paragraph_iv", "patent_id": c.get("patent_id"), "rule": "US-PIV-30M-STAY", "notes": []}
        if nr is None:
            gaps.append({"market": "US", "field": f"paragraph_iv[{i}].notice_received_date", "consequence": "the 45-day suit window and the 30-month period cannot be dated"})
        elif r:
            win = nr + timedelta(days=r["days_to_sue"])
            row.update({"notice_received": nr.isoformat(), "suit_window_ends": win.isoformat()})
            if sf is None:
                if as_of is not None and as_of > win:
                    row["consequence"] = (f"no infringement action recorded by the end of the 45-day period ({win.isoformat()}): "
                                          + r["consequence_no_timely_action"] + "; no 30-month period applies to this notice (US-PIV-30M-STAY)")
                elif as_of is None:
                    row["notes"].append("[GAP] as_of_date not given: whether the 45-day period has passed without an action is not stated")
                    row["consequence"] = (f"if no infringement action is brought by {win.isoformat()}: " + r["consequence_no_timely_action"] + " (US-PIV-30M-STAY)")
                else:
                    row["consequence"] = (f"45-day period open as of {as_of.isoformat()}; if no infringement action is brought by {win.isoformat()}: "
                                          + r["consequence_no_timely_action"] + " (US-PIV-30M-STAY)")
            elif sf <= win:
                row.update({"suit_filed": sf.isoformat(), "statutory_stay_ends": add_months(nr, r["months"]).isoformat()})
                row["notes"].append("thirty-month period beginning on the date of receipt of the notice, 'or such shorter or longer period as the court may order' (VP-C-206); "
                                    "the exceptions that follow in the statute ('except that—') are not registered [CHECK]; counsel confirms")
            else:
                row.update({"suit_filed": sf.isoformat()})
                row["consequence"] = (f"action brought {sf.isoformat()}, after the 45-day period ended {win.isoformat()}: " + r["consequence_no_timely_action"]
                                      + "; no statutory 30-month period is computed (US-PIV-30M-STAY)")
            if us.get("nce"):
                row["notes"].append("[CHECK] new-chemical-entity interplay (355(j)(5)(F)(ii), VP-C-189) not modeled; rule US-NCE1-4Y disabled: "
                                    "state no four-year date and no window or context date derived from it (C-R11)")
        rows.append(row)
    b = us.get("bpcia")
    if b:
        rb = rules.get("US-BPCIA-EXCHANGE")
        if typ != "biologic":
            gaps.append({"market": "US", "field": "bpcia", "consequence": "the 262(l) exchange applies to a biosimilar application against a biological product; asset type is not biologic, so no window is computed"})
        elif rb:
            row = {"kind": "bpcia", "rule": "US-BPCIA-EXCHANGE", "steps": [], "notes": ["statutory windows and dates supplied only; no outcome predicted"]}
            for key, field, base_field, label in (("l2_application_copy_after_acceptance_notice", "application_provided_date", "acceptance_notice_date", "(l)(2) application copy due"),
                                                   ("l3A_sponsor_patent_list_after_receipt", "sponsor_list_date", "application_provided_date", "(l)(3)(A) sponsor patent list due")):
                bd = parse_date(b.get(base_field), f"bpcia.{base_field}")
                done = parse_date(b.get(field), f"bpcia.{field}")
                if bd is None:
                    row["steps"].append({"step": label, "status": f"[GAP] {base_field} not given"})
                    continue
                due = bd + timedelta(days=rb["days"][key])
                st = "not given ([GAP])" if done is None else ("on or before the due date" if done <= due else "after the due date")
                row["steps"].append({"step": label, "due": due.isoformat(), "done": done.isoformat() if done else None, "status": st})
            sub = parse_date(b.get("biosimilar_application_submitted_date"), "bpcia.biosimilar_application_submitted_date")
            r4 = rules.get("US-BIO-4Y-FILING")
            lic = parse_date(us.get("first_licensure_date"), "us.first_licensure_date") or parse_date(us.get("approval_date"), "us.approval_date")
            if sub is None:
                row["steps"].append({"step": "biosimilar application submission against the 4-year filing bar (US-BIO-4Y-FILING)",
                                     "status": "[GAP] submission date not given: whether the application was submitted before or after the filing bar "
                                               "is not stated; the acceptance notice date (VP-C-207) is a different event and is not used in its place (C-R2)"})
            elif r4 and lic:
                bar = add_months(add_years(lic, r4["years"]), r4.get("months", 0))
                pedb = rules.get("US-BIO-PED") if us.get("pediatric_exclusivity_granted") else None
                if pedb:
                    bar = add_months(bar, pedb["months"])
                row["steps"].append({"step": "biosimilar application submission against the 4-year filing bar (US-BIO-4Y-FILING)",
                                     "submitted": sub.isoformat(), "bar_date": bar.isoformat(),
                                     "status": "submitted on or after the bar date" if sub >= bar else "submitted before the bar date (262(k)(7)(B), VP-C-031): counsel reviews"})
            nm = parse_date(b.get("notice_of_commercial_marketing_date"), "bpcia.notice_of_commercial_marketing_date")
            if nm is None:
                row["steps"].append({"step": "(l)(8)(A) notice of commercial marketing", "status": "[GAP] not given; the earliest first marketing after notice cannot be dated"})
            else:
                row["steps"].append({"step": "(l)(8)(A) notice of commercial marketing", "notice": nm.isoformat(),
                                     "first_marketing_not_before": (nm + timedelta(days=rb["days"]["l8A_notice_before_first_marketing"])).isoformat()})
            rows.append(row)
    return rows


def pte_extension(cfg, patent, expiry, approval, us, rules, gaps, flags, row):
    names = ("US-PTE-TESTING-HALF", "US-PTE-PHASES", "US-PTE-APPROVAL-PHASE-FULL", "US-PTE-CAP-5Y", "US-PTE-CAP-14Y", "US-PTE-AFTER-ISSUE", "US-PTE-DILIGENCE")
    rs = [rules.get(n) for n in names]
    if not all(rs):
        gaps.append({"market": "US", "field": "patent term extension", "consequence": "not computed: a needed rule is disabled"})
        return None
    ind = parse_date(us.get("ind_effective_date"), "us.ind_effective_date")
    sub = parse_date(us.get("application_submitted_date"), "us.application_submitted_date")
    issue = None if patent.get("issue_date_check") else parse_date(patent.get("issue_date"), f"patent {patent['id']} issue_date")
    elig, unmet, unknown = pte_eligibility(cfg, expiry, approval)
    if unmet:
        flags.append(f"patent {patent['id']}: patent term extension not applied: 156(a) condition(s) not met: {', '.join(unmet)} (US-PTE-ELIGIBILITY)")
        return {"eligibility": elig, "new_expiry": None, "status": "NOT APPLIED (156(a) condition not met)", "rules": ["US-PTE-ELIGIBILITY"]}
    if unknown:
        gaps.append({"market": "US", "field": "pte eligibility: " + ", ".join(unknown),
                     "consequence": "the 156(a) condition(s) cannot be checked; the extension is shown as CONDITIONAL and counsel confirms eligibility"})
    after = cfg.get("issued_after_enactment")
    ren = rules.get("US-PTE-ENACTMENT")
    enact_note = None
    if after is None and issue is not None and ren:
        after = issue > date.fromisoformat(ren["enactment_date"])
        enact_note = (f"issued {issue.isoformat()}, after the date of enactment {ren['enactment_date']} (US-PTE-ENACTMENT; VP-C-017, VP-C-219)" if after else
                      f"issued {issue.isoformat()}, before the date of enactment {ren['enactment_date']} (US-PTE-ENACTMENT; VP-C-219)")
    if after is not True:
        gaps.append({"market": "US", "field": "pte.issued_after_enactment",
                     "consequence": ("the patent issued before the date of enactment (VP-C-219): the limits in 156(g)(6)(B) and (C) are not modeled; no extension is computed"
                                     if after is False else
                                     "the issue date is not given (or is [CHECK]), so whether the patent issued after the date of enactment, Sept. 24, 1984 (US-PTE-ENACTMENT, VP-C-219), "
                                     "is not stated; the five-year cap in 156(g)(6)(A) (VP-C-017) applies only to such patents; no extension is computed")})
        return None
    missing = [n for n, v in (("us.ind_effective_date", ind), ("us.application_submitted_date", sub), ("us.approval_date", approval)) if v is None]
    if missing:
        gaps.append({"market": "US", "field": ", ".join(missing), "consequence": "patent term extension cannot be computed"})
        part = {"new_expiry": None, "status": "NOT COMPUTED: " + ", ".join(missing) + " [GAP] (C-R11)", "eligibility": elig,
                "rules": ["US-PTE-PHASES", "US-PTE-APPROVAL-PHASE-FULL"], "phases": {}}
        if sub is not None and approval is not None and sub <= approval:
            part["phases"]["approval_phase"] = {"from": sub.isoformat(), "to": approval.isoformat(), "days": (approval - sub).days,
                                                "rule": "US-PTE-PHASES (156(g)(1)(B)(ii), VP-C-016)"}
        if ind is not None and sub is not None and ind <= sub:
            part["phases"]["testing_phase"] = {"from": ind.isoformat(), "to": sub.isoformat(), "days": (sub - ind).days,
                                               "rule": "US-PTE-PHASES (156(g)(1)(B)(i), VP-C-016)"}
        part["notes"] = ["each phase whose dates are given is shown; the extension is not computed because " + ", ".join(missing) + " is a [GAP] (C-R11)"]
        return part
    if not (ind <= sub <= approval):
        raise RuleError("E_PTE_ORDER", "ind_effective_date <= application_submitted_date <= approval_date is required")
    start = ind
    issue_open = issue is None
    if issue is None:
        flags.append(f"patent {patent['id']}: issue date not given or [CHECK]: the regulatory review period counts only after the patent issued (VP-C-010), so the extension is CONDITIONAL on the issue date (C-R11)")
    elif issue > ind:
        start = issue
        flags.append(f"patent {patent['id']} issued after the IND became effective: the testing phase is counted from the issue date (reading of 156(c); counsel confirms)")
    testing = max(0, (sub - start).days)
    appr = (approval - sub).days
    red_t, red_a = cfg.get("diligence_reduction_testing_days"), cfg.get("diligence_reduction_approval_days")
    diligence_note = None
    if (red_t is None or red_a is None) and str(cfg.get("due_diligence_petition") or "").strip().lower() in ("none filed", "none", "no petition"):
        red_t = 0 if red_t is None else red_t
        red_a = 0 if red_a is None else red_a
        diligence_note = ("input due_diligence_petition 'none filed': no period has been determined under 156(d)(2)(B), which starts with a petition "
                          "(VP-C-220), so the 156(c)(1) reduction is zero on the inputs (US-PTE-DILIGENCE, VP-C-011)")
    if red_t is None or red_a is None:
        gaps.append({"market": "US", "field": "pte diligence reductions", "consequence": "156(c)(1) reduction for lack of due diligence is not known; the extension shown is before any reduction and may be shorter"})
    testing_net = max(0, testing - (red_t or 0))
    appr_net = max(0, appr - (red_a or 0))
    ext_days = testing_net // 2 + appr_net  # CONVENTION: whole days, testing half rounded down
    candidate = expiry + timedelta(days=ext_days)
    binding = None
    c5 = add_years(expiry, rs[3]["years"])
    c14 = add_years(approval, rs[4]["years"])
    new = candidate
    if new > c5:
        new, binding = c5, "5-year cap, 156(g)(6)(A)"
    if new > c14:
        new, binding = c14, "14-year cap from approval, 156(c)(3)"
    if new < expiry:
        new = expiry
        binding = (binding or "") + " (no extension remains)"
    app_date = parse_date(cfg.get("application_date"), "pte.application_date")
    notes = [x for x in (enact_note, diligence_note) if x]
    if app_date is None:
        gaps.append({"market": "US", "field": "pte.application_date", "consequence": "the 60-day filing deadline in 156(d)(1) and the not-expired condition in 156(a)(1) cannot be checked"})
    else:
        rdl = rules.get("US-PTE-DEADLINE-60D")
        if rdl and app_date > approval + timedelta(days=rdl["days"]):
            notes.append(f"APPLICATION LATE: filed {app_date.isoformat()}, more than {rdl['days']} days after approval (156(d)(1))")
        if app_date > expiry:
            notes.append("APPLICATION AFTER EXPIRY: the term had expired before the application (156(a)(1))")
    status = "CONDITIONAL (156(a) input missing)" if unknown else "eligibility inputs met"
    if issue_open:
        status = "CONDITIONAL (issue_date [GAP] or [CHECK])" if status == "eligibility inputs met" else status + "; issue_date [GAP] or [CHECK]"
    if "pta_days" not in row:
        status = ("CONDITIONAL (156(a) input missing; pta_days [GAP])" if unknown else "CONDITIONAL (pta_days [GAP])")
        if issue_open:
            status = status[:-1] + "; issue_date [GAP] or [CHECK])"
        notes.append("pta_days is a [GAP]: the extension is computed on the supplied expiry with no adjustment; an adjustment moves the base, "
                     "the five-year cap and the result, so no date here is a ceiling, outer limit or 'no later than' date (C-R11)")
    return {"testing_days": testing, "approval_days": appr, "testing_days_after_reduction": testing_net, "approval_days_after_reduction": appr_net,
            "extension_days_uncapped": ext_days, "new_expiry": new.isoformat(), "binding_cap": binding, "notes": notes,
            "convention": "CONVENTION: whole days; half of the testing period rounded down; counsel confirms to the day",
            "eligibility": elig, "status": status,
            "readings": [r["reading_note"] + f" ({r['id']})" for r in rs if r.get("reading")],
            "rules": [r["id"] for r in rs] + ["US-PTE-ELIGIBILITY"]}


def pte_eligibility(cfg, expiry, approval):
    """35 U.S.C. 156(a)(1)-(5)(A) (VP-C-200 to VP-C-202). Each condition is met, not met, or a GAP; the script never assumes one."""
    app = parse_date(cfg.get("application_date"), "pte.application_date")

    def flag(v, want):
        return "[GAP]" if v is None else ("met" if v is want else "not met")
    elig = {"(a)(1) term not expired before the application": "[GAP]" if app is None else ("met" if app <= expiry else "not met"),
            "(a)(2) never extended before": flag(cfg.get("previously_extended"), False),
            "(a)(3) applied for by the owner of record or its agent": flag(cfg.get("applicant_is_owner_of_record"), True),
            "(a)(4) product subject to a regulatory review period": "met" if approval else "[GAP]",
            "(a)(5)(A) first permitted commercial marketing or use": flag(cfg.get("first_permitted_marketing"), True)}
    unmet = [k.split(" ")[0] for k, v in elig.items() if v == "not met"]
    unknown = [k.split(" ")[0] for k, v in elig.items() if v == "[GAP]"]
    return elig, unmet, unknown


def eu_market(inp, rules, patents, gaps, flags):
    eu = inp.get("eu") or {}
    ma = parse_date(eu.get("ma_date"), "eu.ma_date")
    periods, reg_ends = [], []
    if ma is None:
        gaps.append({"market": "EU", "field": "eu.ma_date", "consequence": "no EU data protection, market protection or orphan exclusivity can be computed"})
    else:
        r8, r10 = rules.get("EU-DP-8Y"), rules.get("EU-MP-10Y")
        if r8:
            periods.append(period(r8, "Data protection (8 years)", ma, add_years(ma, r8["years"])))
        if r10:
            mp_end = add_years(ma, r10["years"])
            label = "Market protection (10 years)"
            if eu.get("new_indication_significant_benefit"):
                r11 = rules.get("EU-MP-11Y")
                nd = parse_date(eu.get("new_indication_date"), "eu.new_indication_date")
                if r11 and nd is None:
                    gaps.append({"market": "EU", "field": "eu.new_indication_date", "consequence": "the extra year (to 11) needs the authorisation within the first eight years; not applied"})
                elif r11 and nd > add_years(ma, 8):
                    flags.append("new indication authorised after the first eight years: the extra year is not applied (EU-MP-11Y)")
                elif r11:
                    mp_end = add_years(ma, r11["years"])
                    label = "Market protection (10 years, extended to 11)"
            periods.append(period(r10, label, ma, mp_end))
            reg_ends.append((mp_end, r10.get("scope", "asset")))
        if eu.get("orphan_designated"):
            r = rules.get("EU-ORPHAN-12Y") if eu.get("pip_compliance_statement") else rules.get("EU-ORPHAN-10Y")
            if eu.get("orphan_reduced_to_six"):
                r = rules.get("EU-ORPHAN-6Y")
            if r:
                end = add_years(ma, r["years"])
                extra = None
                if r["id"] == "EU-ORPHAN-6Y":
                    extra = {"condition": "reduced to six years only if, at the end of the fifth year, it is established that the criteria laid down "
                                          "in Article 3 are no longer met (Reg 141/2000 Art 8(2), VP-C-081); the input orphan_reduced_to_six says so; "
                                          "on what determination the reduction rests is a question for counsel"}
                periods.append(period(r, f"Orphan market exclusivity ({r['years']} years)", ma, end, extra))
                reg_ends.append((end, r.get("scope", "asset")))
    patent_rows = []
    spc = eu.get("spc") or {}
    basic = spc.get("basic_patent_id")
    for p in patents:
        if p["jurisdiction"] not in EU_PATENT:
            continue
        exp, basis = resolve_expiry(p, rules, gaps, "EU")
        row = {"id": p["id"], "family": p.get("family"), "claim_types": p.get("claim_types", []), "base_expiry": exp.isoformat() if exp else None,
               "extension": None, "final_expiry": exp.isoformat() if exp else None, "notes": [], "expiry_basis": basis}
        if basic and p["id"] == basic and exp:
            row["extension"] = spc_term(spc, p, exp, eu, ma, rules, gaps, flags)
            if row["extension"] and row["extension"].get("spc_end"):
                row["final_expiry"] = row["extension"]["spc_end"]
        patent_rows.append(row)
    return periods, reg_ends, patent_rows, ep_oppositions(eu, rules, gaps)


def ep_oppositions(eu, rules, gaps):
    """EPC Art 99(1) (VP-C-180): notice of opposition within nine months of the publication of the mention of the grant. Dates and
    status only; grounds as supplied (Art 100, VP-C-181); no outcome is predicted."""
    rows = []
    r = rules.get("EP-OPP-9M") if eu.get("oppositions") else None
    for i, o in enumerate(eu.get("oppositions") or []):
        row = {"kind": "ep_opposition", "patent_id": o.get("patent_id"), "rule": "EP-OPP-9M", "grounds_supplied": o.get("grounds"), "notes": []}
        gm = parse_date(o.get("grant_mention_date"), f"eu.oppositions[{i}].grant_mention_date")
        fd = parse_date(o.get("opposition_filed_date"), f"eu.oppositions[{i}].opposition_filed_date")
        if gm is None:
            gaps.append({"market": "EU", "field": f"eu.oppositions[{i}].grant_mention_date", "consequence": "the nine-month opposition period (EP-OPP-9M, VP-C-180) cannot be dated"})
        elif r:
            end = add_months(gm, r["months"])
            row.update({"grant_mention": gm.isoformat(), "opposition_period_ends": end.isoformat(),
                        "convention": "CONVENTION: calendar months from the mention date (C-ENG1); counsel confirms to the day"})
            if fd is not None:
                row["opposition_filed"] = fd.isoformat()
                row["timeliness"] = ("filed within the nine-month period (EP-OPP-9M, VP-C-180)" if gm <= fd <= end else
                                     "filed before the mention of grant (EP-OPP-9M, VP-C-180): counsel confirms" if fd < gm else
                                     "filed after the nine-month period (EP-OPP-9M, VP-C-180): counsel confirms")
            row["status_as_of"] = status_as_of(end)
        row["notes"].append("no outcome is predicted; validity is a question for counsel (C-R1, C-R13)")
        rows.append(row)
    return rows


def spc_term(spc, patent, expiry, eu, ma, rules, gaps, flags):
    rs = rules.get("EU-SPC-DURATION")
    if not rs:
        gaps.append({"market": "EU", "field": "SPC", "consequence": "not computed: rule disabled"})
        return None
    filing = parse_date(patent.get("filing_date"), f"patent {patent['id']} filing_date")
    first = parse_date(eu.get("spc_first_authorisation_date"), "eu.spc_first_authorisation_date") or ma
    if eu.get("spc_first_authorisation_date") is None and ma:
        flags.append("SPC reference date: the first authorisation in the Union was taken as ma_date (input); if an earlier authorisation exists the SPC is shorter (Art 13(1), VP-C-061; Art 3(d) [CHECK]: not registered)")
    if filing is None or first is None:
        gaps.append({"market": "EU", "field": "basic patent filing date or first authorisation date", "consequence": "the SPC duration cannot be computed"})
        return None
    d = (first - add_years(filing, rs["years"])).days  # CONVENTION: filing + 5 calendar years, then days to authorisation
    out = {"days_after_five_year_reduction": d, "convention": "CONVENTION: period = days from (filing date + 5 calendar years) to first authorisation; counsel confirms to the day",
           "questions_for_counsel": ["Are the Article 3 conditions met in the filing Member State (basic patent in force; valid authorisation; no earlier certificate; first authorisation)?"], "notes": []}
    if d <= 0:
        out.update({"spc_end": None, "duration": "none (period not positive after the five-year reduction)"})
        return out
    end = expiry + timedelta(days=d)
    cap = add_years(expiry, rs["years"])
    binding = None
    if end > cap:
        end, binding = cap, "five-year maximum, Art 13(2)"
    ped_added = False
    if spc.get("pip_complied"):
        rp = rules.get("EU-SPC-PED-6M")
        blockers = []
        if eu.get("orphan_designated"):
            blockers.append("orphan-designated products are excluded (Reg 1901/2006 Art 36(4), VP-C-067)")
        if not spc.get("authorised_all_member_states"):
            blockers.append("authorisation in all Member States is required (Art 36(3), VP-C-066)")
        if spc.get("one_year_extension_taken_for_paediatric_indication"):
            blockers.append("a one-year extension of marketing protection was taken for the new paediatric indication (Art 36(5), VP-C-068); counsel confirms the facts")
        if rp and not blockers:
            end = add_months(end, rp["months"])
            ped_added = True
        elif blockers:
            out["notes"].append("six-month paediatric extension not applied: " + "; ".join(blockers))
    sd = parse_date(spc.get("application_date"), "spc.application_date")
    r7 = rules.get("EU-SPC-FILING-6M")
    if sd is None:
        gaps.append({"market": "EU", "field": "spc.application_date", "consequence": "the six-month filing limit in Art 7 cannot be checked"})
    elif r7:
        limit = add_months(first, r7["months"])
        pg = parse_date(patent.get("issue_date"), f"patent {patent['id']} issue_date")
        if pg and pg > first:
            limit = add_months(pg, r7["months"])
        if sd > limit:
            out["notes"].append(f"APPLICATION LATE: filed {sd.isoformat()}, after the Art 7 limit {limit.isoformat()}")
    out.update({"spc_end": end.isoformat(), "binding_cap": binding, "paediatric_six_months_added": ped_added})
    return out


def effective(reg_ends, patent_rows, composition_only):
    p_all = [date.fromisoformat(r["final_expiry"]) for r in patent_rows if r["final_expiry"]]
    p_comp = [date.fromisoformat(r["final_expiry"]) for r in patent_rows if r["final_expiry"] and "composition" in (r.get("claim_types") or [])]
    ends = [e if isinstance(e, tuple) else (e, "asset") for e in reg_ends]
    reg = max(d for d, _ in ends) if ends else None
    asset = [d for d, sc in ends if sc != "indication"]
    reg_a = max(asset) if asset else None

    def later(*xs):
        xs = [x for x in xs if x]
        return max(xs).isoformat() if xs else None
    pa, pc = (max(p_all) if p_all else None), (max(p_comp) if p_comp else None)
    out = {"regulatory_end": reg.isoformat() if reg else None,
           "patent_end_all": pa.isoformat() if pa else None,
           "patent_end_composition_only": pc.isoformat() if pc else None,
           "effective_all_patents": later(reg, pa),
           "effective_composition_only": later(reg, pc),
           "regulatory_end_asset_scope": reg_a.isoformat() if reg_a else None,
           "effective_all_patents_asset_scope": later(reg_a, pa),
           "effective_composition_only_asset_scope": later(reg_a, pc),
           "note": "Which patents count toward the effective date is a human choice; both dates are shown. Neither date is a freedom-to-operate conclusion."}
    missing = [r["id"] for r in patent_rows if not r["final_expiry"]]
    if missing:
        out["incomplete"] = (f"INCOMPLETE: patent(s) {', '.join(missing)} have no expiry ([GAP]) and are left out of every patent-based date above; "
                             "each date rests on the patents and periods that are dated and can only stay the same or move later when the missing "
                             "expiry is supplied (C-ENG3); no date is computed for the missing patent (C-R11)")
    if not patent_rows and reg is None:
        out["incomplete"] = "no patent and no regulatory period is dated in this market: no effective date is computed (C-R11)"
    elif missing and not pa and reg is None:
        out["incomplete"] = (f"no effective date is computed: patent(s) {', '.join(missing)} have no expiry ([GAP]) and no regulatory period is dated (C-R11)")
    elif not patent_rows:
        out["incomplete"] = ("no patent in this market is dated in the inputs: every effective date above rests on the regulatory periods alone"
                             + ("" if PATENT_LIST["complete"] else "; whether the patent list is complete is a [GAP] (input patent_list_complete), so the "
                                "dates are INCOMPLETE until the list is supplied (C-ENG3)"))
    if reg and reg_a != reg:
        out["scope_note"] = ("an indication-limited period (orphan; new clinical investigation; EU orphan) sets the regulatory end: it protects only "
                             "that disease, condition or indication. The *_asset_scope dates leave indication-limited periods out; a person chooses which applies")
    return out


PATENT_LIST = {"complete": False}


def date_order_checks(patents, flags):
    """C-ENG2: an input date that comes before the event it follows is not used; it is a [CHECK] for the seller or counsel."""
    out = []
    for p in patents:
        p = dict(p)
        f, i = parse_date(p.get("filing_date"), f"patent {p.get('id')} filing_date"), parse_date(p.get("issue_date"), f"patent {p.get('id')} issue_date")
        if f and i and i < f:
            p["issue_date_check"] = True
            flags.append(f"[CHECK] patent {p['id']}: the input issue_date {i.isoformat()} is before the input filing_date {f.isoformat()} (C-ENG2): "
                         "the issue date is not used for any date; the seller or counsel confirms both")
        out.append(p)
    return out


def run(inp, rules_path=None):
    rules = Rules(rules_path)
    AS_OF["date"] = parse_date(inp.get("as_of_date"), "as_of_date")
    PATENT_LIST["complete"] = inp.get("patent_list_complete") is True
    markets = inp.get("markets") or []
    for m in markets:
        if m not in ("US", "EU"):
            raise RuleError("E_MARKET", f"market {m!r} is a [GAP]: only US and EU are in scope")
    patents = inp.get("patents") or []
    ids = set()
    for p in patents:
        if p.get("id") in ids:
            raise RuleError("E_PATENT_ID", f"duplicate patent id {p.get('id')!r}")
        ids.add(p.get("id"))
        if p.get("jurisdiction") not in ("US", "EP", "EU"):
            raise RuleError("E_JURISDICTION", f"patent {p.get('id')}: jurisdiction {p.get('jurisdiction')!r} is outside US/EU scope ([GAP])")
    ptec = (inp.get("us") or {}).get("pte")
    if isinstance(ptec, list):
        raise RuleError("E_PTE_ONE", "only one patent can be extended for the same regulatory review period (156(c)(4)); give one pte block")
    gaps, flags, out_markets = [], [], {}
    patents = date_order_checks(patents, flags)
    for m in markets:
        fn = us_market if m == "US" else eu_market
        periods, reg_ends, rows, challenges = fn(inp, rules, patents, gaps, flags)
        out_markets[m] = {"periods": periods, "patents": rows, "effective": effective(reg_ends, rows, False)}
        if challenges:
            out_markets[m]["challenges"] = challenges
    return {"asset": inp.get("asset"), "markets": out_markets, "gaps": gaps, "flags": flags, "checks": rules.checks,
            "decisions_needed": rules.decisions,
            "scope_statement": "patent and exclusivity landscape (dates, periods, chain, disputes, questions); not a freedom-to-operate report (C-R7; VP-C-100, VP-C-101)",
            "status": "UNSIGNED", "fto_opinion": "HUMAN ONLY (counsel). This output states no freedom-to-operate conclusion."}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        inp = json.loads(Path(args[0]).read_text())
    except Exception as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    try:
        out = run(inp)
    except RuleError as ex:
        print(str(ex), file=sys.stderr)
        return 1
    print(json.dumps(out, indent=2 if "--pretty" in argv else None))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
