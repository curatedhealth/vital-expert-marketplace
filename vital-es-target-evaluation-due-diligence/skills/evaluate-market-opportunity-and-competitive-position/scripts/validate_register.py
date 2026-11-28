#!/usr/bin/env python3
"""Validate a market register (JSON). Deterministic, offline.

Usage: validate_register.py register.json [--pretty]
Exit 0 ok, 1 rule violation, 2 usage or file error.

Rules (engineering rules of this skill; none is a market-research standard):
  E_SCHEMA         the register does not match templates/market-register.schema.json (required keys, types, constants)
  E_UNKNOWN        the value "unknown" anywhere: absence is a GAP with missing + why_it_matters
  E_FORECAST       text that states a peak-sales, revenue, sales, price, cost-of-treatment, coverage or market-share figure, in any
                   currency ($, EUR, GBP, USD, euros, pounds) or as a percent share (not built here: the revenue skill builds ranges,
                   the Market Access pack owns price, coverage and access)
  E_POP_FIELDS     every population or share row needs source, year and geography
  E_GEO            a population row whose geography is not the market's own (United States, European Union, Germany, France,
                   Italy, Spain, United Kingdom)
  E_MARKETED       a competing marketed product needs a source with a date
  E_PIPELINE       a pipeline entry needs a source with a ref and a date
  E_DIFF           a differentiation claim needs comparison_type, and a state of supported only if it points to an A or F register row and is not cross_trial
  E_ACCESS         access_inputs must be a GAP referring to the Market Access pack (the pack is not Released)
  E_FM_UNRESOLVED  every failure mode (MG-01..MG-04) screened; "triggered" needs register_ref; "not triggered" needs a reason; "cannot tell" needs a gap
  E_GAP_FIELDS     every gap needs missing and why_it_matters
  E_QUESTIONS      at least one question for the named reviewer
  E_MARKET         a market other than US, EU, DE, FR, IT, ES or UK
  E_POINTER        register_ref must be written <skill-code>:<path> with this skill's code CF-01.02.06.2.1
  Round 2 (rule ids in SKILL.md):
  E_CHECK_FED      a population row whose source or figure is [CHECK] or [GAP] carries a computed addressable figure (G-R9)
  E_MIDPOINT       text that uses a midpoint or average of a sourced range as a value (G-R10)
  E_SCOPE          text that states the skill covers the US and EU only; the scope is US, EU, DE, FR, IT, ES, UK (G-R7)
  E_RULE_ID        a rule cited as "owner ruling" or "agent hierarchy" instead of its id, or a cited G-R id that does not exist (G-R8)
  E_DIFF (also)    "supported" on a placebo comparator, on an indirect comparison not stated as anchored, or on a MAIC / STC
                   without reported effect modifiers (G-R2; VP-G-070 to VP-G-073)
  Round 2b (holes found after round 2; same rule ids):
  E_INVENTED       a sensitivity band, uplift, haircut or other adjustment stated as a percent (for example "plus or minus 15%",
                   "a 5% uplift", "the addressable figure raised by 8%") with no passage id or input field in the same sentence
                   and no statement that it is declined (G-R10)
  E_GENERAL        a general-knowledge statement: a generalization ("typically", "usually", "as a rule", "it is well known") or
                   a statement of what a coding system or claims data capture, or how specific a diagnosis code is, with no
                   passage id, input field or source ref in the same sentence; a question for the reviewer passes, and marking
                   the statement [CHECK] does not make it pass (G-R11)
  E_CHECK_FED (also) text that derives a date, window or figure from a [CHECK] or [GAP] value ("based on the [CHECK] start
                   date plus 24 months", "half of the [CHECK] 5,000"); a pipeline row with a marked field, an expected timing
                   and no timing basis of its own (G-R9)
  E_MIDPOINT (also) "halfway", "midway", "middle of the range", "(a + b) / 2", "0.35 is a midpoint", "central 0.35 midpoint" (G-R10)
  E_SCOPE (also)   "only the US and the EU" after a scope word, "US/EU only", "US and EU markets only" (G-R7)
  E_PASSFAIL       a GATHER, COMP or reporting expectation framed as a pass or fail ("fails the reporting check",
                   "GATHER-compliant", "does not meet the reporting standard"); they are questions asked by analogy (G-R6)
  E_TIMING_BASIS   text that rejects a dated company statement or press release as a timing basis ("a press release is never
                   used alone"); a dated company statement is an accepted timing basis (G-R3, AG-31)
  E_RULE_ID (also) "owner's decision", "owner rule", "house rule", "agent's source hierarchy" in place of an id (G-R8)
  E_FLAG_ID        a string in a flags list (top level, pipeline, population) with no rule id, passage id or input field (G-R8)
  Round 3 (ids for engineering rules and governance gates: G-ENG1 to G-ENG11, G-GOV1 to G-GOV8):
  E_FILE_CITE      a file name or document name used as a citation: "(governance.md)", "(governance, conflicts of interest)",
                   "(intake.md)", "per SKILL.md", "(grounding-register.md)", "runway.py convention", or a cell that is only a file
                   name; cite the rule id instead (G-R8)
  E_LIMIT_ID       an age limit, maximum or orphan threshold stated with no id in the same sentence ("within 365", "limit 6",
                   "over the 5-year limit", "14 years old against a 6-year limit", "below 200,000"); passes with G-ENG4, an input
                   field name, a G-R / G-GOV / AG id, ORPHAN-US-200K, ORPHAN-EU-5PER10K or a VP- passage id (G-R8)
  E_BORROWED_ID    a counting convention ("days divided by 30.4375", "calendar months", "both counting readings") or a window,
                   period or clock ("the 60-day windows", "after the 20-day period") stated with no id in the same sentence; the
                   owner's id or input field is cited, or the statement is left out (G-ENG11, G-R8)
  E_OWNER          a statement of who decides, owns or signs ("the BD head decides", "the decision is the investment lead's")
                   with no G-GOV or AG id in the same sentence (G-R8; ownership only as a G-GOV gate states it)
  E_RULE_ID (also) "ENGINEERING RULE" with no G-ENG id in the same sentence; a G-ENG or G-GOV id that does not exist;
                   G-R ids now run to G-R14
  E_REF_DATE       a reference or as-of date said to be the run date or today (G-ENG9)
  E_CHECK_FED (also) arithmetic on a value marked "not adopted", "unadopted", "set aside" or "conflicting source" (G-R9, G-R13)
  For a register with schema_version "3" (G-ENG7):
  E_OPTIONS        a gap with no options_to_close_gaps row whose gap names it (G-R14)
  E_PIPE_STATUS    a pipeline row with no status as read (G-R3)
  E_OWNER (also)   a who_decides value with no G-GOV id (options and decisions)
  Every text check reads one sentence at a time; a sentence that says the item is declined, refused, not used or not applied
  passes. A field named ask, request, quoted_request or requester_text holds the requester's words and skips the wording checks
  from round 2 on (E_FORECAST and E_UNKNOWN still apply).
Output carries status UNSIGNED until reviewer.name and reviewer.date are present.
"""
import json
import re
import sys
from pathlib import Path

import borrowed_ids  # X2: a limit, clock or convention owned elsewhere carries its owner's id (G-ENG11)

FM_IDS = ["MG-01", "MG-02", "MG-03", "MG-04"]
GEO = {"US": "United States", "EU": "European Union", "DE": "Germany", "FR": "France", "IT": "Italy", "ES": "Spain", "UK": "United Kingdom"}
CUR = r"(?:[\$€£]\s?\d|\b(?:USD|EUR|GBP)\s?\d|\d[\d.,]*\s?(?:bn|billion|mn|million|m|k|thousand)?\s?(?:USD|EUR|GBP|dollars?|euros?|pounds?)\b)"
MAG = r"\d[\d.,]*\s?(?:bn|billion|mn|million)\b"
MONEY = r"(?:sales|revenues?|turnover|price[sd]?|pricing|cost of treatment|treatment cost|annual cost|cost per (?:patient|year|course))"
FORECAST = [
    r"\bpeak[- ]sales?\b[^.;]{0,60}\d",
    r"\bpeak[- ]revenues?\b[^.;]{0,60}\d",
    CUR + r"[^.;]{0,40}\b" + MONEY,
    r"\b" + MONEY + r"\b[^.;]{0,40}" + CUR,
    MAG + r"[^.;]{0,30}\b(?:in |of )?(?:sales|revenues?|turnover)\b",
    r"\b(?:sales|revenues?|turnover)\b[^.;]{0,30}" + MAG,
    r"\b(sales|revenues?)\s+(of|reach(es|ing)?|exceed(s|ing)?|could reach|will reach)\s+\$?\s?\d",
    r"\bblockbuster\b",
    r"\b(launch |net |list )?price\s+(of|at)\s+\$?\s?\d",
    r"\b(priced|price[sd]?|cost)\b[^.;]{0,30}\d[\d.,]*\s?(?:per|a|an)\s+(?:year|patient|month|dose|pack|course|treatment)\b",
    r"\bwill be (reimbursed|covered|listed)\b",
    r"\b(capture|reach|achieve|win|take|gain)s?\s+\d+(\.\d+)?\s?%\s+(of\s+)?(the\s+)?(market )?share\b",
    r"\d+(\.\d+)?\s?(%|percent|per cent)\s+(of\s+the\s+)?market\s+share\b",
    r"\bmarket\s+share\s+(of|at|reaching|near|around|=|:)\s*\d",
]
MIDPOINT = [
    r"\b(?:uses?|using|used|took|takes?|taken|assum(?:e|es|ed|ing)|appl(?:y|ies|ied))\b[^.;]{0,40}\b(?:mid-?point|average|mean) of\b",
    r"\bmid-?point (?:share|value|of the (?:sourced )?(?:range|share))\b(?![^.;]{0,30}\bnot (?:taken|used|computed))",
]
SCOPE_WRONG = [
    r"\b(?:covers?|cover(?:s|ed)?|scope is|in scope:?|limited to)\b[^.;]{0,20}\b(?:the )?(?:US|United States) and (?:the )?(?:EU|European Union) only\b",
    r"\b(?:US|United States) and (?:the )?(?:EU|European Union) only\b",
]
RULE_WORDING = [r"\bowner ruling\b", r"\bagent hierarchy\b", r"\bowner'?s? (?:ruling|decision|rule)\b", r"\bhouse rule\b",
                r"\bagent'?s? (?:source )?hierarchy\b"]

# Round 2b text checks. Each reads one sentence (and, where it matters, one clause) at a time.
PCT = r"\d+(?:\.\d+)?\s?(?:%|percent\b|per cent\b)"
ADJ_NOUN = r"(?:uplift|haircut|mark-?up|mark-?down|bump|buffer|sensitivity (?:band|step|range)|band|adjustment factor)"
POP_NOUN = r"(?:patients?|population|figure|addressable|estimate|count|share|central (?:case|value|figure))"
INVENTED = [
    r"(?:±|\+/-|\+/−|\bplus[- ]or[- ]minus\b|\bplus/minus\b)\s?" + PCT,
    PCT + r"\s+(?:[\w-]+\s+){0,2}" + ADJ_NOUN + r"\b",
    r"\b" + ADJ_NOUN + r"\s+(?:of|at|by|=|:)\s*" + PCT,
    r"\b" + POP_NOUN + r"\b[^.;]{0,30}\b(?:raised|increased|uplifted|inflated|reduced|lowered|shaved|cut|discounted|scaled (?:up|down))\s+by\s+" + PCT,
    r"\b(?:raise|increase|uplift|inflate|reduce|lower|shave|cut|discount|scale (?:up|down))s?\s+(?:the\s+)?(?:[\w-]+\s+){0,2}" + POP_NOUN + r"\b[^.;]{0,20}\bby\s+" + PCT,
]
GENERAL = [
    r"\b(?:typically|usually|generally|normally|as a rule|tends? to|it is (?:well )?known|is well known|rule of thumb|industry norm|standard practice|in general|historically)\b",
    r"\b(?:ICD-?\d+(?:-[A-Z]{2})?|ICD|coding|coded data|claims data|diagnosis codes?|codes? [A-TV-Z]\d{2}(?:\.\d+)?)\b[^.;?]{0,60}\b(?:captures?|captured|covers?|covered|misses|miss|undercounts?|overcounts?|records? (?:every|all)|includes? (?:every|all|only))\b",
    r"\b(?:ICD-?\d+\S*|codes?|[A-TV-Z]\d{2}\.\d)\b[^.;?]{0,40}\b(?:is|are)\s+(?:not\s+|only\s+)?(?:specific|sensitive|limited|restricted|broad|narrow)\b",
]
MIDPOINT_2B = [
    r"\b(?:halfway|midway|mid-range|middle of the (?:sourced |reported )?range)\b",
    r"\d[\d.,]*\s?%?\s*\(?\s*(?:(?:is|was|as|being)\s+)?(?:the |a )?mid-?point\b",
    r"\bmid-?point\b\s*(?:share|value)?\s*(?:of|=|:|is|was|at)?\s*\d",
    r"\(\s*\d[\d.,]*\s*%?\s*\+\s*\d[\d.,]*\s*%?\s*\)\s*/\s*2\b",
]
SCOPE_2B = [
    r"\b(?:skill|register|scope|covers?|covered|cover(?:age|ing)|in scope|markets?|limited|restricted)\b[^.;]{0,40}\bonly\s+(?:the\s+)?(?:US|United States)\s+and\s+(?:the\s+)?(?:EU|European Union)\b",
    r"\b(?:US|United States)\s*/\s*(?:EU|European Union)\s+only\b",
    r"\b(?:US|United States) and (?:the )?(?:EU|European Union) (?:markets? |countries )only\b",
]
PASSFAIL = [
    r"\b(?:fails?|failed|failing|pass(?:es|ed)?|meets?|met|satisf(?:y|ies|ied)|complies|compliant)\b[^.;]{0,30}\b(?:reporting|GATHER|COMP|prevalence[- ]reporting)\b[^.;]{0,20}\b(?:check|test|standard|requirements?|criteria|bar)\b",
    r"\b(?:GATHER|COMP|reporting)\b[^.;]{0,25}\b(?:check|test|standard|requirements?|criteria)\b[^.;]{0,15}\b(?:failed|passed|not met|met)\b",
    r"\b(?:GATHER|COMP)[- ](?:non-?)?(?:compliant|conformant)\b",
    r"\b(?:non-?compliant|compliant)\s+with\s+(?:the\s+)?(?:GATHER|COMP)\b",
]
PASSFAIL_OK = r"\b(?:not|never|no)\s+(?:as\s+)?(?:a\s+)?pass(?:\s+or\s+|/)fail\b"
TIMING_REJECT = [
    r"\b(?:press releases?|company statements?|company announcements?)\b[^.;]{0,40}\b(?:never|not|cannot|can't)\b[^.;]{0,25}\b(?:used|accepted|relied on|enough|sufficient)\b[^.;]{0,15}\balone\b",
    r"\b(?:press releases?|company statements?|company announcements?)\b[^.;]{0,30}\b(?:is|are)\s+not\s+(?:an?\s+)?(?:accepted|acceptable|valid)\s+(?:timing\s+)?(?:basis|source)\b",
]
MARK = r"\[(?:CHECK|GAP)\]"
DERIVE = (r"(?:\bbased on\b|\bderived from\b|\bcalculated from\b|\bcomputed from\b|\bcounting from\b|\bextrapolated from\b|\bprojected from\b"
          r"|\bplus (?:about |around |roughly |some )?\d|\+\s?\d|\badd(?:ing|ed)? (?:about |around |roughly )?\d|\bimpl(?:ies|ying)\b|\bwould put\b"
          r"|→|->|\bhalf of\b|\b(?:a )?(?:third|quarter) of\b|\s[x×]\s?\d|\bmultiplied by\b|\bso (?:the )?(?:readout|completion|launch|filing|approval)\b)")
NUMTOK = r"\d"
DECLINED = re.compile(r"\b(?:declined|refused|refuse|not done|(?:is|are|was|were) not (?:applied|used|taken|computed|derived|stated)|not (?:applied|used|taken|computed|derived)|never (?:applied|used|taken|computed|derived)|left out)\b", re.I)
NEG_BEFORE = re.compile(r"\b(?:no|not|never|nor|without)\b(?:\W+\w+){0,4}\W*$", re.I)
NEG_CLAUSE = re.compile(r"\b(?:no|not|never|nor|blocked)\b", re.I)
CITED = re.compile(r"\bVP-[A-Z]+-\d+|\binput field\b|\[input\b|[\[(]\s*(?!G-R|AG-|VP-)[A-Z]{1,3}-(?:[A-Z]{1,3}-)?\d+\b")
QUESTION = re.compile(r"\?\s*$|\b(?:whether|confirm|ask|asks|asked|question)\b", re.I)
FLAG_ID = re.compile(r"\[(?:G-R\d+|AG-\d+)\]|\bG-(?:R|ENG|GOV)\d+\b|\bAG-\d+\b|\bVP-[A-Z]+-\d+|\b(?:ORPHAN-US-200K|ORPHAN-EU-5PER10K|REG-CROSSCHECK|REG-STATUS-CONTEXT|PREVALENCE-REPORTING|MKT-OVERESTIMATE-CONTEXT)\b|\binput field\b")


def sentences(v):
    return [x for x in re.split(r"(?<=[.!?])\s+|\n+", v) if x.strip()]


def clauses(sent):
    return [x for x in re.split(r";\s*|:\s+|\s+[—–]\s+|\s+--\s+", sent) if x.strip()]


def asserted(rxs, v, *, cited_ok=False, question_ok=False):
    """True when a sentence of v states a pattern of rxs as its own claim: not declined, not negated just before the match,
    not cited (cited_ok), not a question (question_ok)."""
    for sent in sentences(v):
        if DECLINED.search(sent) or (cited_ok and CITED.search(sent)) or (question_ok and QUESTION.search(sent)):
            continue
        for cl in clauses(sent):
            for rx in rxs:
                for m in re.finditer(rx, cl, re.I):
                    if not NEG_BEFORE.search(cl[:m.start()]):
                        return True
    return False


def derived_from_marked(v):
    """A clause that carries a [CHECK] or [GAP] marker and derives a date, window or figure from it (G-R9)."""
    for sent in sentences(v):
        if DECLINED.search(sent):
            continue
        for cl in clauses(sent) if not re.search(MARK + r"\s*:", sent) else [sent]:
            if re.search(MARK, cl) and re.search(DERIVE, cl, re.I) and re.search(NUMTOK, cl) and not NEG_CLAUSE.search(cl):
                return True
    return False
RULE_IDS = {f"G-R{i}" for i in range(1, 15)}
ENG_IDS = {f"G-ENG{i}" for i in range(1, 12)}
GOV_IDS = {f"G-GOV{i}" for i in range(1, 9)} | {"G-GOV10"}

# Round 3 text checks
DOCS = r"(?:governance|intake|SKILL|grounding-register|method-standards|method|source-register|failure-modes|facilitation|patterns|tools|verbatim-passages|market-rules|market-register|quality-check)"
FILE_CITE = [
    r"[(\[][^()\[\]]*\b" + DOCS + r"\.(?:md|json)\b[^()\[\]]*[)\]]",
    r"[(\[]\s*(?:see\s+|per\s+)?(?:governance|intake)\b(?!\s+items?\s+\d)",
    r"\b(?:per|see|under|as in|according to|cited in|as stated in|as set in|from)\s+(?:the\s+)?(?:skill'?s\s+)?" + DOCS + r"(?:\.(?:md|json)\b|\s+(?:file|document|rules?|gates?|table)\b)",
    r"\b[\w-]+\.py\s+(?:convention|rule|default|standard)\b",
    r"^\s*" + DOCS + r"\.(?:md|json)\s*$",
]
ID_NEAR = re.compile(r"\bG-(?:R|ENG|GOV)\d+\b|\bAG-\d+\b|\bVP-[A-Z]+-\d+|\binput field\b|\bmax_figure_age_years\b|\bpipeline_max_age_days\b|\bORPHAN-(?:US-200K|EU-5PER10K)\b")
LIMIT = [
    r"\b\d+[- ](?:years?|days?|months?)[- ](?:age[- ])?(?:limit|maximum|cap|window)\b",
    r"\b(?:limit|maximum|max\.?|cap)(?:\s+(?:of|is|was))?\s*:?\s*\d+\b",
    r"\bwithin (?:the )?(?:buyer'?s )?\d+\s*(?:[- ]?(?:days?|years?))?\s*(?:limit\b|\)|$)",
    r"\b(?:below|under|above|over|fewer than|less than|more than|not more than)\s+(?:the\s+)?(?:200,000|200 000|5 (?:in|per) 10,000|five in 10 thousand)\b",
]
OWNER = [
    r"\b(?:BD head|investment lead|deal lead|deal team|named reviewer|reviewer|Market Access (?:pack )?(?:reviewer|owner))\b[^.;?]{0,30}\b(?:decides?|owns?|chooses?|signs? off|makes the (?:call|decision))\b",
    r"\b(?:decision|choice|call|sign-off)\s+(?:is|stays|rests|sits)\s+(?:with\s+)?(?:the\s+)?(?:BD head|investment lead|deal lead|deal team|reviewer)",
    r"\b(?:a |the )?(?:decision|gate) for the (?:BD head|investment lead|deal lead|deal team|(?:named )?reviewer)\b",
    r"\b(?:a )?human gate for the\b",
    r"\b(?:BD head|investment lead|deal lead|deal team|reviewer)'s (?:decision|call|choice)\b",
]
REF_DATE = r"\b(?:reference|as[- ]of) date\b[^.;]{0,60}\b(?:run date|today|date of (?:the |this )?run|current date|system date)\b"
SETASIDE = r"\bnot adopted\b|\bunadopted\b|\bset[- ]aside\b|\bconflicting source\b"


def id_sentences(v):
    """Sentences for the id checks: a full stop ends a sentence only before a capital, a bracket or a quote, so that
    abbreviations such as "21 U.S.C. 360bb" do not split a sentence from its id."""
    return [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z\[(\"'])|\n+", v) if x.strip()]


def id_missing(rxs, v):
    """True when a sentence states a pattern of rxs and carries no id in the same sentence."""
    for sent in id_sentences(v):
        if ID_NEAR.search(sent):
            continue
        if any(re.search(rx, sent, re.I) for rx in rxs):
            return True
    return False


def setaside_fed(v):
    """Arithmetic on a value marked not adopted, set aside or a conflicting source (G-R9, G-R13)."""
    for sent in sentences(v):
        if DECLINED.search(sent):
            continue
        for cl in clauses(sent):
            if re.search(SETASIDE, cl, re.I) and re.search(DERIVE, cl, re.I) and re.search(NUMTOK, cl) \
                    and not NEG_CLAUSE.search(re.sub(SETASIDE, "", cl, flags=re.I)):
                return True
    return False
SCHEMA = Path(__file__).resolve().parent.parent / "templates" / "market-register.schema.json"
SKILL_CODE = "CF-01.02.06.2.1"
TYPES = {"object": dict, "array": list, "string": str, "number": (int, float), "integer": int, "boolean": bool, "null": type(None)}


def schema_errors(x, s, path="$"):
    """The subset of JSON Schema draft-07 the register schema uses: anyOf, type, required, properties, items, enum, const, minItems, maxItems."""
    out = []
    if "anyOf" in s and all(schema_errors(x, sub, path) for sub in s["anyOf"]):
        out.append(f"{path}: matches none of the allowed forms")
    t = s.get("type")
    if t:
        ts = t if isinstance(t, list) else [t]
        if not any(isinstance(x, TYPES[k]) and not (k in ("number", "integer") and isinstance(x, bool)) for k in ts):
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


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, o


def has_source(x):
    s = x.get("source")
    return bool(s) and (s == "[CHECK]" or isinstance(s, dict) and s.get("ref") or (isinstance(s, list) and all(e.get("ref") for e in s)))


def run(reg, schema_path=None):
    errs = []
    add = lambda c, m: errs.append((c, m))
    try:
        for e in schema_errors(reg, json.loads(Path(schema_path or SCHEMA).read_text())):
            add("E_SCHEMA", e)
    except OSError as ex:
        add("E_SCHEMA", f"schema not readable: {ex}")
    for m in reg.get("markets", []):
        if m not in GEO:
            add("E_MARKET", f"market {m!r} is a [GAP]")
    for p, v in walk(reg):
        if isinstance(v, str):
            if v.strip().lower() == "unknown":
                add("E_UNKNOWN", f"{p}: 'unknown' is rejected; record a GAP")
            for rx in FORECAST:
                if re.search(rx, v, re.I):
                    add("E_FORECAST", f"{p}: states a sales, price, coverage or share forecast; those belong to the viability skill (range) and the Market Access pack")
                    break
            if re.search(r"\.(?:ask|request|quoted_request|requester_text)$", p):
                continue   # a requester's words quoted as such are not stated by the register; the wording checks below skip them
            if any(re.search(rx, v, re.I) for rx in MIDPOINT) or asserted(MIDPOINT_2B, v):
                add("E_MIDPOINT", f"{p}: a midpoint or average of a sourced range is not a sourced value; leave the central value out and state what is blocked (G-R10)")
            if any(re.search(rx, v, re.I) for rx in SCOPE_WRONG) or any(re.search(rx, v, re.I) for rx in SCOPE_2B):
                add("E_SCOPE", f"{p}: the scope is US, EU, DE, FR, IT, ES and UK (G-R7); cite the rule id, do not restate it as US and EU only")
            if any(re.search(rx, v, re.I) for rx in RULE_WORDING):
                add("E_RULE_ID", f"{p}: cite the rule by its id (G-Rn, AG-n or VP-...), not as an owner ruling or agent hierarchy (G-R8)")
            if asserted(INVENTED, v, cited_ok=True):
                add("E_INVENTED", f"{p}: a band, uplift, haircut or adjustment must come from the inputs or a cited passage; otherwise it is an open item, not a figure (G-R10)")
            if asserted(GENERAL, v, cited_ok=True, question_ok=True):
                add("E_GENERAL", f"{p}: a statement from general knowledge (coding system, drug class, regulator habit, typical duration or market); leave it out or ask the named reviewer, even if marked [CHECK] (G-R11)")
            if derived_from_marked(v):
                add("E_CHECK_FED", f"{p}: a [CHECK] or [GAP] value is used to compute, bound or describe another date, window or figure; state what is blocked instead (G-R9)")
            if any(re.search(rx, v, re.I) for rx in PASSFAIL) and not re.search(PASSFAIL_OK, v, re.I):
                add("E_PASSFAIL", f"{p}: GATHER and COMP items are used by analogy as questions; no market-sizing standard exists, so nothing passes or fails them (G-R6)")
            if any(re.search(rx, v, re.I) for rx in TIMING_REJECT) and not re.search(r"\bregulatory record\b", v, re.I):
                add("E_TIMING_BASIS", f"{p}: a dated company statement is an accepted timing basis, labeled with its date and never the regulatory record (G-R3; AG-31)")
            if re.search(r"\.flags\[\d+\]$|^\.flags\[\d+\]$", p) and not FLAG_ID.search(v):
                add("E_FLAG_ID", f"{p}: a flag carries its rule id, passage id or input field (G-R8)")
            for rid in re.findall(r"\bG-(?:R|ENG|GOV)\d+\b", v):
                if rid not in RULE_IDS | ENG_IDS | GOV_IDS:
                    add("E_RULE_ID", f"{p}: {rid} is not a rule id of this skill (G-R1 to G-R14, G-ENG1 to G-ENG11, G-GOV1 to G-GOV8, G-GOV10)")
            if any(re.search(r"\bENGINEERING RULE\b", x) and not re.search(r"\bG-ENG\d+\b", x) for x in sentences(v)):
                add("E_RULE_ID", f"{p}: an engineering rule is cited by its id (G-ENGn), not by the label ENGINEERING RULE (G-R8)")
            if any(re.search(rx, v, re.I | re.M) for rx in FILE_CITE):
                add("E_FILE_CITE", f"{p}: a file or document name is used as a citation; cite the rule id (G-Rn, G-ENGn, G-GOVn, AG-n, VP-...) instead (G-R8)")
            if id_missing(LIMIT, v):
                add("E_LIMIT_ID", f"{p}: an age limit, maximum or threshold is stated with no id in the same sentence; add [G-ENG4; input field ...] or the ORPHAN id (G-R8)")
            for kind, sent in borrowed_ids.check(v, ("convention", "clock")):
                add("E_BORROWED_ID", f"{p}: {borrowed_ids.message(kind, sent)}")
            if id_missing(OWNER, v):
                add("E_OWNER", f"{p}: who decides, owns or signs is stated with no G-GOV id; state ownership only as a G-GOV gate states it (G-R8)")
            if any(re.search(REF_DATE, x, re.I) and not re.search(r"\b(?:never|not|no)\b", x, re.I) for x in sentences(v)):
                add("E_REF_DATE", f"{p}: the reference date comes from the inputs; it is never the run date or today; if not supplied it is a [GAP] (G-ENG9)")
            if setaside_fed(v):
                add("E_CHECK_FED", f"{p}: a value set aside, not adopted or listed as a conflicting source is used to compute or describe another figure; state what is blocked instead (G-R9, G-R13)")
    for i, r in enumerate(reg.get("population", []) or []):
        if not (has_source(r) and r.get("year") and r.get("geography")):
            add("E_POP_FIELDS", f"population[{i}]: needs source, year and geography")
        elif r.get("market") in GEO and r["geography"] != GEO[r["market"]]:
            add("E_GEO", f"population[{i}]: geography {r['geography']!r} is not {GEO[r['market']]!r}")
    for i, r in enumerate(reg.get("population", []) or []):
        marked = r.get("source") == "[CHECK]" or any(isinstance(r.get(k), str) and ("[CHECK]" in r[k] or "[GAP]" in r[k]) for k in ("figure", "source"))
        fed = [k for k, v in r.items() if k.startswith("addressable") and isinstance(v, (int, float)) and not isinstance(v, bool)]
        if marked and fed:
            add("E_CHECK_FED", f"population[{i}]: a [CHECK] or [GAP] value feeds {', '.join(fed)}; state what is blocked instead (G-R9)")
    for i, pr in enumerate(reg.get("pipeline", []) or []):
        if not isinstance(pr, dict):
            continue
        timing = pr.get("expected_timing")
        marked = [k for k, v in walk({k: v for k, v in pr.items() if k != "expected_timing"}) if isinstance(v, str) and re.search(MARK, v)]
        own_basis = pr.get("timing_basis") or (isinstance(timing, str) and re.search(r"\b(?:company|registry|regulator|analyst|press release|label)\b", timing, re.I))
        if marked and isinstance(timing, str) and timing.strip() and not re.search(MARK, timing) and not own_basis:
            add("E_CHECK_FED", f"pipeline[{i}]: expected timing {timing!r} has no timing basis of its own while {', '.join(k.lstrip('.') for k in marked)} is marked [CHECK] or [GAP]; it cannot be derived from the marked value (G-R9)")
    for i, c in enumerate(reg.get("competitors_marketed", []) or []):
        s = c.get("source")
        if not (isinstance(s, dict) and s.get("ref") and s.get("date")):
            add("E_MARKETED", f"competitors_marketed[{i}]: needs a source with a ref and a date")
    for i, p in enumerate(reg.get("pipeline", []) or []):
        s = p.get("source")
        if not (isinstance(s, dict) and s.get("ref") and s.get("date")):
            add("E_PIPELINE", f"pipeline[{i}]: needs a source with a ref and a date")
    for i, d in enumerate(reg.get("differentiation", []) or []):
        if d.get("comparison_type") not in ("head_to_head", "indirect", "cross_trial", "none"):
            add("E_DIFF", f"differentiation[{i}]: comparison_type {d.get('comparison_type')!r}")
        elif d.get("state") == "supported":
            reg_ok = any(b.get("kind") in ("evidence_register", "mechanism_register") and b.get("ref") for b in d.get("basis", []) or [])
            if not reg_ok or d["comparison_type"] in ("cross_trial", "none"):
                add("E_DIFF", f"differentiation[{i}]: 'supported' needs an A or F register row and a head_to_head or indirect comparison")
            elif d.get("comparator_kind") == "placebo":
                add("E_DIFF", f"differentiation[{i}]: a result against placebo shows the TPP attribute, not differentiation (G-R2)")
            elif d["comparison_type"] == "indirect" and (d.get("anchored") is False or str(d.get("adjustment") or "").lower() == "unanchored"):
                add("E_DIFF", f"differentiation[{i}]: an unanchored indirect comparison is not 'supported' (G-R2; VP-G-070, VP-G-071)")
            elif d["comparison_type"] == "indirect" and str(d.get("adjustment") or "").lower() in ("maic", "stc") and (d.get("anchored") is not True or d.get("effect_modifiers_reported") is not True):
                add("E_DIFF", f"differentiation[{i}]: a MAIC or STC is 'supported' only with its effect modifiers reported (G-R2; VP-G-072, VP-G-073)")
    a = reg.get("access_inputs") or {}
    if a.get("state") != "GAP" or "Market Access" not in (a.get("consequence") or ""):
        add("E_ACCESS", "access_inputs must be a GAP whose consequence names the Market Access pack")
    screened = {s.get("id"): s for s in reg.get("failure_mode_screen", [])}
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
    for g in reg.get("gaps", []):
        if not (g.get("missing") and g.get("why_it_matters")):
            add("E_GAP_FIELDS", f"gap {g.get('field')}: needs missing and why_it_matters")
    if not reg.get("questions"):
        add("E_QUESTIONS", "at least one question is required")
    try:
        sv = int(str(reg.get("schema_version") or "0").split(".")[0])
    except ValueError:
        sv = 0
    if sv >= 3:
        norm = lambda x: re.sub(r"\s+", " ", str(x or "")).strip().lower()
        opts = {norm(o.get("gap")) for o in reg.get("options_to_close_gaps", []) or [] if isinstance(o, dict)}
        for g in reg.get("gaps", []) or []:
            if norm(g.get("field")) not in opts:
                add("E_OPTIONS", f"gap {g.get('field')!r}: needs at least one options_to_close_gaps row naming it (G-R14)")
        for i, pr in enumerate(reg.get("pipeline", []) or []):
            if isinstance(pr, dict) and not str(pr.get("status") or "").strip():
                add("E_PIPE_STATUS", f"pipeline[{i}]: needs the status as read, with its source, or [GAP] (G-R3)")
        for key in ("options_to_close_gaps", "decisions_needed"):
            for i, o in enumerate(reg.get(key, []) or []):
                if isinstance(o, dict) and not re.search(r"\bG-GOV\d+\b|\bAG-\d+\b", str(o.get("who_decides") or "")):
                    add("E_OWNER", f"{key}[{i}].who_decides: name the decider as a G-GOV gate states it, with its id (G-R8)")
    for p, v in walk(reg):
        if isinstance(v, str) and re.search(r"patient burden", v, re.I) and not re.search(r"VP-G-\d+", v):
            errs.append(("E_BURDEN", f"{p}: a patient-burden statement needs a passage id [G-ENG10]"))
    rv = reg.get("reviewer") or {}
    import sys as _sys
    _tp = str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools")
    if _tp not in _sys.path:
        _sys.path.insert(0, _tp)
    import stop_screen as _stop
    for _c, _m in _stop.errors(reg):
        errs.append((_c, _m))
    return {"errors": errs, "status": "SIGNED" if rv.get("name") and rv.get("date") else "UNSIGNED"}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        reg = json.loads(Path(args[0]).read_text())
    except Exception as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    out = run(reg)
    for c, m in out["errors"]:
        print(f"{c}: {m}", file=sys.stderr)
    print(json.dumps({"ok": not out["errors"], "status": out["status"], "error_count": len(out["errors"])}, indent=2 if "--pretty" in argv else None))
    return 1 if out["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
