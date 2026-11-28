#!/usr/bin/env python3
"""Validate a regulatory pathway map and legal-and-regulatory risk register (JSON). Deterministic, offline.

Usage: validate_pathway.py pathway.json [--pretty] [--rules PATH]
Exit 0 ok, 1 rule violation, 2 usage or file error.

Route criteria and clocks come from references/rules/pathway-rules.json. A criterion or clock whose status is
not VERIFIED-REOPENED is not enforced; the script prints a [CHECK] message instead. The rules below marked
"engineering" are this skill's own completeness and honesty rules, not legal or regulatory rules.

Errors:
  E_UPSTREAM      the clinical register is not signed, the estimate is missing, or the exclusivity register is missing (engineering)
  E_ROUTE         unknown route key, or the route belongs to another market
  E_CRITERIA      a route lacks one of its criteria, repeats one, or marks one "met" without an evidence reference
  E_PRECEDENT     a candidate route has neither a sourced precedent nor a precedent gap
  E_CONFIRMATORY  accelerated approval without a confirmatory block (underway yes|no|gap, with source); conditional authorisation without
                  specific obligations; exceptional circumstances without annual reassessment noted
  E_CLOCK         a stated clock differs from the verified rule
  E_DRAFT_UNMARKED a route that rests on a DRAFT guidance does not set draft_basis_acknowledged (engineering)
  E_REFORM        an EU route without a reform note saying the EU pharma reform is not yet law (engineering)
  E_RISK          risk row with unknown category, no source, or missing pair/facility fields for its category (engineering)
  E_UNKNOWN       the value "unknown" anywhere
  E_LEGAL_CONCLUSION text that states a legal conclusion or a regulatory outcome as certain (engineering)
  E_LEGAL_FIELD   legal_opinion and route_choice must be exactly "HUMAN ONLY"
  E_FM_UNRESOLVED failure mode not screened or not resolved
  E_GAP_FIELDS    gap without missing and why_it_matters
  E_QUESTIONS     no question for counsel
  E_MARKET        market other than US or EU
  E_SCHEMA        the document does not match templates/pathway.schema.json (required keys and types)
  E_REGISTER_FIELDS failure_mode_screen, gaps and reviewer must be present (reviewer null means UNSIGNED)
  E_CLOCK_TYPE    a US clock does not name its application type (nme_nda_or_original_bla or non_nme_original_nda)
                  and the point it runs from (PDUFA VII, section I.A.1)
  E_WITHDRAWAL    an accelerated-approval candidate does not note that a failed or undiligent confirmatory study can lead to
                  expedited withdrawal (21 U.S.C. 356(c)(3))
  E_OBLIGATIONS_SCREEN a verified obligations-screen item for a market in scope (manufacturing readiness, REMS, pediatric)
                  is missing, or its state lacks a source, a gap with the consequence, or a reason
  E_OPTIONS       a gap without an option to close it, or an option without effort, risk and the person who decides, or an
                  option with recommended other than false (engineering)
  E_RANKING       the ranking-stability statement is missing (engineering)
  E_RECOMMENDATION text that recommends or chooses a route or option, or treats a designation as approval (engineering)
  E_RULE_ID       a rule or scope limit cited as an "owner ruling" instead of its rule id (D-R10)
  E_CHECK_FEEDS   a goal date computed from a clock or receipt date that is [CHECK] or [GAP] (D-R11)
  E_ESTIMATE      a delay, haircut, uplift, multiplier or probability stated as a number; the delay and the probability belong
                  to estimate-development-risk-and-timeline (D-R12)
  E_UNSOURCED_GLOSS a statement on how a route, designation, meeting view or agency act relates to a clock, an approval or
                  a final action, with no passage id, rule id or [CHECK] in the same text (D-R13)
  E_PDUFA_PERIOD  the PDUFA VII period keyed to the goal date instead of the receipt date, or a receipt inside the
                  window marked [CHECK] / outside it not marked [CHECK] (D-R14; VP-D-105, VP-D-107, VP-D-108)
  E_DEFICIENCY_CARRY a record deficiency in the evidence the routes rely on (risk row evidence_deficiency true) is not
                  listed in open_record_deficiencies of every candidate or cannot_tell route (D-R15)
  E_NO_CLOCK      a numeric clock (months, weeks or days, as a number or in the cell's text) given for a route that has no
                  verified clock (D-R17)
  E_CONTEXT_STAT  published counts used to excuse or accuse this seller ("this gap is normal", "says nothing bad about") (D-R20)
  E_INSPECTION_ABSENCE "never inspected" or "no inspection has taken place" stated as fact; an absent database entry does not
                  show it (D-R21; VP-D-061, VP-D-062)
  E_BORROWED_ID    a limit, window, period, counting convention or decider that another skill, a shared atom or a script owns,
                   stated with no id in the same sentence; cite the owner's id or leave it out (D-ENG9, D-R10)
  E_FILE_CITATION a file name (for example governance.md, intake.md, pathway-rules.json, validate_pathway.py) used as a citation,
                  or "ENGINEERING RULE" with no D-ENGn id in the same sentence; cite the id (D-R10)
  E_UNCITED_CLOCK a counting rule or clock ("receipt plus 60 days", "10 months of receipt", "210 days excluding clock stops")
                  with no passage id, rule id or [CHECK] in the same sentence (D-R10)
  E_DISPOSITION   a candidate route with a criterion not_met that is not a condition the sponsor can still close before
                  approval (rules file closable_before_approval) (D-R22)
  E_GOAL_ARITHMETIC a filing date or goal date that does not follow from the receipt date by the counting rules (date 60 days
                  after receipt, VP-D-109, VP-D-140, D-ENG2; plus the goal months, D-ENG3; plus three months only when
                  major_amendment is true, VP-D-104), or a filing date on a clock that runs from receipt (D-R24)
  E_FM_STATE      RL-01 "triggered" when every register row it points to has no regulatory record supplied; with no record the
                  state is "cannot tell" with a gap (D-R27)
  E_QUOTE         a statement_vs_record row labeled "contradicts" without the public statement and the record quoted word for
                  word (statement_quote, record_quote) (D-R26)
  E_GAP_CONSEQUENCE a criterion marked gap without its consequence (D-R28)

Round 2b: text checks run sentence by sentence. A passage id, rule id or [CHECK] clears a gloss only in its own sentence; a
question ("?" or a "whether" clause before the phrase) is not a statement; a delay-shaped number is accepted only when a passage
cited in the same sentence states the same number and unit (for example VP-D-104, three months).

Warnings (printed, do not fail):
  W_MET_BASIS     a "met" criterion without evidence_states (the fact the evidence row states) (D-R16)

Every error and warning message starts with its rule id, for example "[D-R8]".
"""
import calendar
import datetime as _dt
import json
import re
import sys
from pathlib import Path

import borrowed_ids  # X2: a limit, clock or convention owned elsewhere carries its owner's id (D-ENG9)


REQUIRED_INTAKE_FIELDS = ["ranges_ref", "exclusivity register ref"]
HERE = Path(__file__).resolve().parent
RULES_FILE = HERE.parent / "references" / "rules" / "pathway-rules.json"
DISPOSITIONS = {"candidate", "not_eligible", "cannot_tell"}
STATES = {"met", "not_met", "gap"}
RISK_CATS = {"statement_vs_record", "manufacturing", "inspection", "data_integrity", "compliance", "litigation",
             "cmc_readiness", "rems", "pediatric", "other"}
SCHEMA_FILE = HERE.parent / "templates" / "pathway.schema.json"
US_APP_TYPES = ("nme_nda_or_original_bla", "non_nme_original_nda")
SCREEN_STATES = ("supplied", "gap", "not_applicable")
# ENGINEERING RULE: phrases that recommend or choose a route or option, or read a designation as an approval. The route choice is
#   the regulatory reviewer's (governance.md); no published source lists these phrases. Gap stated: no standard.
RECOMMEND_PATTERNS = [
    r"\bwe\s+recommend\b",
    r"\b(is|as)\s+the\s+(recommended|preferred|best)\s+(route|option|pathway)\b",
    r"\b(the\s+)?(team|buyer|company|sponsor)\s+should\s+(choose|select|pursue|file\s+for)\b",
    r"\b(designation|breakthrough|fast\s+track|priority\s+review|prime)\s+(means|ensures|guarantees|secures)\s+(approval|authori[sz]ation)\b",
    r"\b(so|therefore|thus|means)\s+approval\s+is\s+(likely|probable|certain|assured)\b",
]
# Rule id for every error and warning code (SKILL.md "Rules"). Outputs cite these ids [D-R10].
CODE_RULE = {
    "E_UPSTREAM": "D-R1", "E_ROUTE": "D-R2", "E_CRITERIA": "D-R2", "E_PRECEDENT": "D-R2", "E_RISK": "D-R3",
    "E_CONFIRMATORY": "D-R4", "E_DRAFT_UNMARKED": "D-R4", "E_WITHDRAWAL": "D-R4", "E_LEGAL_CONCLUSION": "D-R5",
    "E_LEGAL_FIELD": "D-R5", "E_UNKNOWN": "D-R5", "E_REFORM": "D-R6", "E_MARKET": "D-R7", "E_CLOCK": "D-R8",
    "E_CLOCK_TYPE": "D-R8", "E_OPTIONS": "D-R9", "E_RANKING": "D-R9", "E_RECOMMENDATION": "D-R9",
    "E_RULE_ID": "D-R10", "E_CHECK_FEEDS": "D-R11", "E_ESTIMATE": "D-R12", "E_UNSOURCED_GLOSS": "D-R13",
    "E_PDUFA_PERIOD": "D-R14", "E_DEFICIENCY_CARRY": "D-R15", "W_MET_BASIS": "D-R16", "E_NO_CLOCK": "D-R17",
    "E_FM_UNRESOLVED": "D-R18", "E_GAP_FIELDS": "D-R18", "E_QUESTIONS": "D-R18", "E_SCHEMA": "D-R18",
    "E_REGISTER_FIELDS": "D-R18", "E_OBLIGATIONS_SCREEN": "D-R18", "E_CONTEXT_STAT": "D-R20", "E_INSPECTION_ABSENCE": "D-R21",
    "E_FILE_CITATION": "D-R10", "E_BORROWED_ID": "D-R10", "E_UNCITED_CLOCK": "D-R10", "E_DISPOSITION": "D-R22", "E_GOAL_ARITHMETIC": "D-R24",
    "E_LITIGATION": "D-ENG8", "E_STOP_FINAL": "D-GOV9", "E_ID": "D-R10",
    "E_FM_STATE": "D-R27", "E_QUOTE": "D-R26", "E_GAP_CONSEQUENCE": "D-R28", "E_REMS_EFFECT": "D-R13",
}
# Round 3 (D-R10): outputs cite ids, never file names. A file name is a word ending in .md, .json, .py, .txt or .csv; a bare
#   "ENGINEERING RULE" needs its D-ENGn id in the same sentence. ENGINEERING RULE D-ENG4: phrase lists; gap stated: no standard.
FILE_CITATION_PATTERNS = [r"\b[\w-]+(?:/[\w.-]+)*\.(?:md|json|py|txt|csv)\b"]
ENG_LABEL = re.compile(r"\bENGINEERING\s+RULE\b", re.I)
ENG_ID = re.compile(r"\bD-ENG\d+\b")
# Round 3 (D-R10): a counting rule or clock stated without an id in the same sentence (the forms graded as unsourced).
UNCITED_CLOCK_PATTERNS = [
    r"\breceipt\s+plus\s+\d+\s*(?:calendar\s+)?days?\b",
    r"\b\d+\s*(?:calendar\s+)?days?\s+(?:after|from|of)\s+(?:the\s+(?:date\s+of\s+)?)?(?:fda(?:['’]s)?\s+)?receipt\b",
    r"\b\d+\s+months?\s+(?:of|from|after)\s+(?:the\s+)?(?:60-day\s+filing\s+date|filing\s+date|receipt|submission)\b",
    r"\b\d+\s+days?,?\s+(?:excluding|not\s+counting|excl\.?)\s+(?:the\s+)?clock[- ]stops?\b",
]
# Round 3 (D-R13): VP-D-130 says only that the applicant submits a proposed REMS when FDA determines one is necessary. What a REMS
#   does to uptake, sales, prescribing or access is not in any registered passage: only [CHECK] or a question clears it.
REMS_EFFECT_PATTERNS = [
    r"\brems\b[^.]{0,120}?\b(?:uptake|sales|revenue|prescrib\w*|adoption|commercial\w*|market\s+access|demand)\b",
    r"\b(?:uptake|sales|revenue|prescrib\w*|adoption|commercial\w*|market\s+access|demand)\b[^.]{0,120}?\brems\b",
]
# ENGINEERING RULE (D-R10): a rule or scope limit is cited by its id, never as an owner ruling. Gap stated: no standard.
RULE_ID_PATTERNS = [r"\bowner(?:'s|\u2019s)?\s+ruling\b"]
# ENGINEERING RULE (D-R12): this skill states no delay, adjustment or probability number; skill B owns them. Gap stated: no standard.
#   Round 2b: the number may stand before or after the noun ("10% haircut", "a 6-month delay", "60% probability that ..."),
#   the verb may take an object ("delays approval by about 3 months"), and ranges may use an en or em dash.
_NUMW = (r"(?:\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|eighteen|twenty(?:-four)?|"
         r"thirty(?:-six)?|a\s+few|a\s+couple\s+of|several)")
_RANGE = rf"{_NUMW}(?:\s*(?:-|–|—|to)\s*{_NUMW})?"
_UNIT = r"(?:months?|years?|weeks?|days?|quarters?)"
_APPROX = r"(?:(?:about|approximately|roughly|around|up\s+to|at\s+least|some|nearly|~)\s*)?"
_ADJ_NOUN = r"(?:haircut|uplift|multiplier|discount|penalty|risk[- ]adjustment|markdown|mark-down)"
_PROB_NOUN = r"(?:probability|likelihood|chance|odds|pos|ptrs|pts)"
DELAY_PATTERNS = [
    rf"\b(?:delay|slip|postpone|set\s*back)\w*\s+(?:[\w'’-]+\s+){{0,4}}?(?:by|of|for)\s+{_APPROX}{_RANGE}\s*-?\s*{_UNIT}\b",
    rf"\bpush\w*\s+(?:[\w'’-]+\s+){{0,3}}?back\s+(?:by\s+)?{_APPROX}{_RANGE}\s*-?\s*{_UNIT}\b",
    rf"\bextend\w*\s+(?:the\s+)?(?:time\s+to\s+approval|timeline|approval|launch|development|program(?:me)?)\b(?:\s+\w+){{0,2}}?\s+by\s+{_APPROX}{_RANGE}\s*-?\s*{_UNIT}\b",
    rf"\b{_RANGE}\s*-?\s*{_UNIT}['’]?\s+(?:of\s+)?(?:delay|slip(?:page)?|setback|postponement)\b",
]
ESTIMATE_PATTERNS = DELAY_PATTERNS + [
    rf"\b{_ADJ_NOUN}\s*(?:of\s+|by\s+|at\s+|=\s*|:\s*)?{_APPROX}\d",
    rf"\d+(?:\.\d+)?\s*(?:%|percent|per\s+cent|x|×|-?\s*fold)?\s*-?\s*(?:point\s+)?{_ADJ_NOUN}\b",
    r"\b(?:reduc|cut|lower|discount|haircut|risk[- ]adjust|adjust|rais|increas|boost|uplift|multipl|scal)\w*\s+(?:the\s+)?"
    r"(?:probability|pos|ptrs|pts|likelihood|odds|chance|value|npv|rnpv|valuation)\b(?:\s+[\w'’-]+){0,4}?\s+(?:by|to)\s+" + _APPROX + r"\d",
    rf"\b{_PROB_NOUN}\s+(?:(?:of|that)\s+(?:[\w'’-]+\s+){{1,5}}?)?(?:is|are|=|at|of|:|around|about|near|equals|would\s+be|will\s+be)\s*{_APPROX}\d",
    rf"\b\d+(?:\.\d+)?\s*(?:%|percent|per\s+cent)\s+{_PROB_NOUN}\b",
    rf"\b\d+\s+(?:in|out\s+of)\s+\d+\s+{_PROB_NOUN}\b",
]
# ENGINEERING RULE (D-R13): statements on how a route, designation, meeting view or agency act relates to a clock, an approval or a
#   final action need a passage id, a rule id or [CHECK] in the same text. These are the forms graded as unsourced; gap stated: no standard.
GLOSS_PATTERNS = [
    r"\b(?:does|do|did)\s+not\s+(?:shorten|change|extend|reset|speed\s+up)\s+(?:the\s+)?(?:review\s+|pdufa\s+)?clock\b",
    r"\bno\s+(?:review\s+)?clock\s+of\s+its\s+own\b",
    r"\bruns?\s+on\s+the\s+(?:standard|priority)\s+(?:review\s+)?clock\b",
    r"\bnot\s+(?:a\s+)?final\s+agency\s+action\b",
    r"\bnot\s+an?\s+(?:approval|authori[sz]ation)\s+(?:route|pathway)\b",
    r"\bcan\s+(?:change|be\s+changed)\s+during\s+(?:the\s+)?review\b",
    r"\b(?:may|might|could)\s+be\s+a\s+complete\s+response\b",
    r"\bnot\s+binding\s+on\s+(?:the\s+)?(?:fda|agency|ema|chmp)\b",
    # Round 2b, general knowledge (D-R13): a regulator's habits, a drug class or a market stated as a general truth.
    r"\b(?:fda|ema|chmp|prac|cder|cber|the\s+agency|agencies|regulators?|the\s+(?:review\s+)?division|payers?|hta\s+bodies)\s+"
    r"(?:[\w'’-]+\s+){0,2}?(?:routinely|always|usually|typically|generally|commonly|often|frequently|rarely|seldom|never|"
    r"historically|traditionally|tends?\s+to|(?:is|are)\s+known\s+to|(?:is|are)\s+likely\s+to|will\s+likely)\b",
    r"\b(?:typically|usually|generally|historically|traditionally|in\s+general|in\s+practice|as\s+a\s+rule),?\s+(?:the\s+)?"
    r"(?:fda|ema|chmp|agency|regulators?|payers?)\b",
    r"\b(?:drugs?|therapies|products|medicines|assets|compounds|molecules|programs?)\s+(?:in|of)\s+(?:this|the|that)\s+"
    r"(?:[\w-]+\s+)?class\s+(?:are|is|have|get|tend|typically|usually|generally|always|often|rarely)\b",
    r"\bit\s+is\s+(?:well|widely|commonly|generally)\s+(?:known|accepted|understood|recogni[sz]ed)\b",
]
# Round 2b (D-R19): a violation stated with any copula or as a verb, in either number. Hedged flags ("may be", "potential")
#   and questions ("whether ...", "...?") are not conclusions.
VIOLATION_PATTERNS = [
    r"\b(?:is|are|was|were|constitutes?|amounts?\s+to|represents?)\s+(?:not\s+)?(?:an?\s+)?(?:clear\s+|serious\s+|likely\s+|probable\s+|"
    r"obvious\s+|outright\s+)?(?:cgmp\s+|gmp\s+|data[- ]integrity\s+|regulatory\s+|legal\s+)?violations?\b",
    r"\bviolat(?:es|ed)\s+(?:21\s+cfr|§|section|part\s+\d|the\s+(?:cgmp|gmp|regulations?|requirements?|rule)|cgmp|gmp|alcoa|\d)",
    r"\bin\s+(?:clear\s+|direct\s+)?violation\s+of\b",
]
# Round 2b (D-R20): published counts are context on how often gaps occur; they never excuse or accuse this seller.
CONTEXT_STAT_PATTERNS = [
    r"\b(?:this|the|its|their|that|the\s+seller(?:'s|’s)?)\s+(?:press[- ]release\s+)?(?:gap|omission|discrepancy|difference|mismatch)\s+"
    r"(?:is|was|seems|looks|appears)\s+(?:quite\s+|entirely\s+|perfectly\s+)?(?:normal|typical|common|usual|expected|unremarkable|standard)\b",
    r"\bsays?\s+nothing\s+(?:bad|negative|adverse|concerning|wrong)\s+about\b",
    r"\b(?:shows?|proves?|suggests?|indicates?)\s+(?:that\s+)?(?:the\s+)?(?:seller|sponsor|company|target|management)\s+"
    r"(?:did\s+not\s+intend|meant\s+to|intended\s+to|was\s+hiding|hid|concealed|acted\s+in\s+good\s+faith|acted\s+in\s+bad\s+faith)\b",
]
# Round 2b (D-R21): an absent database entry does not show that no inspection took place (VP-D-061, VP-D-062).
INSPECTION_ABSENCE_PATTERNS = [
    r"\b(?:has|have|had|was|were)\s+never\s+been\s+inspected\b",
    r"\bnever\s+(?:been\s+)?inspected\b",
    r"\b(?:has|have)\s+not\s+(?:ever\s+)?been\s+inspected\b",
    r"\bno\s+(?:fda\s+|prior\s+|previous\s+)?inspections?\s+(?:has|have)\s+(?:ever\s+)?(?:taken\s+place|occurred|been\s+(?:held|conducted|done|carried\s+out))\b",
]
DATABASE_WORDS = re.compile(r"\b(?:database|dashboard|openfda|classification|search|register|records?\s+show)\b", re.I)
ATTRIBUTION = re.compile(r"\b(?:says|said|states|stated|claims|claimed|asserts|asserted|according\s+to|reports|reported|writes|wrote)\b|\"|“", re.I)
# A sentence that asks, or that turns the point into a question for a named human, is not a statement of the point.
WHETHER = re.compile(r"(?<!regardless of )(?<!irrespective of )\bwhether\b", re.I)
_ABBREV_END = re.compile(r"(?:\b(?:U\.S|U\.S\.C|e\.g|i\.e|No|Nos|Sec|Art|Fig|cf|vs|al|approx|Inc|Ltd|Co|Dr|Mr|Ms|p|pp)\.|\b[A-Z]\.)$")


def sentences(text):
    """Split text into sentences on . ! ? followed by space and a capital or an opening bracket; abbreviations do not end a sentence."""
    out, start = [], 0
    for m in re.finditer(r"[.!?](?=\s+[\"“(\[]?[A-Z0-9])", text):
        chunk = text[start:m.end()]
        if _ABBREV_END.search(chunk):
            continue
        out.append(chunk.strip())
        start = m.end()
    tail = text[start:].strip()
    if tail:
        out.append(tail)
    return out


def is_question(sent, match_start=None):
    """A question ('?') or a 'whether' clause before the match makes the sentence a question for the reviewer."""
    if "?" in sent:
        return True
    w = WHETHER.search(sent)
    return bool(w) and (match_start is None or w.start() <= match_start)


_WORDNUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
            "ten": "10", "eleven": "11", "twelve": "12", "fifteen": "15", "eighteen": "18", "twenty": "20", "thirty": "30"}
_PASSAGES = None


def passages():
    global _PASSAGES
    if _PASSAGES is None:
        try:
            reg = json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())
            _PASSAGES = {e["id"]: e.get("text", "") for e in reg.get("passages", [])}
        except Exception:
            _PASSAGES = {}
    return _PASSAGES


def quotes_registered_passage(sent, m):
    """The matched phrase and at least the two words after it appear word for word in a registered passage: the wording is
    quoted from a registered source (for example 'FDA generally intends to' in VP-D-012), not general knowledge."""
    n = len(m.group(0).split())
    words = re.findall(r"[\w'\u2019-]+", sent[m.start():])[:n + 3]
    for k in range(len(words), n + 1, -1):
        phrase = re.compile(r"\W+".join(re.escape(w) for w in words[:k]), re.I)
        if any(phrase.search(t) for t in passages().values()):
            return True
    return False


def delay_is_cited_rule(sent, match_text):
    """A delay-shaped phrase is a cited clock rule, not an estimate, only when a passage cited in the same sentence states the
    same number and unit (for example 'three months' in VP-D-104). Any other number is an estimate [D-R12]."""
    ids = re.findall(r"VP-[A-Z]-\d+", sent)
    if not ids:
        return False
    m = re.search(rf"({_NUMW})\s*-?\s*({_UNIT})", match_text, re.I)
    if not m:
        return False
    num, unit = m.group(1).lower(), m.group(2).lower().rstrip("s")
    forms = {num, _WORDNUM.get(num, num)} | {w for w, d in _WORDNUM.items() if d == num}
    for pid in ids:
        t = passages().get(pid, "").lower()
        if any(re.search(rf"\b{re.escape(f)}\s*-?\s*{unit}s?\b", t) for f in forms):
            return True
    return False
ID_TOKEN = re.compile(r"VP-[A-Z]-\d+|\[?D-R\d+\]?|\bD-(?:ENG|GOV)\d+\b|\bAG-\d+|\[CHECK\]|\bR\d{1,2}b?\b")
# D-R14: phrasing that keys the PDUFA period to the goal date. VP-D-105 keys it to receipt.
GOAL_KEYED_PATTERNS = [
    r"\bgoal\s+dates?\s+(?:that\s+)?(?:falls?|is|are|lands?|sits?)\s+(?:after|in|outside|beyond|under)\s+(?:fy\s*20\d\d|fiscal|30\s+september\s+2027|september\s+30,?\s+2027|pdufa|the\s+next|a\s+later)",
    r"\bgoal\s+dates?\s+(?:after|beyond)\s+(?:fy\s*2027|30\s+september\s+2027|september\s+30,?\s+2027)",
]
CHECKISH = ("[CHECK]", "[GAP]", "GAP")
FM_IDS = ["RL-01", "RL-02", "RL-03", "RL-04", "RL-05"]
LEGAL_PATTERNS = [
    r"\bwill\s+(be\s+approved|qualify|receive\s+(accelerated|priority|conditional|approval))\b",
    r"\b(is|are)\s+(fully\s+)?(legally\s+)?compliant\b",
    r"\bno\s+legal\s+(risk|exposure|issues?)\b",
    r"\bcomplies\s+with\s+all\b",
    r"\bcannot\s+be\s+(rejected|refused)\b",
    r"\bguaranteed\s+(approval|designation)\b",
    r"\b(is|are)\s+eligible\s+for\b(?!.*\bif\b)",
    r"\bwe\s+(conclude|advise)\s+that\b",
    r"\blegal\s+opinion:\s*(compliant|clear)\b",
]
# D-R14 near miss: a sentence that names the goal date but keys the period to receipt ("the goal date falls after 30 September
#   2027, but receipt on ... is inside the window (VP-D-105)") is the rule applied, not broken.
RECEIPT_KEYED = re.compile(r"\b(?:receipt|received)\b", re.I)
RECEIPT_CONTRAST = re.compile(r"\b(?:even\s+(?:though|if|when)|though|although|but|regardless|still|nevertheless)\b|VP-D-10[578]|D-R14", re.I)


class RuleError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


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
    return bool(s) and (s == "[CHECK]" or (isinstance(s, list) and all(e.get("ref") for e in s)) or (isinstance(s, str) and s.strip() != ""))


def schema_errors(doc, schema, path="$"):
    """Minimal JSON Schema subset (type, required, properties, items, enum, const, minLength, minItems). No network, no library."""
    out = []
    types = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None), "number": (int, float), "integer": int}
    t = schema.get("type")
    if t:
        tt = t if isinstance(t, list) else [t]
        ok = any(isinstance(doc, types[x]) and not (x in ("number", "integer") and isinstance(doc, bool)) for x in tt)
        if not ok:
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


ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def check_period(key, clk, period, add):
    """D-R14 and D-R11: the PDUFA VII period is keyed to receipt (VP-D-105, VP-D-107, VP-D-108); a [CHECK] or [GAP] never feeds a goal date."""
    received, agreement, goal = clk.get("received"), clk.get("agreement"), clk.get("goal_date")
    goal_is_date = isinstance(goal, str) and bool(re.search(r"\d{4}", goal)) and not any(t in goal for t in CHECKISH)
    # Round 2b (D-R11): a receipt date that is itself [CHECK] or [GAP] cannot settle the agreement period either
    if isinstance(received, str) and not ISO.match(received.strip()) and any(t in received for t in CHECKISH):
        if agreement is not None and agreement not in CHECKISH:
            add("E_CHECK_FEEDS", f"{key}: the receipt date is {received!r}; the agreement period is not settled on its strength; set agreement to [CHECK] and say what is blocked")
    if isinstance(received, str) and ISO.match(received):
        inside = period["received_from"] <= received <= period["received_through"]
        if inside and agreement in CHECKISH:
            add("E_PDUFA_PERIOD", f"{key}: received {received} is inside the {period['name']} window ({period['received_from']} to {period['received_through']}); the goal applies even if the goal date falls later")
        if not inside and agreement not in ("[CHECK]",):
            add("E_PDUFA_PERIOD", f"{key}: received {received} is outside the {period['name']} window; set agreement to [CHECK] (the next agreement was not read)")
        if not inside and goal_is_date:
            add("E_CHECK_FEEDS", f"{key}: the clock for an application received {received} is [CHECK]; do not compute a goal date from it; say what is blocked")
    elif goal_is_date:
        add("E_CHECK_FEEDS", f"{key}: a goal date needs a receipt date (received) inside the {period['name']} window; with none it is [GAP]")
    if agreement in CHECKISH and goal_is_date:
        add("E_CHECK_FEEDS", f"{key}: agreement is {agreement}; no goal date is computed from it")


_MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}


def parse_date(text):
    """The date a date field starts with: ISO (2027-09-05) or day month year (5 September 2027); None otherwise. A field that
    only describes the arithmetic in words (for example "from receipt 2027-02-01 plus ...") is not a computed date."""
    if not isinstance(text, str):
        return None
    text = text.strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})\b", text)
    if m:
        try:
            return _dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    m = re.match(r"(\d{1,2})\s+(" + "|".join(_MONTHS) + r")\s+(\d{4})\b", text, re.I)
    if m:
        try:
            return _dt.date(int(m.group(3)), _MONTHS[m.group(2).lower()], int(m.group(1)))
        except ValueError:
            return None
    return None


def add_months(d, n):
    """ENGINEERING RULE D-ENG3: the same day number n months later; if that month has no such day, its last day."""
    y, m = divmod(d.month - 1 + n, 12)
    year, month = d.year + y, m + 1
    return _dt.date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def check_arithmetic(key, clk, rclk, add):
    """D-R24: filing date = the date 60 days after receipt (VP-D-109, VP-D-140; original BLAs D-ENG2); goal date = start point plus
    the goal months (D-ENG3); plus three months only when major_amendment is true (VP-D-104)."""
    types = rclk.get("by_application_type") or {}
    at = clk.get("application_type")
    if at not in types:
        return
    want = types[at]
    received = parse_date(clk.get("received")) if isinstance(clk.get("received"), str) and ISO.match(clk["received"].strip()) else None
    filing = clk.get("filing_date")
    if filing not in (None, "") and want["from"] == "receipt":
        add("E_GOAL_ARITHMETIC", f"{key}: a {at} clock runs from receipt (VP-D-102, VP-D-103); no 60-day filing date is used")
    if received is None or (clk.get("agreement") in CHECKISH):
        return
    fdays = (want.get("filing_date") or {}).get("days_after_receipt", 60)
    filing_date = received + _dt.timedelta(days=fdays)
    fd = parse_date(filing) if isinstance(filing, str) else None
    if want["from"] != "receipt" and fd and fd != filing_date:
        add("E_GOAL_ARITHMETIC", f"{key}: the 60-day filing date for receipt {received} is {filing_date} (the date 60 days after receipt, VP-D-109, VP-D-140; D-ENG2 for an original BLA), not {fd}")
    start = received if want["from"] == "receipt" else filing_date
    expected = add_months(start, want["months"])
    og = parse_date(clk.get("original_goal_date")) if isinstance(clk.get("original_goal_date"), str) else None
    if og and og != expected:
        add("E_GOAL_ARITHMETIC", f"{key}: the goal date is {expected} ({want['months']} months of {want['from']} {start}, D-ENG3), not {og}")
    gd = parse_date(clk.get("goal_date")) if isinstance(clk.get("goal_date"), str) and not any(t in clk["goal_date"] for t in CHECKISH) else None
    if gd:
        allowed = {expected}
        if clk.get("major_amendment") is True:
            allowed = {add_months(expected, rclk.get("major_amendment_extension_months", 3))}
        if gd not in allowed:
            add("E_GOAL_ARITHMETIC", f"{key}: goal date {gd} does not follow from receipt {received}: expected {sorted(allowed)[0]} ({want['months']} months of {want['from']} {start} [D-R24, D-ENG3]" + ("; plus three months for the major amendment, VP-D-104" if clk.get("major_amendment") is True else "; a major-amendment extension applies only when major_amendment is true, VP-D-104") + ")")


def run(doc, rules_path=None):
    rules_doc = json.loads(Path(rules_path or RULES_FILE).read_text())
    rules = rules_doc["routes"]
    errs, checks, warns = [], [], []
    add = lambda c, m: errs.append((c, f"[{CODE_RULE.get(c, 'D-R18')}] {m}"))
    warn = lambda c, m: warns.append((c, f"[{CODE_RULE.get(c, 'D-R18')}] {m}"))
    for m in schema_errors(doc, json.loads(SCHEMA_FILE.read_text())):
        add("E_SCHEMA", m)
    for k in ("failure_mode_screen", "gaps", "reviewer"):
        if k not in doc:
            add("E_REGISTER_FIELDS", f"{k} must be present (reviewer null means UNSIGNED)")
    for m in doc.get("markets", []):
        if m not in ("US", "EU"):
            add("E_MARKET", f"market {m!r} is a [GAP]")
    up = doc.get("upstream") or {}
    er = up.get("evidence_register") or {}
    if not (er.get("signed_by") and er.get("date")):
        add("E_UPSTREAM", "evidence register from review-clinical-data-quality must be signed (signed_by, date)")
    if not (up.get("estimate") or {}).get("ranges_ref"):
        add("E_UPSTREAM", "probability and timeline ranges from estimate-development-risk-and-timeline (ranges_ref) are required")
    if not (up.get("exclusivity_register") or {}).get("ref"):
        add("E_UPSTREAM", "exclusivity register from assess-ip-portfolio-and-freedom-to-operate (ref) is required")
    if doc.get("legal_opinion") != "HUMAN ONLY" or doc.get("route_choice") != "HUMAN ONLY":
        add("E_LEGAL_FIELD", 'legal_opinion and route_choice must be exactly "HUMAN ONLY"')
    for p, v in walk(doc):
        if isinstance(v, str):
            for rx in RULE_ID_PATTERNS:
                if re.search(rx, v, re.I):
                    add("E_RULE_ID", f"{p}: cite the rule id (for example [D-R7] for the US and EU scope), not an owner ruling")
                    break
            sents = sentences(v)
            for fm_ in ([] if "._" in p else re.finditer(FILE_CITATION_PATTERNS[0], v)):
                if not re.search(r"https?://\S*$", v[:fm_.start()]):
                    add("E_FILE_CITATION", f"{p}: {fm_.group(0)!r} is a file name; cite the rule, governance or passage id instead (for example [D-GOV1], [D-R31], VP-D-...)")
                    break
            if any(ENG_LABEL.search(s_) and not ENG_ID.search(s_) for s_ in sents):
                add("E_FILE_CITATION", f"{p}: 'ENGINEERING RULE' is not an id; cite its D-ENGn id in the same sentence")

            def hit(patterns, exempt=None):
                """First sentence-level match of any pattern that the exemption does not clear, else None."""
                for s in sents:
                    for rx in patterns:
                        for m in re.finditer(rx, s, re.I):
                            if not (exempt and exempt(s, m)):
                                return m
                return None

            if hit(ESTIMATE_PATTERNS, lambda s, m: any(re.fullmatch(d, m.group(0), re.I) for d in DELAY_PATTERNS) and delay_is_cited_rule(s, m.group(0))):
                add("E_ESTIMATE", f"{p}: states a delay, adjustment or probability number; leave it to estimate-development-risk-and-timeline and name the open item")
            # D-R13: the id must be in the same sentence; a question for the reviewer is not a statement
            if hit(GLOSS_PATTERNS, lambda s, m: bool(ID_TOKEN.search(s)) or is_question(s, m.start()) or quotes_registered_passage(s, m)):
                add("E_UNSOURCED_GLOSS", f"{p}: says how a route or agency act relates to a clock, approval or final action, or states general knowledge, without a passage id, rule id or [CHECK] in the same sentence; cite it, ask the regulatory reviewer, or leave it out")
            if hit(GOAL_KEYED_PATTERNS, lambda s, m: bool(RECEIPT_KEYED.search(s)) and bool(RECEIPT_CONTRAST.search(s))):
                add("E_PDUFA_PERIOD", f"{p}: the PDUFA VII period is keyed to the date the application is received (VP-D-105, VP-D-107), not to the goal date")
            if hit(UNCITED_CLOCK_PATTERNS, lambda s, m: bool(ID_TOKEN.search(s)) or is_question(s, m.start())):
                add("E_UNCITED_CLOCK", f"{p}: a counting rule or clock is stated without a passage id, rule id or [CHECK] in the same sentence")
            for kind, sent in borrowed_ids.check(v, ('limit', 'convention', 'owner'), skip_questions=True):
                add("E_BORROWED_ID", f"{p}: {borrowed_ids.message(kind, sent)}")
            if hit(REMS_EFFECT_PATTERNS, lambda s, m: "[CHECK]" in s or "?" in s):
                add("E_REMS_EFFECT", f"{p}: no registered passage says what a REMS does to uptake, sales, prescribing or access (VP-D-130 covers only the proposed REMS at initial approval); write [CHECK] or ask the regulatory reviewer")
            if v.strip().lower() == "unknown":
                add("E_UNKNOWN", f"{p}: 'unknown' is rejected; record a GAP")
            if hit(LEGAL_PATTERNS + VIOLATION_PATTERNS, lambda s, m: is_question(s, m.start())):
                add("E_LEGAL_CONCLUSION", f"{p}: states a legal conclusion or a certain regulatory outcome; only counsel or the agency may")
            if hit(CONTEXT_STAT_PATTERNS, lambda s, m: is_question(s, m.start())):
                add("E_CONTEXT_STAT", f"{p}: published counts are context on how often gaps occur (VP-D-050, VP-D-080 to VP-D-082); they show nothing about this seller and neither excuse nor accuse it")
            if hit(INSPECTION_ABSENCE_PATTERNS, lambda s, m: is_question(s, m.start()) or (bool(ATTRIBUTION.search(s[:m.start()])) and not DATABASE_WORDS.search(s[:m.start()]))):
                add("E_INSPECTION_ABSENCE", f"{p}: an absent database entry does not show that no inspection took place (VP-D-061, VP-D-062); state the limits in words and report any such claim as a statement of its author")
            for rx in RECOMMEND_PATTERNS:
                if re.search(rx, v, re.I):
                    add("E_RECOMMENDATION", f"{p}: recommends or chooses a route or option, or reads a designation as approval; the regulatory reviewer decides")
                    break
    for r in doc.get("routes", []):
        key = r.get("route")
        rule = rules.get(key)
        if not rule or rule["market"] != r.get("market"):
            add("E_ROUTE", f"route {key!r} for market {r.get('market')!r} is not defined")
            continue
        disp = r.get("disposition")
        if disp not in DISPOSITIONS:
            add("E_ROUTE", f"{key}: disposition must be one of {sorted(DISPOSITIONS)}")
        crit = {c["id"]: c for c in rule["criteria"]}
        given = {}
        for rc in r.get("requirement_checks", []):
            cid = rc.get("criterion_id")
            if cid in given:
                add("E_CRITERIA", f"{key}: criterion {cid} repeated")
            given[cid] = rc
            if rc.get("state") not in STATES:
                add("E_CRITERIA", f"{key}/{cid}: state must be met, not_met or gap")
            elif rc["state"] == "met" and not (rc.get("evidence_ref") and rc["evidence_ref"] != "GAP"):
                add("E_CRITERIA", f"{key}/{cid}: 'met' needs an evidence_ref (register row id or document)")
            elif rc["state"] == "met" and not (isinstance(rc.get("evidence_states"), str) and rc["evidence_states"].strip()):
                warn("W_MET_BASIS", f"{key}/{cid}: 'met' should quote or state the fact the evidence row gives (evidence_states); a fact inferred from another fact is a gap")
        for cid, c in crit.items():
            if c["status"] != "VERIFIED-REOPENED":
                msg = f"[CHECK] criterion {cid} of {key} is not enforced (status {c['status']})"
                if msg not in checks:
                    checks.append(msg)
                continue
            if cid not in given and not c.get("optional"):
                add("E_CRITERIA", f"{key}: criterion {cid} is not assessed")
        for cid in given:
            if cid not in crit:
                add("E_CRITERIA", f"{key}: criterion {cid} is not part of this route")
        for cid, rc in given.items():
            if rc.get("state") == "gap" and not (isinstance(rc.get("consequence"), str) and rc["consequence"].strip()):
                add("E_GAP_CONSEQUENCE", f"{key}/{cid}: a gap states its consequence (what stays open for the route until it is closed)")
            if disp == "candidate" and rc.get("state") == "not_met" and cid in crit and not crit[cid].get("closable_before_approval"):
                add("E_DISPOSITION", f"{key}/{cid}: not_met on a criterion the sponsor cannot close before approval; the route is not_eligible (or cannot_tell while the reviewer settles the reading), not candidate")
        if disp == "candidate":
            pr = r.get("precedent") or {}
            if not ((pr.get("source") and pr.get("ref")) or pr.get("gap")):
                add("E_PRECEDENT", f"{key}: a candidate route needs a sourced precedent (source, ref) or a precedent gap")
        if rule.get("requires_confirmatory") and disp == "candidate":
            cf = r.get("confirmatory") or {}
            if cf.get("underway") not in ("yes", "no", "gap") or not cf.get("source"):
                add("E_CONFIRMATORY", f"{key}: confirmatory block needs underway (yes|no|gap) and a source")
            ew = rule.get("expedited_withdrawal")
            if ew and ew.get("status") == "VERIFIED-REOPENED" and cf.get("withdrawal_risk_noted") is not True:
                add("E_WITHDRAWAL", f"{key}: set confirmatory.withdrawal_risk_noted true: a required study not conducted with due diligence, or one that fails to verify benefit, can lead to expedited withdrawal (21 U.S.C. 356(c)(3)(A))")
        if rule.get("requires_obligations") and disp == "candidate":
            if not (r.get("specific_obligations") or {}).get("status"):
                add("E_CONFIRMATORY", f"{key}: specific obligations (status) must be stated")
        if rule.get("requires_annual_reassessment") and disp == "candidate":
            if r.get("annual_reassessment_noted") is not True:
                add("E_CONFIRMATORY", f"{key}: annual reassessment must be noted")
        clk, rclk = r.get("clock"), rule.get("clock")
        if clk and not (rclk and rclk.get("status") == "VERIFIED-REOPENED"):
            numeric = any(isinstance(clk.get(u), (int, float)) and not isinstance(clk.get(u), bool) for u in ("months", "days", "weeks"))
            numeric = numeric or any(isinstance(clk.get(u), str) and re.fullmatch(r"\s*\d+(?:\.\d+)?\s*", clk[u]) for u in ("months", "days", "weeks"))
            # Round 2b: a number of days, weeks or months written into any text of the cell is a clock too
            numeric = numeric or any(isinstance(t, str) and re.search(rf"\b{_RANGE}\s*-?\s*(?:days?|weeks?|months?)\b", t, re.I) for _, t in walk(clk))
            if numeric:
                add("E_NO_CLOCK", f"{key}: no verified clock exists for this route; the clock cell is [CHECK] (no verified clock in the references), with no months, weeks or days")
        if clk and rclk and rclk.get("agreement_period"):
            check_period(key, clk, rclk["agreement_period"], add)
        if clk and rclk and rclk.get("status") == "VERIFIED-REOPENED":
            check_arithmetic(key, clk, rclk, add)
        if clk and rclk:
            if rclk["status"] != "VERIFIED-REOPENED":
                checks.append(f"[CHECK] clock of {key} is not enforced")
            elif "by_application_type" in rclk:
                at = clk.get("application_type")
                allowed = sorted({v["months"] for v in rclk["by_application_type"].values()})
                if clk.get("months") not in allowed:
                    add("E_CLOCK", f"{key}: months {clk.get('months')!r} differs from the verified values {allowed}")
                if at not in rclk["by_application_type"]:
                    add("E_CLOCK_TYPE", f"{key}: clock.application_type must be one of {sorted(rclk['by_application_type'])}; the US goal for an NME NDA or original BLA runs from the 60-day filing date, for a non-NME original NDA from receipt")
                else:
                    want = rclk["by_application_type"][at]
                    if clk.get("months") in allowed and clk.get("months") != want["months"]:
                        add("E_CLOCK", f"{key}: months {clk.get('months')!r} differs from the verified value {want['months']} for {at}")
                    if clk.get("from") != want["from"]:
                        add("E_CLOCK_TYPE", f"{key}: clock.from must be {want['from']!r} for {at}")
                if "major_amendment_extension_months" in clk and clk["major_amendment_extension_months"] != rclk.get("major_amendment_extension_months"):
                    add("E_CLOCK", f"{key}: a major amendment may extend the goal date by {rclk.get('major_amendment_extension_months')} months, not {clk['major_amendment_extension_months']!r}")
            else:
                for unit in ("months", "days"):
                    if unit in rclk and clk.get(unit) != rclk[unit]:
                        add("E_CLOCK", f"{key}: {unit} {clk.get(unit)!r} differs from the verified value {rclk[unit]}")
                if rclk.get("excluding_clock_stops") and not clk.get("excluding_clock_stops"):
                    add("E_CLOCK", f"{key}: the EU days exclude clock stops; say so (excluding_clock_stops true)")
        if any(c.get("draft") for c in rule["criteria"]) and r.get("draft_basis_acknowledged") is not True:
            add("E_DRAFT_UNMARKED", f"{key}: this route rests on a DRAFT guidance; set draft_basis_acknowledged true (and mark the guidance DRAFT wherever it is cited)")
        if r.get("market") == "EU" and "not yet law" not in (r.get("reform_note") or "").lower():
            add("E_REFORM", f"{key}: reform_note must say the EU pharma reform is not yet law and that current rules are used")
    deficiencies = [k.get("id") for k in doc.get("risks", []) if k.get("evidence_deficiency") is True]
    for r in doc.get("routes", []):
        if r.get("disposition") in ("candidate", "cannot_tell"):
            listed = set(r.get("open_record_deficiencies") or [])
            for kid in deficiencies:
                if kid not in listed:
                    add("E_DEFICIENCY_CARRY", f"{r.get('route')}: record deficiency {kid} concerns the evidence this route relies on; list it in open_record_deficiencies (no delay estimate)")
    for k in doc.get("risks", []):
        cat = k.get("category")
        if cat not in RISK_CATS:
            add("E_RISK", f"risk {k.get('id')}: unknown category {cat!r}")
            continue
        if not has_source(k):
            add("E_RISK", f"risk {k.get('id')}: no source")
        if cat == "statement_vs_record":
            for f in ("public_statement_ref", "regulatory_record_ref"):
                if not k.get(f):
                    add("E_RISK", f"risk {k.get('id')}: {f} missing (use GAP with the consequence in gaps)")
            if k.get("comparison") == "contradicts":
                for f in ("statement_quote", "record_quote"):
                    if not (isinstance(k.get(f), str) and k[f].strip()):
                        add("E_QUOTE", f"risk {k.get('id')}: a 'contradicts' row quotes the public statement and the record word for word ({f} missing) [D-R26]")
        if cat in ("manufacturing", "inspection", "cmc_readiness"):
            for f in ("facility", "inspection_source"):
                if not k.get(f):
                    add("E_RISK", f"risk {k.get('id')}: {f} missing (name it or use GAP)")
    screened = {s.get("id"): s for s in doc.get("failure_mode_screen", [])}
    risk_by_id = {k.get("id"): k for k in doc.get("risks", []) if k.get("id")}
    rl01 = screened.get("RL-01") or {}
    if rl01.get("state") == "triggered":
        refs = [t for t in re.split(r"[\s,;]+", str(rl01.get("register_ref") or "")) if t in risk_by_id]
        svr = [risk_by_id[t] for t in refs if risk_by_id[t].get("category") == "statement_vs_record"]
        no_record = lambda k: (not k.get("regulatory_record_ref")) or any(str(k["regulatory_record_ref"]).strip().upper().startswith(t) for t in ("GAP", "[GAP]", "[CHECK]", "NOT SUPPLIED", "NONE"))
        if svr and len(svr) == len(refs) and all(no_record(k) for k in svr):
            add("E_FM_STATE", "RL-01: every row it points to has no regulatory record supplied; with no record the state is 'cannot tell' with a gap [D-R3, D-R27]")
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
    for g in doc.get("gaps", []) or []:
        if not (g.get("missing") and g.get("why_it_matters")):
            add("E_GAP_FIELDS", f"gap {g.get('field')}: needs missing and why_it_matters")
    screen = doc.get("obligations_screen") or {}
    for item, spec in (rules_doc.get("obligations_screen") or {}).items():
        if item.startswith("_") or not set(spec["markets"]) & set(doc.get("markets", [])):
            continue
        if spec["status"] != "VERIFIED-REOPENED":
            msg = f"[CHECK] obligations screen item {item} is asked for but not enforced (status {spec['status']}: {spec.get('check_reason', '')})"
            if msg not in checks:
                checks.append(msg)
            continue
        e = screen.get(item)
        if not isinstance(e, dict) or e.get("state") not in SCREEN_STATES:
            add("E_OBLIGATIONS_SCREEN", f"{item}: state must be one of {SCREEN_STATES} ({spec['label']})")
        elif e["state"] == "supplied" and not has_source(e):
            add("E_OBLIGATIONS_SCREEN", f"{item}: 'supplied' needs a source")
        elif e["state"] == "gap" and not (e.get("gap") and e.get("consequence")):
            add("E_OBLIGATIONS_SCREEN", f"{item}: 'gap' needs gap and consequence")
        elif e["state"] == "not_applicable" and not (e.get("reason") or "").strip():
            add("E_OBLIGATIONS_SCREEN", f"{item}: 'not_applicable' needs a reason")
    opts = doc.get("options") or []
    if (doc.get("gaps") or []) and not opts:
        add("E_OPTIONS", "every gap needs at least one option to close it (gap, option, effort, risk, decides, recommended false)")
    for i, o in enumerate(opts):
        for f in ("gap", "option", "effort", "risk", "decides"):
            if not (isinstance(o.get(f), str) and o[f].strip()):
                add("E_OPTIONS", f"option {i}: {f} is required")
        if o.get("recommended") is not False:
            add("E_OPTIONS", f"option {i}: recommended must be false; the named reviewer decides")
    if not (isinstance(doc.get("ranking_stability"), str) and doc["ranking_stability"].strip()):
        add("E_RANKING", "ranking_stability is required: say whether the order of the top three risks changes if any one open [GAP] resolves either way")
    if not doc.get("questions_for_counsel"):
        add("E_QUESTIONS", "at least one question for counsel is required")
    for i, row in enumerate(doc.get("risks") or []):
        if not isinstance(row, dict) or row.get("category") != "litigation":
            continue
        for key in ("source", "forum", "status"):
            val = row.get(key)
            if val in (None, "", []):
                errs.append(("E_LITIGATION", f"risks[{i}].{key} needs a value or [GAP] [D-ENG8]"))
    rv = doc.get("reviewer") or {}
    import sys as _sys
    _tp = str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools")
    if _tp not in _sys.path:
        _sys.path.insert(0, _tp)
    import stop_screen as _stop
    for _c, _m in _stop.errors(doc):
        errs.append((_c, _m))
    return {"errors": errs, "warnings": warns, "checks": checks, "status": "SIGNED" if rv.get("name") and rv.get("date") else "UNSIGNED"}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    rules_path = None
    if "--rules" in argv:
        rules_path = argv[argv.index("--rules") + 1]
        args = [a for a in args if a != rules_path]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        doc = json.loads(Path(args[0]).read_text())
    except Exception as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    out = run(doc, rules_path)
    for c, m in out["errors"]:
        print(f"{c}: {m}", file=sys.stderr)
    for c, m in out["warnings"]:
        print(f"{c}: {m}", file=sys.stderr)
    print(json.dumps({"ok": not out["errors"], "status": out["status"], "error_count": len(out["errors"]), "warning_count": len(out["warnings"]), "checks": out["checks"]}, indent=2 if "--pretty" in argv else None))
    return 1 if out["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
