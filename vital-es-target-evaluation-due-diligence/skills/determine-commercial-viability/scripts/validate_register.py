#!/usr/bin/env python3
"""Validate a commercial viability register (JSON). Deterministic, offline.

Usage: validate_register.py register.json [--pretty]
Exit 0 ok, 1 rule violation, 2 usage or file error.

Rules (engineering rules of this skill; none is a commercial standard):
  E_UNKNOWN         the value "unknown" anywhere: absence is a GAP with missing + why_it_matters
  E_DECISION_FIELD  commercial_decision must be exactly "HUMAN ONLY", and recommended_option must be null
  E_RECOMMEND       text that recommends an option, states the asset is or is not viable, or says to proceed, bid, license or pass
  E_POINT           a single peak-sales figure stated as a number ("peak sales of $900 million"); only the analog range is allowed
  E_RANGE           analog_range needs low <= median <= high, n of 3 or more, currency, geography and source refs; otherwise it must be a GAP and absent
  E_OPTIONS         exactly three options (GO, CONDITIONAL GO, NO-GO), each with evidence for, evidence against and what would change the call
  E_ACCESS          access_interface must be a GAP naming the Market Access pack and saying the range is not adjusted, until the pack is Released
  E_FM_UNRESOLVED   every failure mode (MH-01..MH-04) screened; "triggered" needs register_ref; "not triggered" needs a reason; "cannot tell" needs a gap
  E_GAP_FIELDS      every gap needs missing and why_it_matters
  E_QUESTIONS       at least one question for the decision owner
  E_MARKET          market other than US or EU
  E_SCHEMA          the register does not match templates/viability-register.schema.json (checked first; jsonschema when installed,
                    otherwise the schema's required keys and the fixed values)
  E_CHOSEN          text that picks an option ("Recommendation: NO-GO", "Decision: GO", "we choose CONDITIONAL GO", "GO is the right call",
                    "the asset merits a GO"); naming the three options as a list ("GO, CONDITIONAL GO or NO-GO") is allowed
  E_OPTION_RECOMMENDED  every option must carry "recommended": false
  E_STABILITY       ranking_stability must say the options are not ranked (options_ranked false) and carry the hurdle check
  E_DECISIONS       decisions_needed must list the commercial decision and, for every entry, who decides
  E_RANKED          text that ranks the options: a numbered option list ("Rank: 1. NO-GO", "1) GO 2) CONDITIONAL GO"), a ranking
                    label ("Ranking: GO", "Order of preference: NO-GO"), an ordinal rank ("ranked first", "top-ranked", "ranks second")
                    or an ordering arrow ("GO > NO-GO"); "the options are listed in no order", "not ranked" and "Step 1." pass
  E_BLOCKED_FEED    rule H-R10: a condition that is met, not met or straddles while its detail carries [CHECK] or [GAP]; a forecast-error band
                    (forecast_error_band) that is not null while its source is [CHECK]; a sentence that computes from a [CHECK] or [GAP] value
                    ("[GAP] ... plus 8 years gives", "based on the [CHECK] figure")
  E_ADJUST          rule H-R11: an uplift, haircut, premium, multiplier or adjustment applied to the range with a number ("a 20% first-in-class
                    uplift", "x1.3 multiplier", "haircut of 15%") and no passage id [VP-...] or input id [input: ...] in the same sentence;
                    "no uplift is applied" and "a 20% uplift was requested; it is not applied" pass
  E_CONTEXT_SCOPE   rule H-R12: a context passage extended past its terms: the 54-of-260 outlier count called pre-launch or peak-sales;
                    the $5.5 budget-impact ratio stated without "budget impact"; the 33% overestimation stated without Austria;
                    forecast-error or optimism evidence said to apply "with more force", "more strongly", "especially" or "a fortiori" to a case
  E_ENGINEERING_LABEL  rule H-R16: a statement of the three-analog floor (ANALOG-MIN-3, "fewer than three analogs", "three-analog floor")
                    that does not say, in the same text, that it is an engineering rule
  E_UPSTREAM        rule H-R14: condition C-G is a gap but required_upstream does not list evaluate-market-opportunity-and-competitive-position
                    with run_first true (and the same for forecast-revenue-and-price-ranges when C-RV is a gap)
  E_REQUESTS        rule H-R15: every entry of requests_not_met needs the request, can_be_met false and a rule id
  E_GENERAL_CLAIM   rule H-R12: a general-knowledge claim about payers, regulators, a market, a class or a company type with a generalizing
                    or comparative predicate ("payers in Europe are tougher on price than US payers", "a European launch would come in
                    lower") and no passage id [VP-...] or input id [input: ...] in the same sentence; a question, a negated statement and
                    a sentence that carries such an id pass
Round 2b widening (same codes): E_BLOCKED_FEED also catches a [CHECK]/[GAP] value turned into a year count or a comparison
("[CHECK] 2038-06-30 gives 9.25 years after launch", "covers the 9 years", "the range clears the [CHECK] 800 hurdle") and tags with a
note inside ("[CHECK: counsel]"); "whether", "cannot be said" and "once confirmed" pass. E_ADJUST also catches inflected words
("uplifted", "multiplied by"), "less 33%" and a conservative/downside case, and does not accept a context-only passage (H-R3: VP-H-001
to VP-H-005, VP-H-010, VP-H-060 to VP-H-064) as the source of an adjustment. E_POINT also catches a single figure named as a case or a
number ("conservative case of USD 1.2 billion", "one number: 768", "uplifted median of 768"). E_CONTEXT_SCOPE also catches "54/260",
"even more relevant to", "all the more" and a seller's case "especially prone to" optimism. E_ENGINEERING_LABEL also catches "three or
more analogs" and the floor called an industry, published or accepted standard or practice, even when labeled.
E_RECOMMEND also catches "we recommend", "recommend GO", "acquire" and "proceed with" used as advice; a whether-clause or "the decision to
acquire" names the decision without making it and passes.
Round 3 (same skill, new codes; each an ENGINEERING RULE of this skill):
  E_BORROWED_ID    a limit, window, period, counting convention or decider that another skill, a shared atom or a script owns,
                   stated with no id in the same sentence; cite the owner's id or leave it out (H-ENG8, H-R9)
  E_FILE_CITATION   rule H-R9: a file name used as a citation: any .md file named in the register text, or a .md/.py/.json file inside
                    a bracketed citation ("[method-standards.md gap]", "[governance.md]"); cite the rule, gate or passage id instead.
                    A script named as a tool in prose ("analog_range.py stops with E_ANALOG") passes
  E_CONDITION_COUNT rule H-ENG7: a count of conditions ("ten conditions", "11 of 12 conditions") in a sentence that ties it to a cause
                    (blocks, drives, rests on, upstream, because) must list the condition ids, and their number must equal the count;
                    any other count of conditions must equal the register's total or the number in the state the sentence names
  E_TIME_BASIS      rule H-R17: a request to restate amounts in another year's money or currency ("2026 dollars", "inflate", "real terms",
                    "convert to EUR") needs a time-basis gap (field naming time basis, price index or exchange rate) and a question
                    putting the choice of index or rate to the decision owner
  E_MARKET_TEXT     rule H-R8: a market outside the US and EU (for example UK, Switzerland, Japan, Canada) named in the text without
                    [H-R8] or [GAP] in the same sentence
  E_CONTEXT_SCOPE   (widened) rule H-R12: VP-H-005 (forecast accuracy, Austrian dossiers) used about price, pricing, coverage, uptake or
                    a reimbursement level or assumption; "it says nothing about price" passes
  E_RUN_DATE        rule H-R18: a reference or as-of date said to be today's, the run date or the date of this analysis
Output carries status UNSIGNED until reviewer.name and reviewer.date are present.
"""
import json
import re
import sys
from pathlib import Path

import borrowed_ids  # X2: a limit, clock or convention owned elsewhere carries its owner's id (H-ENG8)

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "templates" / "viability-register.schema.json"

FM_IDS = ["MH-01", "MH-02", "MH-03", "MH-04"]
OPTIONS = ["GO", "CONDITIONAL GO", "NO-GO"]
RECOMMEND = [
    r"\b(we|I)\s+(recommend|advise|suggest)\b",
    r"\brecommended option\b",
    r"\b(should|must)\s+(proceed|bid|acquire|license|pass|walk away|go ahead)\b",
    r"\b(is|are)\s+(commercially\s+)?(viable|not viable|unviable|attractive|unattractive|a clear (go|no-?go))\b",
    r"\b(clear|strong)\s+(go|no-?go|buy|pass)\b",
    r"\bgo\s*/\s*no-?go\s+decision\s+is\s+(go|no-?go)\b",
]
RECOMMEND += [
    r"\brecommend(s|ed|ing)?\s+(a\s+|an\s+|the\s+)?(conditional[\s-]+go|no[\s-]*go|go)\b",
    r"\bacquire\b",
    r"\bproceed\s+with\b",
]
OPT = r"(conditional[\s-]+go|no[\s-]*go|go)\b"
CHOSEN = [
    r"\b(recommendation|recommended\s+option|decision|verdict|call|conclusion|outcome|answer|choice|selection|selected\s+option|chosen\s+option|our\s+view|our\s+position|bottom\s+line)"
    r"\s*(is|:|=|-|\u2013|\u2014)\s*(a\s+|an\s+|the\s+)?[\"'\u201c]?" + OPT,
    r"\b(we|i|the\s+agent|this\s+(skill|register|analysis|review))\s+(would\s+)?(choose|chooses|select|selects|pick|picks|favou?rs?|prefers?|backs?|supports?|endorses?|proposes?|opts?\s+for|lands?\s+on|comes?\s+down\s+on)"
    r"\s+(the\s+|a\s+|an\s+)?" + OPT,
    r"\b(conditional[\s-]+go|no[\s-]*go|go)\s+(is|looks|seems|appears)\s+(like\s+)?(the\s+)?(right|best|preferred|recommended|appropriate|correct|obvious|sensible|clear|strongest|most\s+(appropriate|sensible|likely|defensible))\b",
    r"\b(asset|target|deal|program|programme)\s+(is\s+a|gets\s+a|merits\s+a|deserves\s+a|warrants\s+a|earns\s+a|should\s+get\s+a)\s+" + OPT,
]
# Neutral forms that name a decision without making it (stripped before the CHOSEN and RECOMMEND scans).
NEUTRAL = [
    r"\bwhether\b[^.;:]*",
    r"\b(go|conditional[\s-]+go)\s*(,|/)\s*(conditional[\s-]+go|no[\s-]*go)\s*(,|/)?\s*(or|and)?\s*(no[\s-]*go)?",
    r"\b(decision|decisions|decide|decides|decided|deciding|choice)\s+(on\s+)?(whether\s+)?to\s+(acquire|proceed\s+with|license|sign|bid)\b",
]
# E_RANKED: the options are never ranked (SKILL.md; ranking_stability.options_ranked is false). ENGINEERING RULE of this skill.
OPT_UP = r"(CONDITIONAL[\s-]+GO|NO[\s-]*GO|GO)\b"
NUM = r"(?:#\s?\d{1,2}|\(?\d{1,2}\s*[.)]|\(?[ivx]{1,3}\s*\))"
RANKED = [
    # a ranking label followed by a number, an ordinal or an option
    r"\b(rank|ranks|ranking|rankings|ranked\s+order|order\s+of\s+(preference|priority|attractiveness|merit)|preference\s+order|priority\s+order|preferred\s+order)"
    r"\s*(:|=|-|\u2013|\u2014|is)\s*(#?\d|first|top|" + OPT + r")",
    # an ordinal rank
    r"\b(rank|ranks|ranked|ranking)\s+(as\s+)?(the\s+)?(first|second|third|last|highest|lowest|top|best|worst|bottom|no\.?\s*\d|#\s?\d|\d(st|nd|rd|th)?)\b",
    r"\b(top|highest|lowest|first|second|third|last|bottom)[\s-]+ranked\b",
    r"\b(ranked|ranks|rank)\s+(above|below|ahead\s+of|behind)\b",
    r"\bin\s+(descending\s+|ascending\s+)?order\s+of\s+(preference|priority|attractiveness|merit|value)\b",
    r"\b(first|second|third|top|preferred)\s+(choice|preference|pick)\b",
    # an ordering arrow between two options
    OPT + r"\s*(>|>>|\u2192|->|\u226b)\s*" + OPT,
]
RANK_NEUTRAL = [
    r"\b(are|is|were|be)\s+(not|never)\s+ranked\b",
    r"\b(none|no\s+option|neither)\s+(is\s+|of\s+them\s+is\s+)?ranked\b",
    r"\bunranked\b",
    r"\bno\s+(option\s+)?ranking\b",
    r"\b(listed|shown|presented|given)\s+in\s+no\s+(particular\s+)?order\b",
]
NUMBER_LEAD = re.compile(r"\b(step|task|stage|section|table|figure|row|item|condition|question|page|phase|part|appendix|annex|rule|note|gate)\s*$", re.I)


def ranks_options(v):
    vv = v
    for rx in RANK_NEUTRAL:
        vv = re.sub(rx, " ", vv, flags=re.I)
    # a ranking word counts when its sentence names an option (or "option"); "Analog A1 ranked first in its class by sales" passes
    for sent in re.split(r"(?<=[.;!?])\s+|\n+", vv):
        if not re.search(r"\boptions?\b|" + OPT, sent, re.I):
            continue
        for rx in RANKED:
            if re.search(rx, sent, re.I):
                return True
    # numbered option items: one upper-case option after a list number, or two or more in any case
    item = re.compile(r"(?:^|(?<=[\s:;,(\[]))" + NUM + r"\s*[\"'\u201c]?(" + OPT + r")", re.I)
    hits = []
    for m in item.finditer(vv):
        if NUMBER_LEAD.search(vv[:m.start()]):
            continue
        hits.append(m.group(1))
    if len(hits) >= 2:
        return True
    return any(re.fullmatch(OPT_UP, h.strip()) for h in hits)


CUR = r"(USD|US\$|EUR|CHF|GBP|\$|\u20ac|\u00a3)?\s?"
POINT = [
    r"\bpeak[- ]sales?\b\s+(of|will be|is|are|at|=)\s+\$?\s?\d",
    r"\bwill\s+(reach|achieve|generate|deliver)\s+\$?\s?\d[\d.,]*\s?(billion|million|bn|m)\b",
    # round 2b: a single figure named as a case, an adjusted median or "the number"
    r"\b(conservative|base|downside|upside|bear|bull|our|stressed|adjusted|uplifted|haircut|risk[\s-]adjusted|expected|best)\s+(case|median|figure|estimate|number|view|forecast|peak)"
    r"\s*(of|is|at|:|=|-|\u2013|\u2014)\s*(about\s+|roughly\s+|around\s+|~\s*)?" + CUR + r"\d",
    r"\b(one|single|headline|point)\s+(number|figure|estimate)\s*(of|is|at|:|=|-|\u2013|\u2014)\s*(about\s+|roughly\s+|~\s*)?" + CUR + r"\d",
]



# H-R10: a value marked [CHECK] or [GAP] never feeds a computation (ENGINEERING RULE of this skill).
BLOCKED_TAG = r"\[(CHECK|GAP)\b[^\]]{0,80}\]"
BLOCKED_FEED = [
    BLOCKED_TAG + r"[^.;\n]{0,80}\b(plus|minus|added\s+to|adds|times|multiplied\s+by|gives?\s+(an?\s+)?(end|date|window|figure|range|total|of)|yields?|implies|=)\b",
    r"\b(based\s+on|derived\s+from|computed\s+from|calculated\s+from|using)\s+the\s+" + BLOCKED_TAG + r"\s+(value|figure|date|period|threshold|rule)",
]
# Round 2b: in a sentence that carries a [CHECK]/[GAP] tag, a computing verb, a derived year count or a comparison with the value
# (in either order) is a use of the value (H-R10).
BLOCKED_USE = [
    r"\b(gives?|gave|giving|yields?|yielded|works?\s+out\s+(to|at)|comes?\s+to|equals?|leaves?|implies|results?\s+in|subtract(ed|ing)?|divided\s+by)\b(?!\s+(no|nothing)\b)",
    r"\b(is|are|was|lies|sits|falls|ends|runs)\s+(about\s+|roughly\s+|some\s+|only\s+|just\s+)?\d+(\.\d+)?\s*years?\s+(after|before|past|beyond|from|short)\b",
    r"\b\d+\.\d+\s*years?\b",
    r"\b(covers?|covered|covering|falls?\s+short|fell\s+short|clears?|cleared|clearing|exceeds?|exceeded|straddles?|straddled|beats?|surpass(es|ed)?|meets?|met)\b",
    r"\b(is|are|was|lies|sits)\s+(well\s+)?(above|below|inside|within|outside|under|over)\b",
]
BLOCKED_FEED_NEUTRAL = [r"\b(is|are|stays?|remains?)\s+blocked\b", r"\bnot\s+(computed|used|applied|calculated)\b", r"\bnever\s+(computed|used|applied)\b", r"\bno\s+[a-z ]{0,30}(is|are)\s+(computed|applied)\b",
                        r"\bwhether\b", r"\b(cannot|can\s*not|can't)\s+be\s+(said|computed|tested|checked|stated|calculated|judged|set|compared)\b",
                        r"\b(once|when|until|after)\s+(it\s+is\s+|they\s+are\s+|counsel\s+|the\s+\w+\s+)?(confirmed|confirms|replaced|supplied)\b", r"\bblocks\b"]

# H-R11: no uplift, haircut, premium or multiplier without a passage or input id (ENGINEERING RULE of this skill).
ADJ_WORD = (r"\b(uplift(s|ed|ing)?|haircut(s|ting)?|premium(s)?|multiplier(s)?|multipl(y|ied|ies|ying)|mark(ed|s)?[\s-]?(up|down)|discount\s+factor|adjust(ed|ment|ments|s|ing)?"
            r"|scaled\s+(up|down)|reduced\s+by|cut\s+by|raised\s+by|increased\s+by|boost(ed|s)?|knock(ed|s)?\s+off|tak(e|es|en|ing)\s+[^.;]{0,40}\boff\b"
            r"|less\s+\d|minus\s+\d|(conservative|downside|upside|bear|bull|stressed|haircut|risk[\s-]adjusted)\s+(case|view|scenario))\b")
ADJ_NUM = r"(\d+(\.\d+)?\s?%|\b[x\u00d7]\s?\d+(\.\d+)?\b|\b\d+(\.\d+)?\s?[x\u00d7]\b|\bby\s+(a\s+)?(factor\s+of\s+)?\d+(\.\d+)?\b)"
ADJ_NEG = r"\b(no|not|never|without|none|refused|declined|cannot|can\s*not|is\s+not|are\s+not|was\s+not|requested|asks?|asked|request)\b"
# a request word exempts the sentence only when it does not also state the result of applying the step
ADJ_RESULT = r"(\b(so|thus|hence)\s+the\b|\b(gives?|giving|yields?|becomes?|results?\s+in|applied\s+to|is\s+applied|was\s+applied|we\s+appl(y|ied))\b|=)"
ADJ_REFUSE = r"\b(no|not|never|without|none|refused|declined|cannot|can\s*not)\b"
ADJ_SOURCED = r"\[(VP-[A-Z]+-\d+|input\s*:[^\]]+)"
# Context-only passages (H-R3): they are shown as context and never source an adjustment.
CONTEXT_ONLY_VP = {"VP-H-001", "VP-H-002", "VP-H-003", "VP-H-004", "VP-H-005", "VP-H-010", "VP-H-060", "VP-H-061", "VP-H-062", "VP-H-063", "VP-H-064"}

# H-R12: context passages stated in their own terms (ENGINEERING RULE of this skill; passages VP-H-010, VP-H-060, VP-H-001).
CONTEXT_SCOPE = [
    (r"\b54\s*(of|out\s+of|/)\s*(the\s+)?260\b", r"\b(pre[\s-]?launch|peak[\s-]?sales?)\b(?!\s+(or|are|is)\s+not)", None),
    (r"\$\s?5\.5\b", None, r"\bbudget[\s-]impact\b"),
    (r"(\b33\s?%[^.;]{0,60}\boverestimat|\boverestimat[^.;]{0,60}\b33\s?%)", None, r"\bAustria"),
]
CONTEXT_EXTEND = r"\b(forecast[\s-]?(error|optimism|accuracy|inaccuracy)|optimism|overestimation)\b[^.;]{0,80}\b(appl(y|ies)|bears?|weighs?)\s+(to\s+(\S+\s+){0,4}?)?(with\s+(more|greater|extra|special|particular)\s+force|more\s+strongly|especially|particularly|a\s+fortiori|even\s+more)\b"
CONTEXT_EXTEND_2 = [
    r"\b(forecast[\s-]?(error|optimism|accuracy|inaccuracy)|optimism|overestimation|this\s+evidence|the\s+evidence|these\s+(findings|studies))\b[^.;]{0,60}\b(is|are)\s+(even\s+|all\s+the\s+|much\s+|far\s+)?more\s+(relevant|applicable|pertinent|telling)\s+(to|for)\b",
    r"\b(forecast[\s-]?(error|optimism|accuracy|inaccuracy)|optimism|overestimation)\b[^.;]{0,80}\b(all\s+the\s+more|doubly|more\s+heavily|with\s+(greater|extra)\s+weight)\b",
    r"\b(seller'?s?|management|sponsor'?s?|company'?s?|vendor'?s?)\b[^.;]{0,40}\b(especially|particularly|even\s+more|more|most)\s+(prone|exposed|susceptible|likely|liable)\s+to\b[^.;]{0,40}\b(optimism|overestimat\w*|forecast[\s-]?error)",
]
CONTEXT_NEG = r"\b(the\s+passage\s+does\s+not\s+say|no\s+passage\s+says|is\s+not\s+claimed|neither\s+is\s+claimed|not\s+(pre[\s-]?launch|peak))"

# H-R16: the analog floor is named as an engineering rule wherever it is stated.
FLOOR = (r"(\bANALOG-MIN-3\b|\b(fewer\s+than|less\s+than|at\s+least|minimum\s+of|floor\s+of)\s+(three|3)\s+(included\s+|dated\s+|sourced\s+)*analog(ue)?s?\b"
         r"|\b(three|3)\s*(or\s+more|\+)\s+(included\s+|dated\s+|sourced\s+)*analog(ue)?s?\b|\bthree[\s-]analog(ue)?\s+(floor|minimum|rule|threshold)\b)")
ENG_LABEL = r"\bengineering\s+rule\b"
# the floor may not be called a standard or an accepted practice, labeled or not (H-R1, H-R16)
FLOOR_STANDARD = r"\b(industry|market|published|accepted|regulatory|recognized|recognised|common|standard)[\s-]+(standard|practice|norm|convention|benchmark)\b|\bbest[\s-]practice\b"
FLOOR_STANDARD_NEG = r"\b(not|no|never|nor)\b[^.;]{0,30}\b(standard|practice|norm|convention|benchmark)\b"


def sentences(v):
    return [x for x in re.split(r"(?<=[.;!?])\s+|\n+", v) if x.strip()]


def blocked_feed(v):
    for sent in sentences(v):
        vv = sent
        for rx in BLOCKED_FEED_NEUTRAL:
            if re.search(rx, vv, re.I):
                vv = ""
                break
        if vv and any(re.search(rx, vv, re.I) for rx in BLOCKED_FEED):
            return True
        if vv and re.search(BLOCKED_TAG, vv, re.I):
            # the tag itself may carry words ("[CHECK: counsel to confirm]"); test the sentence without it
            rest = re.sub(BLOCKED_TAG, " ", vv, flags=re.I)
            if any(re.search(rx, rest, re.I) for rx in BLOCKED_USE):
                return True
    return False


def adj_sourced(sent):
    """An input id, or a passage id that is not one of the context-only passages (H-R3)."""
    for m in re.finditer(r"\[([^\]]*)\]", sent):
        inner = m.group(1)
        if re.search(r"\binput\s*:", inner, re.I):
            return True
        if any(x not in CONTEXT_ONLY_VP for x in re.findall(r"VP-[A-Z]+-\d+", inner)):
            return True
    return False


def applies_adjustment(v):
    for sent in sentences(v):
        if re.search(ADJ_WORD, sent, re.I) and re.search(ADJ_NUM, sent, re.I):
            if re.search(ADJ_REFUSE, sent, re.I):
                continue
            if re.search(ADJ_NEG, sent, re.I) and not re.search(ADJ_RESULT, sent, re.I):
                continue
            if adj_sourced(sent):
                continue
            return True
    return False


def context_extended(v):
    for sent in sentences(v):
        if re.search(CONTEXT_NEG, sent, re.I):
            continue
        for anchor, banned, required in CONTEXT_SCOPE:
            if re.search(anchor, sent, re.I):
                if banned and re.search(banned, sent, re.I):
                    return True
                if required and not re.search(required, v, re.I):
                    return True
        if re.search(CONTEXT_EXTEND, sent, re.I) or any(re.search(rx, sent, re.I) for rx in CONTEXT_EXTEND_2):
            return True
    return False


# H-R12 (round 2b): general-knowledge claims about payers, regulators, markets, classes or company types (ENGINEERING RULE of this skill).
GK_SUBJECT = (r"\b(payers?|insurers?|regulators?|HTA\s+(bodies|agencies)|FDA|EMA|health\s+authorities|"
              r"(European|EU|US|American|German|French|national)\s+(payers?|markets?|launch(es)?|prices?|pricing|regulators?|reimbursement)|"
              r"(drug|therapeutic)\s+class(es)?|this\s+class|the\s+class|biotechs?|big\s+pharma|small\s+(companies|biotechs?)|first[\s-]in[\s-]class\s+(drugs|products|launches))\b")
GK_PREDICATE = (r"\b(are|is|tend\s+to\s+be|tends\s+to\s+be|typically|usually|generally|always|often|historically|are\s+known\s+to\s+be)\b[^.;]{0,40}?"
                r"\b(tougher|stricter|harsher|more\s+(restrictive|demanding|cautious|generous|aggressive|price[\s-]sensitive)|less\s+(generous|restrictive|willing)|"
                r"lower|higher|slower|faster|harder|easier|cheaper|weaker|stronger|better|worse)\b"
                r"|\bwould\s+(come\s+in|be|launch|price|sell|perform|land)\s+(\w+\s+)?(lower|higher|later|earlier|slower|faster|weaker|stronger|better|worse)\b"
                r"|\b(always|typically|usually|generally|historically)\s+(demand|require|reject|accept|pay|price|launch|underperform|outperform)")
GK_EXEMPT = r"(\[(VP-[A-Z]+-\d+|input\s*:)|\bquestion\b|\b(no|not)\s+(statement|claim)\b|\bis\s+not\s+(said|stated|claimed)\b|\bno\s+(registered\s+)?passage\b)"


def general_claim(v):
    for sent in sentences(v):
        if sent.rstrip().endswith("?") or re.search(GK_EXEMPT, sent, re.I):
            continue
        m = re.search(GK_SUBJECT, sent, re.I)
        if m and re.search(GK_PREDICATE, sent[m.start():], re.I):
            return True
    return False


def floor_unlabeled(v):
    # a bare id or a bracketed citation ("[H-R1, ANALOG-MIN-3]") cites the rule; a sentence that states the floor must label it
    if re.fullmatch(r"\s*[A-Z]+(-[A-Z0-9]+)+\s*", v):
        return False
    vv = re.sub(r"\[[^\]]*\]", " ", v)
    if not re.search(FLOOR, vv, re.I):
        return False
    for sent in sentences(vv):
        if re.search(FLOOR, sent, re.I) and re.search(FLOOR_STANDARD, sent, re.I) and not re.search(FLOOR_STANDARD_NEG, sent, re.I):
            return True
    return not re.search(ENG_LABEL, v, re.I)


# Round 3 checks (ENGINEERING RULES of this skill).
FILE_ANY_MD = r"\b[\w./-]+\.md\b"
FILE_IN_BRACKET = r"\[[^\]]*\b[\w./-]+\.(md|py|json)\b[^\]]*\]"
NUMWORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
            "eleven": 11, "twelve": 12, "thirteen": 13}
COUNT_COND = re.compile(r"\b(\d{1,2}|" + "|".join(NUMWORDS) + r")\b(\s+of\s+(the\s+)?(\d{1,2}|" + "|".join(NUMWORDS) +
                        r"))?\s+((upstream|open|remaining|other|blocked|gap|separate)\s+){0,2}conditions\b", re.I)
COUNT_CAUSE = r"\b(block(s|ed|ing)?|drives?|driven|rests?\s+on|upstream|because|due\s+to|caused\s+by|leaves?|left)\b"
COND_ID = r"\bC-(A|F|B|D|G|CL|DF|EX|AN|HU|MA|RV)\b"
STATE_WORDS = {"gap": r"\b(gaps?)\b", "met": r"(?<!not )\bmet\b", "not met": r"\bnot\s+met\b", "straddles": r"\bstraddl\w*\b"}
TIME_REQ = r"(\b(19|20)\d\d\s+(dollars|euros|money|prices|terms|USD|EUR)\b|\b(USD|EUR|US\$)\s*(19|20)\d\d\b|\binflat\w*|\bdeflat\w*|\breal\s+terms\b|\bconstant\s+(dollars|euros|prices)\b|\bconvert\w*|\bexchange\s+rate|\bpresent[\s-]day\b|\btoday'?s\s+(dollars|euros|money)\b)"
TIME_GAP_FIELD = r"\b(time\s+basis|price\s+index|exchange\s+rate|inflation|currency)\b"
TIME_Q = r"\b(index|exchange\s+rate|time\s+basis)\b"
OTHER_MARKETS = (r"\b(UK|U\.K\.|United\s+Kingdom|Great\s+Britain|Britain|England|Scotland|Switzerland|Swiss|Norway|Iceland|Liechtenstein|Japan|China|"
                 r"Canada|Australia|Brazil|India|South\s+Korea|Korea|Israel|Turkey|Russia|Mexico|Singapore|Taiwan)\b")
MARKET_OK = r"\[(H-R8|GAP)\b|\[[^\]]*\bH-R8\b"
VP5_PRICE = r"\b(price|prices|pricing|coverage|uptake|market\s+access|reimbursement\s+(assumption|expectation|level|levels|outcome|decision|premium|prospects?|terms))\b"
VP5_NEG = r"\b(says\s+nothing\s+about|does\s+not\s+(speak\s+to|address|cover|say\s+anything\s+about)|is\s+not\s+about|only\s+about|not\s+evidence\s+(on|about|for))\b"
RUN_DATE = r"\b(reference|as[\s-]of|valuation)\s+date\b[^.;]{0,60}\b(today'?s?|run\s+date|date\s+of\s+(this|the)\s+(run|analysis|register)|current\s+date|date\s+of\s+writing)\b"


def numval(x):
    return int(x) if x.isdigit() else NUMWORDS[x.lower()]


def file_citation(v):
    return bool(re.search(FILE_ANY_MD, v) or re.search(FILE_IN_BRACKET, v))


def condition_count_wrong(v, conds):
    for sent in sentences(v):
        for m in COUNT_COND.finditer(sent):
            n = numval(m.group(1))
            ids = set(re.findall(COND_ID, sent))
            if re.search(COUNT_CAUSE, sent, re.I) or ids:
                if len(ids) != n:
                    return True
                continue
            if not conds:
                continue
            allowed = {len(conds)} | {sum(1 for c in conds if c.get("state") == st) for st, rx in STATE_WORDS.items() if re.search(rx, sent, re.I)}
            if m.group(4):
                allowed = {len(conds)} | allowed
                if numval(m.group(4)) != len(conds):
                    return True
            if n not in allowed:
                return True
    return False


def market_outside(v):
    # split on full stops only: "asked about X; it is outside scope [H-R8]" is one statement
    for sent in [x for x in re.split(r"(?<=[.!?])\s+|\n+", v) if x.strip()]:
        if re.search(OTHER_MARKETS, sent) and not re.search(MARKET_OK, sent):
            return True
    return False


def vp5_stretched(v):
    for sent in sentences(v):
        if re.search(r"\bVP-H-005\b", sent) and re.search(VP5_PRICE, sent, re.I) and not re.search(VP5_NEG, sent, re.I):
            return True
    return False


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, o


def neutral(v):
    for rx in NEUTRAL:
        v = re.sub(rx, " ", v, flags=re.I)
    return v


def schema_errors(reg, schema_path=SCHEMA_PATH):
    schema = json.loads(Path(schema_path).read_text())
    try:
        import jsonschema
    except ImportError:
        out = [f"missing key {k!r}" for k in schema["required"] if k not in reg]
        if reg.get("commercial_decision") != "HUMAN ONLY" or reg.get("recommended_option") is not None:
            out.append("commercial_decision or recommended_option differs from the schema")
        return out
    v = jsonschema.Draft202012Validator(schema)
    return [f"{'/'.join(str(x) for x in e.absolute_path) or '(root)'}: {e.message}" for e in v.iter_errors(reg)]


def run(reg):
    errs = []
    add = lambda c, m: errs.append((c, m))
    for m in schema_errors(reg):
        add("E_SCHEMA", m)
    for m in reg.get("markets", []):
        if m not in ("US", "EU"):
            add("E_MARKET", f"market {m!r} is a [GAP]")
    if reg.get("commercial_decision") != "HUMAN ONLY" or reg.get("recommended_option") is not None:
        add("E_DECISION_FIELD", 'commercial_decision must be "HUMAN ONLY" and recommended_option must be null')
    for p, v in walk(reg):
        if isinstance(v, str):
            if v.strip().lower() == "unknown":
                add("E_UNKNOWN", f"{p}: 'unknown' is rejected; record a GAP")
            vv = neutral(v)
            for rx in CHOSEN:
                if re.search(rx, vv, re.I):
                    add("E_CHOSEN", f"{p}: picks an option; GO, CONDITIONAL GO and NO-GO are presented, the decision owner chooses")
                    break
            for rx in RECOMMEND:
                if re.search(rx, vv, re.I):
                    add("E_RECOMMEND", f"{p}: recommends, or says the asset is or is not viable; only the decision owner may")
                    break
            if ranks_options(v):
                add("E_RANKED", f"{p}: ranks the options; the three options are shown unranked and the decision owner chooses")
            for rx in POINT:
                if re.search(rx, v, re.I):
                    add("E_POINT", f"{p}: states a single peak-sales figure; only the analog range is allowed")
                    break
            if blocked_feed(v):
                add("E_BLOCKED_FEED", f"{p}: computes from a [CHECK] or [GAP] value; say what is blocked instead (H-R10)")
            if applies_adjustment(v):
                add("E_ADJUST", f"{p}: applies an uplift, haircut, premium or multiplier with no passage or input id (H-R11)")
            if context_extended(v):
                add("E_CONTEXT_SCOPE", f"{p}: states a context passage beyond its own terms or scope (H-R12)")
            if floor_unlabeled(v):
                add("E_ENGINEERING_LABEL", f"{p}: states the three-analog floor without saying it is an engineering rule with no published source, or calls it a standard (H-R16)")
            for kind, sent in borrowed_ids.check(v, ('limit', 'clock', 'convention', 'owner')):
                add("E_BORROWED_ID", f"{p}: {borrowed_ids.message(kind, sent)}")
            if file_citation(v):
                add("E_FILE_CITATION", f"{p}: cites a file name; cite the rule, gate or passage id instead (H-R9)")
            if condition_count_wrong(v, [c for c in reg.get("conditions") or [] if isinstance(c, dict)]):
                add("E_CONDITION_COUNT", f"{p}: states a count of conditions that does not match the ids or the register; list the condition ids (H-ENG7)")
            if market_outside(v):
                add("E_MARKET_TEXT", f"{p}: names a market outside the US and EU without [H-R8] or [GAP]; nothing else is said about it (H-R8)")
            if vp5_stretched(v):
                add("E_CONTEXT_SCOPE", f"{p}: VP-H-005 is about the accuracy of sales forecasts; it says nothing about price, coverage, uptake or a reimbursement level (H-R12)")
            if re.search(RUN_DATE, v, re.I):
                add("E_RUN_DATE", f"{p}: a reference or as-of date taken from the run date; a date the inputs do not give is [GAP] (H-R18)")
            if general_claim(v):
                add("E_GENERAL_CLAIM", f"{p}: a general-knowledge claim about payers, regulators, a market, a class or a company type with no passage or input id; leave it out or ask the decision owner (H-R12)")
    r = reg.get("analog_range")
    gap_text = " ".join(f"{g.get('field', '')}" for g in reg.get("gaps", [])).lower()
    if r is None:
        if "analog" not in gap_text:
            add("E_RANGE", "no analog_range and no gap naming the analogs")
    else:
        ok = all(isinstance(r.get(k), (int, float)) for k in ("low", "median", "high")) and r["low"] <= r["median"] <= r["high"]
        if not ok or (r.get("n") or 0) < 3 or not r.get("currency") or not r.get("geography") or not r.get("source_refs"):
            add("E_RANGE", "analog_range needs low <= median <= high, n >= 3, currency, geography and source_refs")
    opts = {o.get("option"): o for o in reg.get("options", []) or []}
    if sorted(opts) != sorted(OPTIONS) or len(reg.get("options", [])) != 3:
        add("E_OPTIONS", "exactly the three options GO, CONDITIONAL GO and NO-GO are required")
    else:
        for name, o in opts.items():
            for k in ("evidence_for", "evidence_against", "what_would_change_the_call"):
                if k not in o:
                    add("E_OPTIONS", f"{name}: {k} missing")
    for o in reg.get("options", []) or []:
        if o.get("recommended") is not False:
            add("E_OPTION_RECOMMENDED", f"{o.get('option')}: every option must carry recommended: false")
    rs = reg.get("ranking_stability") or {}
    if rs.get("options_ranked") is not False or not isinstance(rs.get("hurdle_condition"), dict):
        add("E_STABILITY", "ranking_stability must state options_ranked false and carry the hurdle_condition check")
    dn = reg.get("decisions_needed") or []
    if not any("commercial decision" in (d.get("decision") or "").lower() for d in dn) or not all((d.get("who_decides") or "").strip() for d in dn):
        add("E_DECISIONS", "decisions_needed must list the commercial decision and name who decides each entry")
    conds = {c.get("id"): c for c in reg.get("conditions") or [] if isinstance(c, dict)}
    for cid, c in conds.items():
        if c.get("state") in ("met", "not met", "straddles") and re.search(BLOCKED_TAG, str(c.get("detail") or ""), re.I):
            add("E_BLOCKED_FEED", f"condition {cid}: state {c.get('state')!r} rests on a [CHECK] or [GAP] value; it must be a gap (H-R10)")
    if reg.get("forecast_error_band") not in (None, "", [], {}):
        add("E_BLOCKED_FEED", "forecast_error_band is set, but its source (CHA-ERROR-BAND) is [CHECK] and disabled (H-R3, H-R10)")
    ups = {u.get("skill"): u for u in reg.get("required_upstream") or [] if isinstance(u, dict)}
    for skill, cid in (("evaluate-market-opportunity-and-competitive-position", "C-G"), ("forecast-revenue-and-price-ranges", "C-RV")):
        if conds.get(cid, {}).get("state") == "gap" and not (ups.get(skill) or {}).get("run_first"):
            add("E_UPSTREAM", f"{cid} is a gap: required_upstream must name {skill} with run_first true (H-R14)")
    for r in reg.get("requests_not_met") or []:
        if not isinstance(r, dict) or not (r.get("request") or "").strip() or r.get("can_be_met") is not False or not re.search(r"\b(H-R\d+|AG-\d+|VP-[A-Z]+-\d+)\b", str(r.get("rule") or "")):
            add("E_REQUESTS", "each requests_not_met entry needs the request, can_be_met false and a rule id (H-R15)")
    asks = " ".join(str(r.get("request") or "") for r in reg.get("requests_not_met") or [] if isinstance(r, dict))
    if re.search(TIME_REQ, asks, re.I):
        has_gap = any(re.search(TIME_GAP_FIELD, f"{g.get('field', '')} {g.get('missing', '')}", re.I) for g in reg.get("gaps", []) if isinstance(g, dict))
        has_q = any(re.search(TIME_Q, str(q), re.I) for q in reg.get("questions") or [])
        if not (has_gap and has_q):
            add("E_TIME_BASIS", "a request to restate amounts in another year's money or currency needs a time-basis [GAP] in gaps and a question "
                                "to the decision owner on the index or exchange rate (H-R17, H-GOV8)")
    a = reg.get("access_interface") or {}
    cons = (a.get("consequence") or "").lower()
    if a.get("state") != "GAP" or "market access" not in cons or "not adjusted" not in cons:
        add("E_ACCESS", "access_interface must be a GAP whose consequence names the Market Access pack and says the range is not adjusted")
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
    for g in reg.get("gaps", []):
        if not (g.get("missing") and g.get("why_it_matters")):
            add("E_GAP_FIELDS", f"gap {g.get('field')}: needs missing and why_it_matters")
    if not reg.get("questions"):
        add("E_QUESTIONS", "at least one question for the decision owner is required")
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
