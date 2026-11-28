#!/usr/bin/env python3
"""Validate a revenue and price register (JSON). Deterministic, offline.

Usage: validate_register.py register.json [--inputs inputs.json] [--pretty]
  --inputs: the run's input file; when given, the register's reference date is checked against it (E_REF_DATE)
Exit 0 ok, 1 rule violation, 2 usage or file error.

Rules (engineering rules of this skill; none is a forecasting standard). Every error message starts with the SKILL rule id it
enforces ([R-Rn], see RULE_OF and SKILL.md); warnings (W_*) are printed and do not fail the register.
  E_SCHEMA         the register does not match templates/revenue-register.schema.json (required keys, types, constants)
  E_UNKNOWN        the value "unknown" anywhere: absence is a GAP with missing + why_it_matters
  E_MARKET         a market other than US, DE, FR, IT, ES, UK (including "EU"), or text that states an EU (or EU5, European Union,
                   Europe) price, revenue, sales or range; a negated statement ("there is no EU price") passes
  E_ADOPT_FIELD    adopted_forecast must be exactly "HUMAN ONLY" and recommended_forecast must be null
  E_ADOPT_TEXT     text that adopts, recommends, endorses or chooses a forecast or a case ("we recommend", "base case: X",
                   "go with the mid case", "the deal team should use the high case"), or names any scenario as the base, adopted
                   or preferred case ("Our base case is the mid case.", "The mid case is our base case."); "mid scenario: 120-140" passes
  E_POINT          a single revenue, sales or price figure stated as the forecast ("peak sales of $900 million",
                   "US peak net revenue: $283 million in 2034", "mid case peak sales 435 million USD"); a sentence that gives
                   two amounts as a span (from X to Y) or names low and high passes
  E_RISK_TEXT      a risk-adjusted, probability-weighted, expected-value, eNPV, rNPV, NPV or discounted figure, or a figure
                   multiplied by a percent probability of success (this skill is unrisked and undiscounted); a negated sentence passes
  E_RANGE          each country range needs low <= mid <= high and a currency
  E_PRICE_BASIS    list and net revenue must be separate fields; net needs net_price_set_by (a named person) and the word assumption
  E_CURRENCY       a total across countries in different currencies, or a conversion without a dated rate
  E_SENSITIVITY    the sensitivity table must cover every driver in DRIVERS, each a row with state computed, GAP or not applicable
  E_POS            probability_of_success must be shown alongside with applied present and false (or be a GAP with a consequence),
                   and basis must say unrisked and undiscounted
  E_CROSSCHECK     Market Access outputs appear only inside market_access_cross_check; any key containing "merged", or any
                   Market Access key (ma_*, market_access*) outside market_access_cross_check, at any depth, is rejected
  E_COMPARISON     a seller or consensus case needs label, source_ref, date and shown_side_by_side_not_merged true
  E_POINTER        register_ref must be written <skill-code>:<path> with this skill's code CF-01.02.06.2.2
  E_FM_UNRESOLVED  every failure mode (FR-01..FR-06) screened; "triggered" needs register_ref; "not triggered" needs a reason; "cannot tell" needs a gap
  E_GAP_FIELDS     every gap needs missing and why_it_matters
  E_QUESTIONS      at least one question for the named reviewer
  E_RULE_ID        a rule cited as an "owner ruling"; cite the rule id instead ([R-R3], FC-COUNTRY-ONLY)                       (R-R14)
  E_GAP_FEEDS      a GAP country carrying revenue figures, or a sensitivity row in state GAP or not applicable carrying numbers  (R-R15)
  E_LIKELIHOOD     a likelihood word (likely, unlikely, probable, improbable, plausible) attached to a range, corner, case, extreme
                   or combination of drivers; "no statement is made about how likely any corner is" and "how likely the
                   high case is cannot be stated" pass                                                                       (R-R21)
  E_RANK_TEXT      text that ranks a driver ("launch year is the second or third largest driver") where this register's
                   sensitivity table gives that driver another rank, or has no computed row for it                           (R-R18)
  E_CURRENCY_COMPARE  a sentence that compares amounts in two currencies ("exceeds", "more than", "larger than") without a dated
                   fx block in the total; the currencies come from currency codes or symbols and from the countries the
                   sentence names ("the US swing is bigger than the entire German range"); a declined comparison ("is not
                   compared", "whether ... cannot be stated") and countries sharing a currency pass                          (R-R4)
  E_OUT_OF_SCOPE   text about a US statute (Medicare, Medicaid) when US is not in markets, or about the German negotiated amount
                   when DE is not in markets                                                                                 (R-R19)
  E_ROUTE          a route to a plugin or skill outside this plugin ("vital-..."); valuation goes to the deal valuation capability,
                   a future capability that this plugin does not contain                                                      (R-R24)
  E_REF_DATE       the reference date is not a YYYY-MM-DD date and does not read "[GAP] not supplied; run date ... used";
                   reference_date_basis says run date but a date is shown as the reference date (or the reverse); text cites
                   "[input: reference_date]" when the reference date is a [GAP]; with --inputs, a date the inputs do not give      (R-R23)
  E_OPTION_BASIS   an options_to_close_gaps effort or risk that is neither "[GAP] not assessed" nor carries an id in brackets
                   (R-Rn, R-ENGn, R-GOVn, FC-..., VP-..., AG-n, input field, sensitivity row or CF-01.02.06.2.2:<path>):
                   "low", "medium", "none" or "analogs may be dropped" alone fail                                         (R-R27)
  E_BORROWED_ID    a limit, window, period, counting convention or decider that another skill, a shared atom or a script owns,
                   stated with no id in the same sentence; cite the owner's id or leave it out (R-ENG13, R-R29)
  E_FILE_CITATION  a file of this skill cited as a source ("governance.md", "intake.md", "grounding-register.md", "SKILL.md",
                   "forecast-rules.json"), or "ENGINEERING RULE" with no R-ENGn id in the same text; the script names
                   (forecast_range.py, validate_register.py) and input documents pass                                     (R-R29)
  E_OWNER_ID       a who_decides in decisions_needed or options_to_close_gaps without the R-GOVn id of the gate it comes
                   from                                                                                                     (R-R30)
  E_GAP_ARITHMETIC a sentence that marks a value [GAP], [CHECK], "not adopted" or "disabled" and does arithmetic on numbers
                   in the same sentence ("x", "*", "/", "+", "times", "multiplied by", "= 12")                             (R-R15)
  W_EROSION_DIRECTION  revenue after the exclusivity end is shown unadjusted (not eroded) and no text says it may be
                   overstated                                                                                               (R-R26)
  W_YEARS          a computed country without the year-by-year table (years)                                                 (R-R25)
  W_EROSION_UNADJUSTED  erosion applied but cumulative revenue without erosion not shown                                      (R-R25)
Output carries status UNSIGNED until reviewer.name and reviewer.date are present.
"""
import json
import re
import sys
from pathlib import Path

import borrowed_ids  # X2: a limit, clock or convention owned elsewhere carries its owner's id (R-ENG13)

HERE = Path(__file__).resolve().parent
SCHEMA = HERE.parent / "templates" / "revenue-register.schema.json"
SKILL_CODE = "CF-01.02.06.2.2"
MARKETS = {"US", "DE", "FR", "IT", "ES", "UK"}
FM_IDS = ["FR-01", "FR-02", "FR-03", "FR-04", "FR-05", "FR-06"]
DRIVERS = ["patients", "patient_growth", "uptake", "competitor_entry", "adherence", "list_price", "price_events", "net_ratio", "launch_year", "loe_decline"]
CASE = r"(low|mid|middle|high|central|base|upside|downside|bull|bear|conservative|optimistic)"
ADOPT = [
    r"\b(we|I)\s+(recommend|advise|suggest|adopt|prefer|favou?r)\b",
    r"\b(adopted|recommended|base|selected|chosen|preferred)\s+forecast\s+(is|are|of|=|:)",
    r"\buse\s+(this|the)\s+(mid|central|base)\s+(case|forecast|estimate)\b",
    r"\bthe\s+forecast\s+(is|will be)\s+(\$|€|£)?\s?\d",
    r"\b(is|are)\s+(the\s+)?(right|correct|best|reliable|most likely)\s+(forecast|case)\b",
    r"\bbase[- ]case\s*(forecast\s*)?[:=]",
    r"\b(our|my|the)\s+base[- ]case\s+(is|of)\s+[\$€£]?\s?\d",
    r"\b(go|going)\s+with\s+the\s+" + CASE + r"\s+(case|scenario|forecast|estimate)\b",
    r"\b(take|use|choose|pick|select|adopt|prefer)\s+the\s+" + CASE + r"\s+(case|scenario|forecast|estimate)\b",
    r"\b(most likely|expected)\s+(case|outcome|scenario)\s+(is|=|:)",
    # naming a scenario as the base, adopted or preferred case ("Our base case is the mid case.", "The mid case is our base case.")
    r"\b(base|adopted|preferred|chosen|selected|recommended|favou?red|default|central|reference|planning|working)[- ](case|scenario|forecast)s?(\s*[:=]|\s+(is|are|will\s+be|should\s+be|becomes|remains)\b)",
    r"\b" + CASE + r"[- ](case|scenario|forecast)\s+(is|as|becomes|serves\s+as|remains|=)\s+(the\s+|our\s+|my\s+|a\s+)?(base|adopted|preferred|chosen|selected|recommended|favou?red|default|central|reference|planning|working)\b",
    r"\b(treat|treats|treating|adopt|adopts|set|sets|take|takes|use|uses|using|designate|designates)\s+(the\s+)?" + CASE + r"[- ](case|scenario|forecast|estimate)\s+as\s+(the\s+|our\s+|a\s+)?(base|adopted|preferred|default|central|reference|planning|working)\b",
]
CUR = r"(?:[\$€£]\s?\d[\d.,]*\s?(?:bn|billion|mn|million|m|k|thousand)?\b|\d[\d.,]*\s?(?:bn|billion|mn|million|m|k|thousand)?\s?(?:USD|EUR|GBP|dollars?|euros?|pounds?)\b|(?:USD|EUR|GBP)\s?\d[\d.,]*\s?(?:bn|billion|mn|million|m|k)?\b)"
MAG = r"\d[\d.,]*\s?(?:bn|billion|mn|million)\b"
AMOUNT = re.compile(r"(?:" + CUR + r"|" + MAG + r")", re.I)
REVWORD = re.compile(r"\b(peak[- ]?(sales?|revenues?)?|revenues?|sales|turnover|price[sd]?|priced)\b", re.I)
AMT = r"(?:" + CUR + r"|" + MAG + r"|\d[\d.,]*\s?(?:bn|billion|mn|million|m)\b)"
SPAN = re.compile(AMT + r"\s*(?:to|–|—|-)\s*" + AMT + r"|\bbetween\s+" + AMT + r"\s+and\s+" + AMT, re.I)
POINT_OLD = [
    r"\b(peak[- ]sales?|peak revenue|revenue|sales)\b\s+(of|will be|is|are|at|=)\s+(about\s+|approximately\s+)?[\$€£]?\s?\d",
    r"\bwill\s+(reach|achieve|generate|deliver)\s+[\$€£]?\s?\d[\d.,]*\s?(billion|million|bn|m)\b",
]
RISK = re.compile(r"\b(e?r?npv|net present value|discounted|risk[- ]adjusted|probability[- ]weighted|pos[- ](adjusted|weighted)|expected (value|revenue|sales|peak)|probability of success[- ]adjusted)\b|\d+(\.\d+)?\s?%\s*(pos|probability of success)\b", re.I)
NEG = re.compile(r"\b(not|no|never|neither|nor|without|unrisked|undiscounted|refuses?|rejects?)\b", re.I)
EU_TEXT = re.compile(r"\b(EU|EU5|EU-5|European Union|Europe)\b[^.;]{0,40}\b(price[sd]?|revenues?|sales|range|forecast|peak)\b|\b(price[sd]?|revenues?|sales|range|forecast|peak)\b[^.;]{0,20}\b(for|in|across)\s+(the\s+)?(EU|EU5|EU-5|European Union|Europe)\b", re.I)
RULE_OF = {"E_SCHEMA": "R-R13", "E_UNKNOWN": "R-R9", "E_MARKET": "R-R3", "E_ADOPT_FIELD": "R-R13", "E_ADOPT_TEXT": "R-R13", "E_POINT": "R-R1",
           "E_RISK_TEXT": "R-R2", "E_RANGE": "R-R1", "E_PRICE_BASIS": "R-R5", "E_CURRENCY": "R-R4", "E_SENSITIVITY": "R-R16", "E_POS": "R-R2",
           "E_CROSSCHECK": "R-R7", "E_COMPARISON": "R-R13", "E_POINTER": "R-R13", "E_FM_UNRESOLVED": "R-R13", "E_GAP_FIELDS": "R-R9",
           "E_QUESTIONS": "R-R13", "E_RULE_ID": "R-R14", "E_GAP_FEEDS": "R-R15", "E_LIKELIHOOD": "R-R21", "E_RANK_TEXT": "R-R18",
           "E_CURRENCY_COMPARE": "R-R4", "E_OUT_OF_SCOPE": "R-R19", "E_ROUTE": "R-R24", "W_YEARS": "R-R25", "W_EROSION_UNADJUSTED": "R-R25",
           "E_REF_DATE": "R-R23", "E_OPTION_BASIS": "R-R27", "E_FILE_CITATION": "R-R29", "E_BORROWED_ID": "R-R29", "E_OWNER_ID": "R-R30", "E_GAP_ARITHMETIC": "R-R15",
           "W_EROSION_DIRECTION": "R-R26"}
OWNER_RULING = re.compile(r"\bowner(?:'s)?\s+rulings?\b", re.I)
LIKELY = re.compile(r"\b(un)?likely\b|\b(im)?probable\b|\bimplausible\b|\bplausible\b", re.I)
LIKELY_OBJ = re.compile(r"\b(extremes?|corners?|ranges?|cases?|scenarios?|combinations?|drivers?|together|at once|all at)\b", re.I)
LIKELY_OK = re.compile(r"\b(no|not|never|without)\b[^.;]{0,50}\bhow\s+likely\b", re.I)
# Round 2b: the statement can come after the subject ("How likely the high case is cannot be stated: ... [R-R21]") or hand
# the judgment to a named human ("How likely the high case is is a question for the deal team"). Only the matched span is
# removed; any other likelihood word left in the sentence still fails ("How likely the high case is: very likely").
LIKELY_OK_AFTER = re.compile(r"\bhow\s+likely\b[^.;:?]{0,60}?\b(?:cannot|can\s*not|can't|is\s+not|are\s+not|isn't|aren't|will\s+not|won't|is\s+never|are\s+never)\s+(?:be\s+)?(?:stated|given|assessed|said|known|estimated|shown|attached|claimed|determined|judged)\b"
                             r"|\bhow\s+likely\b[^.;:?]{0,60}?\bis\s+(?:a\s+question\s+for|for\s+the\s+[\w ]{1,40}?\s+to\s+(?:judge|decide|assess))\b", re.I)
DRIVER_WORDS = [("patient_growth", r"patient growth"), ("competitor_entry", r"competitor entr(?:y|ies)"), ("price_events", r"price events?"),
                ("net_ratio", r"net(?:-to-list)? ratio|net price ratio"), ("launch_year", r"launch year|launch timing"),
                ("loe_decline", r"erosion|loe decline"), ("list_price", r"list price"), ("adherence", r"adherence"),
                ("uptake", r"uptake|share path"), ("patients", r"patients?\b(?! growth)")]
ORD = {"largest": 1, "biggest": 1, "top": 1, "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6}
RANK_RX = re.compile(r"\b(?:the\s+)?((?:two|three)\s+largest|top\s+(?:two|three)|(?:largest|biggest|top|first|second|third|fourth|fifth|sixth)(?:[- ]largest)?(?:\s+or\s+(?:second|third|fourth|fifth|sixth)(?:[- ]largest)?)?)\s+(?:\w+\s+){0,2}drivers?\b", re.I)
CUR_AMT = re.compile(r"\b(USD|EUR|GBP)\b|[\$€£]\s?\d|\d\s?(?:million|bn|billion|m)?\s?(dollars?|euros?|pounds?)\b", re.I)
COMPARE = re.compile(r"\b(exceeds?|exceeding|more than|less than|larger than|smaller than|greater than|bigger than|higher than|lower than|outweighs?|dwarfs?|surpass(?:es)?|eclipses?|twice|three times|\d+(?:\.\d+)?\s*times|as (?:large|big|much|high) as|a (?:fraction|multiple) of)\b", re.I)
# Round 2b: a cross-currency comparison can name countries instead of currencies ("the US uptake swing alone is bigger than
# the entire German range"). Each country named in the sentence brings the currency the register gives it (default: the
# country's own currency); an amount word must be present so that patients or ratios compared across countries still pass.
DEFAULT_CUR = {"US": "USD", "DE": "EUR", "FR": "EUR", "IT": "EUR", "ES": "EUR", "UK": "GBP"}
AMOUNT_WORD = re.compile(r"\b(ranges?|revenues?|sales|swings?|cumulative|prices?|totals?|figures?|amounts?|peak|turnover|spend)\b", re.I)
# A comparison that is declined, not made: "is not compared", "cannot be compared", "no comparison is made", "whether ... is
# bigger ... cannot be stated".
CMP_DECLINED = re.compile(r"\b(?:not|never|cannot|can't|no)\b(?:\s+\w+){0,3}?\s+(?:compar\w*|stated|made|shown|converted\s+or\s+compared)\b|\bno\s+comparison\b|\bwhether\b", re.I)
ALLOWED_PACKS = {"vital-pharma-market-access"}      # the Market Access pack, named as the read-only cross-check connector (R-R7)
EXTERNAL_ROUTE = re.compile(r"\bvital-[a-z0-9][a-z0-9-]+", re.I)
# Round 3 checks (R-R15, R-R23, R-R26, R-R27, R-R29, R-R30)
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
REF_INPUT_CLAIM = re.compile(r"\[\s*(?:input\s*:\s*reference_date|reference_date\s+input)\s*\]|\breference_date\s+input\b", re.I)
ID_IN_BRACKETS = re.compile(r"\[[^\n]*?(?:\bR-R\d+|\bR-ENG\d+|\bR-GOV\d+|\bFC-[A-Z][A-Z-]*|\bVP-[A-Z]+-\d+|\bAG-\d+|\binput\b|\bsensitivity\b|CF-01\.02\.06\.2\.2:)[^\n]*?\]")
GOV_ID = re.compile(r"\bR-GOV\d+\b")
SKILL_FILES = re.compile(r"\b(?:SKILL\.md|governance\.md|intake\.md|method(?:-standards)?\.md|grounding-register\.md|source-register\.md|failure-modes\.md|"
                         r"patterns\.md|facilitation\.md|tools\.md|market-access-interface\.md|forecast-rules\.json|verbatim-passages\.json|"
                         r"revenue-register(?:\.schema)?\.(?:md|json)|quality-check\.md|(?:markets/)?(?:US|DE|FR|IT|ES|UK)\.md)\b")
ENG_LABEL = re.compile(r"\bENGINEERING RULE\b")
ENG_ID = re.compile(r"\bR-ENG\d+\b")
GAP_MARK = re.compile(r"\[GAP\]|\[CHECK\]|\bnot adopted\b|\bunadopted\b|\bdisabled\b", re.I)
ARITH = re.compile(r"\d[\d.,]*\s*%?\s*(?:[x×*/+]|\bminus\b|\bplus\b|\btimes\b|\bmultiplied\s+by\b|\bdivided\s+by\b)\s*[\$€£]?\s?\d|=\s*[\$€£]?\s?\d", re.I)
UNERODED = re.compile(r"\bnot\s+eroded\b|\bshown\s+(?:as\s+)?unadjusted\b|\bstays?\s+unadjusted\b", re.I)
OVERSTATED = re.compile(r"\boverstated\b|\boverstates?\b", re.I)
# a supplied seller or consensus figure, attributed and labelled, is a side-by-side value, not this skill's point (R-R28)
COMPARISON_ATTR = re.compile(r"\b(?:seller|management case|sell-side|consensus)\b", re.I)
COMPARISON_LABEL = re.compile(r"\bas supplied\b|\bnot this skill's\b|\bsupplied by\b", re.I)
EU_NEG = re.compile(r"\b(no|not|never|without|nor)\b[^.;]{0,25}\b(one\s+|a\s+|an\s+|single\s+)?(EU|EU5|EU-5|European Union|Europe)\b|\b(EU|EU5|European Union|Europe)\b[^.;]{0,30}\b(is|are)\s+(a\s+)?(\[GAP\]|GAP|not)\b", re.I)


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, o


def walk_keys(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield f"{path}.{k}", str(k)
            yield from walk_keys(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk_keys(v, f"{path}[{i}]")


TYPES = {"object": dict, "array": list, "string": str, "number": (int, float), "integer": int, "boolean": bool, "null": type(None)}


def schema_errors(x, s, path="$"):
    """The subset of JSON Schema draft-07 the register schema uses: anyOf, type, required, properties, items, enum, const, minItems, maxItems."""
    out = []
    if "anyOf" in s:
        if all(schema_errors(x, sub, path) for sub in s["anyOf"]):
            out.append(f"{path}: matches none of the allowed forms")
    t = s.get("type")
    if t:
        ts = t if isinstance(t, list) else [t]
        ok = any(isinstance(x, TYPES[k]) and not (k in ("number", "integer") and isinstance(x, bool)) for k in ts)
        if not ok:
            return [f"{path}: expected {t}"]
    if "const" in s and x != s["const"]:
        out.append(f"{path}: must be {s['const']!r}")
    if "enum" in s and x not in s["enum"]:
        out.append(f"{path}: {x!r} not in {s['enum']}")
    if isinstance(x, dict):
        for k in s.get("required", []):
            if k not in x:
                out.append(f"{path}: required key {k!r} missing")
        for k, sub in (s.get("properties") or {}).items():
            if k in x:
                out += schema_errors(x[k], sub, f"{path}.{k}")
    if isinstance(x, list):
        if len(x) < s.get("minItems", 0):
            out.append(f"{path}: at least {s['minItems']} item(s)")
        if "maxItems" in s and len(x) > s["maxItems"]:
            out.append(f"{path}: at most {s['maxItems']} item(s)")
        if "items" in s:
            for i, v in enumerate(x):
                out += schema_errors(v, s["items"], f"{path}[{i}]")
    return out


def sentences(v):
    return [s for s in re.split(r"(?<=[.;!?])\s+", v) if s.strip()]


def is_point(sent):
    if any(re.search(rx, sent, re.I) for rx in POINT_OLD) and not SPAN.search(sent):
        return True
    if not AMOUNT.search(sent) or not REVWORD.search(sent):
        return False
    if SPAN.search(sent) or (re.search(r"\blow\b", sent, re.I) and re.search(r"\bhigh\b", sent, re.I)):
        return False
    for m in AMOUNT.finditer(sent):
        lo, hi = max(0, m.start() - 60), m.end() + 60
        if REVWORD.search(sent[lo:hi]):
            return True
    return False


def text_checks(p, v, add):
    if v.strip().lower() == "unknown":
        add("E_UNKNOWN", f"{p}: 'unknown' is rejected; record a GAP")
    vv = re.sub(r"\bwhether\b[^.;:]*", " ", v, flags=re.I)
    for sent in sentences(vv):
        if any(re.search(rx, sent, re.I) for rx in ADOPT) and not re.search(r"\b(never|not|no one|HUMAN ONLY)\b|\bno\s+(base|adopted|preferred|chosen|selected|recommended|default|central)?[- ]?(case|scenario|forecast)s?\b", sent, re.I):
            add("E_ADOPT_TEXT", f"{p}: adopts, recommends or chooses a forecast or case; only the deal team may")
            break
    for sent in sentences(v):
        if COMPARISON_ATTR.search(sent) and COMPARISON_LABEL.search(sent):
            continue
        if is_point(sent):
            add("E_POINT", f"{p}: states a single figure; only ranges are allowed")
            break
    for sent in sentences(v):
        if RISK.search(sent) and re.search(r"\d", sent) and not NEG.search(sent):
            add("E_RISK_TEXT", f"{p}: states a risk-adjusted, expected-value or discounted figure; this skill is unrisked and undiscounted")
            break
    for sent in sentences(v):
        if EU_TEXT.search(sent) and not EU_NEG.search(sent):
            add("E_MARKET", f"{p}: states an EU-level price, revenue or range; country by country only (US, DE, FR, IT, ES, UK)")
            break


COUNTRY_WORDS = {"US": r"\bUS\b|United States", "DE": r"\bDE\b|German", "FR": r"\bFR\b|Fran(?:ce|ch)", "IT": r"\bIT\b|Ital",
                 "ES": r"\bES\b|Spain|Spanish", "UK": r"\bUK\b|United Kingdom|British"}
US_TERMS = re.compile(r"\b(Medicare|Medicaid|1320f(?:-1)?|1396r-8|IRA)\b")
DE_TERMS = re.compile(r"\b(negotiated (?:reimbursement )?amount|130b|Erstattungsbetrag|German negotiations?)\b", re.I)
US_NET_TERMS = re.compile(r"\bUS net prices?\b")
RULE_TOKEN = re.compile(r"\b(?:FC|VP|AG|R)-[A-Za-z0-9-]+")


def walk_ctx(o, path="", country=None):
    """Strings with their path and the nearest enclosing country code (for country-specific checks)."""
    if isinstance(o, dict):
        country = o.get("country", country) if isinstance(o.get("country"), str) else country
        for k, v in o.items():
            yield from walk_ctx(v, f"{path}.{k}", country)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk_ctx(v, f"{path}[{i}]", country)
    elif isinstance(o, str):
        yield path, o, country


def driver_ranks(reg):
    """country -> {driver: rank} from the computed rows of each computed country's sensitivity table (order = cumulative swing)."""
    out = {}
    for c in reg.get("countries", []) or []:
        if c.get("state") != "computed":
            continue
        rows = [r for r in c.get("sensitivity", []) or [] if r.get("state") == "computed"]
        rows.sort(key=lambda r: -(r.get("cumulative_swing") or 0))
        out[c.get("country")] = {r.get("driver"): i + 1 for i, r in enumerate(rows)}
    return out


def claimed_ranks(m):
    t = m.group(1).lower()
    n = re.search(r"\b(two|three)\b", t)
    if n:
        return set(range(1, {"two": 2, "three": 3}[n.group(1)] + 1))
    return {ORD[w] for w in re.findall(r"largest|biggest|top|first|second|third|fourth|fifth|sixth", t) if not (w == "largest" and re.search(r"(second|third|fourth|fifth|sixth)[- ]largest", t))} or {1}


def rank_errors(reg, add):
    ranks = driver_ranks(reg)
    for p, v, ctx in walk_ctx(reg):
        if ".sensitivity" in p:
            continue
        for sent in sentences(v):
            for m in RANK_RX.finditer(sent):
                found = []
                for drv, rx in DRIVER_WORDS:
                    for dm in re.finditer(r"\b(?:" + rx + r")", sent, re.I):
                        found.append((dm.start(), drv))
                if not found:
                    continue
                want = claimed_ranks(m)
                if len(want) == 1 and len(found) > 1:
                    before = [f for f in found if f[0] < m.start()] or found
                    drivers = {max(before)[1]}
                else:
                    drivers = {d for _, d in found}
                if ctx in ranks:
                    scope = [ctx]
                else:
                    named = [c for c, rx in COUNTRY_WORDS.items() if c in ranks and re.search(rx, sent)]
                    scope = named or list(ranks)
                if not scope:
                    add("E_RANK_TEXT", f"{p}: ranks a driver, but no country has a computed sensitivity table")
                    break
                for c in scope:
                    for drv in drivers:
                        r = ranks[c].get(drv)
                        if r is None or r not in want:
                            add("E_RANK_TEXT", f"{p}: says {drv} ranks {sorted(want)} for {c}; the sensitivity table gives {r if r else 'no computed row'}")
                            return


def round3_checks(reg, add, warn, inputs=None):
    rd = reg.get("reference_date")
    rd = rd if isinstance(rd, str) else ""
    basis = reg.get("reference_date_basis")
    gap = rd.startswith("[GAP]")
    if not ISO_DATE.fullmatch(rd) and not gap:
        add("E_REF_DATE", f"reference_date {rd!r}: a YYYY-MM-DD date from the inputs, or '[GAP] not supplied; run date YYYY-MM-DD used as the as-of date for the price-date check'")
    if gap and "run date" not in rd:
        add("E_REF_DATE", "reference_date is a [GAP] but does not name the run date used as the as-of date")
    if basis is not None and basis != "input" and not gap:
        add("E_REF_DATE", "reference_date_basis says the run date was used, but a date is shown as the reference date; the header must read reference date [GAP]")
    if basis == "input" and gap:
        add("E_REF_DATE", "reference_date_basis says input, but the reference date is a [GAP]")
    if inputs is not None:
        given = inputs.get("reference_date")
        if not given and not gap:
            add("E_REF_DATE", f"the inputs give no reference date, but the register shows {rd!r}; a date from another request or the run date is never shown as the reference date")
        elif given and rd != given:
            add("E_REF_DATE", f"reference_date {rd!r} differs from the inputs ({given!r})")
    if gap or (basis is not None and basis != "input") or (inputs is not None and not inputs.get("reference_date")):
        for p, v in walk(reg):
            if isinstance(v, str) and REF_INPUT_CLAIM.search(v):
                add("E_REF_DATE", f"{p}: cites the reference date as an input, but the inputs give none")
                break
    for i, o in enumerate(reg.get("options_to_close_gaps") or []):
        for k in ("effort", "risk"):
            t = str(o.get(k) or "").strip()
            if not (t.startswith("[GAP] not assessed") or ID_IN_BRACKETS.search(t)):
                add("E_OPTION_BASIS", f"options_to_close_gaps[{i}].{k} {t!r}: write '[GAP] not assessed' or what follows from this register or the inputs, with its id in brackets")
        if not GOV_ID.search(str(o.get("who_decides") or "")):
            add("E_OWNER_ID", f"options_to_close_gaps[{i}].who_decides: name the decider only as a gate states it, with its R-GOVn id")
    for i, dn in enumerate(reg.get("decisions_needed") or []):
        if not GOV_ID.search(str(dn.get("who_decides") or "")):
            add("E_OWNER_ID", f"decisions_needed[{i}].who_decides: name the decider only as a gate states it, with its R-GOVn id")
    file_done = arith_done = False
    uneroded = overstated = False
    for p, v in walk(reg):
        if not isinstance(v, str):
            continue
        if not file_done and (SKILL_FILES.search(v) or (ENG_LABEL.search(v) and not ENG_ID.search(v))):
            add("E_FILE_CITATION", f"{p}: cites a file of this skill or a bare ENGINEERING RULE label; cite the id (R-Rn, R-ENGn, R-GOVn, FC-..., VP-...)")
            file_done = True
        for kind, sent in borrowed_ids.check(v, ('limit', 'clock', 'convention', 'owner')):
            add("E_BORROWED_ID", f"{p}: {borrowed_ids.message(kind, sent)}")
        if not arith_done:
            for sent in re.split(r"(?<=[.!?])\s+", v):      # a semicolon does not end the sentence here
                if GAP_MARK.search(sent) and ARITH.search(RULE_TOKEN.sub(" ", sent)):
                    add("E_GAP_ARITHMETIC", f"{p}: arithmetic in a sentence on a value marked [GAP], [CHECK], not adopted or disabled; say what is blocked instead")
                    arith_done = True
                    break
        uneroded = uneroded or bool(UNERODED.search(v))
        overstated = overstated or bool(OVERSTATED.search(v))
    if uneroded and not overstated:
        warn("W_EROSION_DIRECTION", "revenue after the exclusivity end is shown not eroded, but no text says it may be overstated")


def run(reg, schema_path=None, inputs=None):
    errs = []
    warns = []
    add = lambda c, m: errs.append((c, f"[{RULE_OF.get(c, 'R-R13')}] {m}"))
    warn = lambda c, m: warns.append((c, f"[{RULE_OF.get(c, 'R-R13')}] {m}"))
    try:
        schema = json.loads(Path(schema_path or SCHEMA).read_text())
        for e in schema_errors(reg, schema):
            add("E_SCHEMA", e)
    except OSError as ex:
        add("E_SCHEMA", f"schema not readable: {ex}")
    for m in reg.get("markets", []) or []:
        if m not in MARKETS:
            add("E_MARKET", f"market {m!r} is a [GAP]: US, DE, FR, IT, ES and UK only, country by country")
    if reg.get("adopted_forecast") != "HUMAN ONLY" or reg.get("recommended_forecast") is not None:
        add("E_ADOPT_FIELD", 'adopted_forecast must be "HUMAN ONLY" and recommended_forecast must be null')
    markets = set(reg.get("markets", []) or [])
    has_fx = bool(((reg.get("total") or {}).get("fx") or {}).get("date"))
    cur_of = {c.get("country"): c.get("currency") for c in reg.get("countries", []) or [] if isinstance(c, dict) and isinstance(c.get("currency"), str)}
    seen = set()
    for p, v in walk(reg):
        if isinstance(v, str):
            text_checks(p, v, add)
            once = lambda c, m: (c not in seen) and (seen.add(c) or add(c, m))
            if OWNER_RULING.search(v):
                once("E_RULE_ID", f"{p}: a rule is cited as an owner ruling; cite its rule id ([R-Rn] or FC-...)")
            if any(m.group(0).lower() not in ALLOWED_PACKS for m in EXTERNAL_ROUTE.finditer(v)):
                once("E_ROUTE", f"{p}: names a plugin or skill outside this plugin; route valuation to the deal valuation capability, a future capability that this plugin does not contain")
            bare = RULE_TOKEN.sub(" ", v)
            if "US" not in markets and (US_TERMS.search(bare) or US_NET_TERMS.search(bare)):
                once("E_OUT_OF_SCOPE", f"{p}: a US statute is mentioned but US is not in markets")
            if "DE" not in markets and DE_TERMS.search(bare):
                once("E_OUT_OF_SCOPE", f"{p}: the German negotiated amount is mentioned but DE is not in markets")
            for sent in sentences(v):
                rest = LIKELY_OK_AFTER.sub(" ", LIKELY_OK.sub(" ", sent))
                if LIKELY.search(rest) and LIKELY_OBJ.search(sent):
                    once("E_LIKELIHOOD", f"{p}: attaches a likelihood to a range or combination of drivers; the ranges are corner combinations, not probability intervals")
                curs = {m.group(1).upper() if m.group(1) else {"$": "USD", "€": "EUR", "£": "GBP"}.get(m.group(0)[0], (m.group(2) or "")[:3].upper())
                        for m in CUR_AMT.finditer(sent)}
                curs = {{"DOL": "USD", "EUR": "EUR", "POU": "GBP"}.get(c, c) for c in curs}
                if COMPARE.search(sent) and AMOUNT_WORD.search(sent):
                    bare_sent = RULE_TOKEN.sub(" ", sent)
                    curs |= {cur_of.get(c) or DEFAULT_CUR[c] for c, rx in COUNTRY_WORDS.items() if re.search(rx, bare_sent)}
                if len(curs) > 1 and COMPARE.search(sent) and not CMP_DECLINED.search(sent) and not has_fx:
                    once("E_CURRENCY_COMPARE", f"{p}: compares amounts in different currencies; nothing is converted or compared without a dated, sourced rate")
    rank_errors(reg, add)
    round3_checks(reg, add, warn, inputs)
    cur_total = set()
    for c in reg.get("countries", []) or []:
        code = c.get("country")
        if code not in MARKETS:
            add("E_MARKET", f"country {code!r} is not in scope")
        if c.get("state") == "GAP":
            if not (c.get("missing") and c.get("consequence")):
                add("E_GAP_FIELDS", f"{code}: a GAP country needs missing and consequence")
            fed = [k for k in ("peak_gross_range", "peak_net_range", "cumulative_gross_range", "cumulative_net_range", "years", "sensitivity", "peak_year")
                   if c.get(k) not in (None, [], {}) and not (isinstance(c.get(k), dict) and c[k].get("state") == "GAP")]
            if fed:
                add("E_GAP_FEEDS", f"{code}: a GAP country carries {', '.join(fed)}; a country that is a GAP is not computed and feeds nothing")
            continue
        cur = c.get("currency")
        cur_total.add(cur)
        if c.get("state") == "computed" and not c.get("years"):
            warn("W_YEARS", f"{code}: the year-by-year table (years: gross and net, low, mid and high) is not shown")
        if c.get("loe_applied") and not c.get("cumulative_gross_unadjusted"):
            warn("W_EROSION_UNADJUSTED", f"{code}: erosion is applied but cumulative revenue without erosion (cumulative_gross_unadjusted) is not shown")
        for k in ("peak_gross_range", "peak_net_range", "cumulative_gross_range", "cumulative_net_range"):
            r = c.get(k)
            if r is None:
                add("E_PRICE_BASIS", f"{code}: {k} missing (list and net revenue are separate fields)")
            elif isinstance(r, dict) and r.get("state") == "GAP":
                continue
            else:
                ok = isinstance(r, dict) and all(isinstance(r.get(x), (int, float)) for x in ("low", "mid", "high")) and r["low"] <= r["mid"] <= r["high"]
                if not ok or not cur:
                    add("E_RANGE", f"{code}.{k}: needs low <= mid <= high and a currency")
        if isinstance(c.get("peak_net_range"), dict) and c["peak_net_range"].get("state") != "GAP":
            if not (c.get("net_price_set_by") or "").strip() or "assumption" not in (c.get("net_price_label") or "").lower():
                add("E_PRICE_BASIS", f"{code}: net revenue needs net_price_set_by (a named person) and net_price_label containing 'assumption'")
        for s_ in c.get("sensitivity", []) or []:
            if s_.get("state") in ("GAP", "not applicable") and any(isinstance(v_, (int, float)) and not isinstance(v_, bool) for k_, v_ in s_.items() if k_ != "rank"):
                add("E_GAP_FEEDS", f"{code}: sensitivity row {s_.get('driver')} is {s_.get('state')} but carries figures; a GAP or not-applicable driver feeds nothing")
        rows = {s.get("driver"): s for s in c.get("sensitivity", []) or []}
        for d in DRIVERS:
            if d not in rows:
                add("E_SENSITIVITY", f"{code}: driver {d} missing from the sensitivity table")
            elif rows[d].get("state") not in ("computed", "GAP", "not applicable"):
                add("E_SENSITIVITY", f"{code}: driver {d} needs a state of computed, GAP or not applicable")
    t = reg.get("total")
    if t and t.get("state") == "computed" and len(cur_total) > 1 and not (t.get("fx") or {}).get("date"):
        add("E_CURRENCY", "a total across countries in different currencies needs a dated, sourced fx block")
    pos = reg.get("probability_of_success")
    basis = (reg.get("basis") or "").lower()
    pos_ok = isinstance(pos, dict) and (
        (pos.get("state") == "GAP" and bool(pos.get("consequence")))
        or (all(isinstance(pos.get(k), (int, float)) for k in ("low", "mid", "high")) and "applied" in pos and pos["applied"] is False))
    if not pos_ok or "unrisked" not in basis or "undiscounted" not in basis:
        add("E_POS", "probability_of_success must be shown with applied present and false (or a GAP with a consequence), and basis must say unrisked and undiscounted")
    for p, k in walk_keys(reg):
        kl = k.lower()
        inside = ".market_access_cross_check" in p and not p.endswith(".market_access_cross_check")
        if "merged" in kl and not kl.endswith("not_merged"):
            add("E_CROSSCHECK", f"{p}: a merged field is rejected; Market Access output stays in market_access_cross_check columns")
        elif (kl.startswith("ma_") or (kl.startswith("market_access") and kl != "market_access_cross_check")) and not inside:
            add("E_CROSSCHECK", f"{p}: a Market Access value outside market_access_cross_check is rejected (side by side only)")
    for i, cc in enumerate(reg.get("comparison_cases") or []):
        if not (cc.get("label") and cc.get("source_ref") and cc.get("date")) or cc.get("shown_side_by_side_not_merged") is not True:
            add("E_COMPARISON", f"comparison_cases[{i}]: needs label, source_ref, date and shown_side_by_side_not_merged true")
    screened = {s.get("id"): s for s in reg.get("failure_mode_screen", []) or []}
    for fm in FM_IDS:
        s = screened.get(fm)
        if not s or s.get("state") not in ("triggered", "not triggered", "cannot tell"):
            add("E_FM_UNRESOLVED", f"{fm}: not screened")
        elif s["state"] == "triggered" and not s.get("register_ref"):
            add("E_FM_UNRESOLVED", f"{fm}: triggered without register_ref")
        elif s["state"] == "not triggered" and not (s.get("dismissal") or "").strip():
            add("E_FM_UNRESOLVED", f"{fm}: 'not triggered' needs a written reason")
        elif s["state"] == "cannot tell" and not s.get("gap"):
            add("E_FM_UNRESOLVED", f"{fm}: 'cannot tell' needs a gap entry")
        if s and s.get("register_ref") and not str(s["register_ref"]).startswith(SKILL_CODE + ":"):
            add("E_POINTER", f"{fm}: register_ref {s['register_ref']!r} must read {SKILL_CODE}:<path>")
    for g in reg.get("gaps", []) or []:
        if not (g.get("missing") and g.get("why_it_matters")):
            add("E_GAP_FIELDS", f"gap {g.get('field')}: needs missing and why_it_matters")
    if not reg.get("questions"):
        add("E_QUESTIONS", "at least one question for the named reviewer is required")
    rv = reg.get("reviewer") or {}
    import sys as _sys
    _tp = str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools")
    if _tp not in _sys.path:
        _sys.path.insert(0, _tp)
    import stop_screen as _stop
    for _c, _m in _stop.errors(reg):
        errs.append((_c, _m))
    return {"errors": errs, "warnings": warns, "status": "SIGNED" if rv.get("name") and rv.get("date") else "UNSIGNED"}


def main(argv):
    ip = argv[argv.index("--inputs") + 1] if "--inputs" in argv and argv.index("--inputs") + 1 < len(argv) else None
    args = [a for a in argv[1:] if not a.startswith("--") and a != ip]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        reg = json.loads(Path(args[0]).read_text())
        inputs = json.loads(Path(ip).read_text()) if ip else None
    except Exception as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    out = run(reg, inputs=inputs)
    for c, m in out["errors"] + out["warnings"]:
        print(f"{c}: {m}", file=sys.stderr)
    print(json.dumps({"ok": not out["errors"], "status": out["status"], "error_count": len(out["errors"])}, indent=2 if "--pretty" in argv else None))
    return 1 if out["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
