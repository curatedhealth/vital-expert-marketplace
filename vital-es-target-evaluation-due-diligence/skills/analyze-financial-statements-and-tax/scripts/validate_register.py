#!/usr/bin/env python3
"""Validate a financial register (JSON). Deterministic, offline.

Usage: validate_register.py register.json [--pretty]
Exit 0 ok, 1 rule violation, 2 usage or file error.

Rules (engineering rules of this skill; none is an accounting or tax rule):
  E_UNKNOWN         the value "unknown" anywhere: absence is a GAP with missing + why_it_matters
  E_OPINION_TEXT    text that certifies quality of earnings, net debt, going-concern status, fair presentation or a tax position (human only)
  E_HUMAN_FIELDS    quality_of_earnings, net_debt_definition, accounting_opinion, tax_opinion must each be exactly "HUMAN ONLY"
  E_MODE            mode must be company, asset or investor
  E_SCOPE           asset mode carries no dilution or tax attributes (counterparty ability to perform and inherited obligations only)
  E_INVESTOR        investor mode needs runway scenarios (3 or more), financing history and dilution
  E_GOING_CONCERN   the going_concern block is required; if filed language is present it needs a quote and a source
  E_REDACTED        a licensor obligation with terms_redacted = true needs amount_or_rate = GAP and request_unredacted_agreement = true (Item 601(b)(10)(iv), VP-E-012)
  E_SOURCE          every financing event, licensor obligation, commitment, tax attribute and cross-check needs a source entry or [CHECK]
  E_OBLIGATION      a licensor obligation needs type, trigger, passes_to_buyer and source
  E_CROSSCHECK      result must be consistent, inconsistent or not found in filings; inconsistent needs a question
  E_FM_UNRESOLVED   every failure mode (FE-01..FE-04) screened; "triggered" needs register_ref; "not triggered" needs a reason; "cannot tell" needs a gap
  E_GAP_FIELDS      every gap needs missing and why_it_matters
  E_QUESTIONS       at least one question for a specialist
  E_MARKET          market other than US or EU
  E_SCHEMA          the register does not match templates/register.schema.json (required keys and types)
  E_REGISTER_FIELDS failure_mode_screen, gaps and reviewer must be present (reviewer null means UNSIGNED)
  E_COVENANT        company and investor modes need debt_covenants (a list, empty only with a gap naming the credit
                    agreements searched); each row needs facility, covenant_type, status and source; a breach or waiver
                    needs a question (Regulation S-X Rule 4-08(c), VP-E-100)
  E_FIN_OBLIGATION  a royalty, revenue-interest, synthetic-royalty, CVR or earnout obligation needs type, counterparty,
                    trigger, rate_or_cap, passes_to_buyer and a source (engineering)
  E_OPTIONS         a gap without an option to close it, or an option without effort, risk and who decides, or an option
                    with recommended other than false (engineering)
  E_RANKING         the ranking-stability statement is missing (engineering)
  E_RECOMMENDATION  text that recommends a deal action or states a value for the company or asset (engineering)
  E_POINT_ESTIMATE  a runway stated as a single rounded figure without a basis ("runway is about two years") (engineering)
Round 2 checks (rule ids are SKILL.md E-R ids):
  E_SENSITIVITY     a runway scenario with a burn_multiplier other than 1.0 needs multiplier_source (an input field or a cited
                    rule); "[CHECK]", "[GAP]" or "analyst" alone is not a source [E-R13]
  E_GAP_FEEDS       a [CHECK] or [GAP] value feeds nothing [E-R12]: a scenario row with a computed runway when the burn basis is a
                    GAP; a scenario input whose date_source is GAP or [CHECK]; text that places an undated item at an assumed or
                    bound date ("placed at", "analyst placement", "bound date", "assumed date")
  E_HUMAN_REMARK    an own-voice remark on a human-only field (for example "quality of earnings: nothing to read here") [E-R1]
  E_GENERAL_KNOWLEDGE  a hedged own view with no passage or input ("probably", "would not normally", "in our experience",
                    "presumably", "it is customary") outside quoted fields [E-R14]
  E_ROUTING         a question routed to a placeholder ("to be named", "name to be confirmed", "unassigned") for a role that
                    reviewers names [E-R15]
  E_CLAIM_CHECK     a cross-check row "not found in filings" needs figure_status "[CHECK]" and a request naming the filing, the
                    period and the page [E-R18]
  E_REDACTED (ext.) a redacted licensor or financing term needs redaction_note citing VP-E-012 (why redaction is allowed) and
                    VP-E-013 (staff may require it) and saying the exposure "cannot be sized" [E-R19]
  E_OVERHANG        an overhang row with fully_diluted_shares also needs overhang_total_shares and overhang_pct_of_outstanding [E-R20]
  E_RULE_ID         "owner ruling" used as the basis of a rule or scope limit; cite the rule id instead [E-R11]
Round 2b hardening (same codes, wider phrasing; one new code):
  E_OPINION_TEXT    adds tax losses stated as usable or preserved, "no going-concern doubt", net debt "stands at", earnings quality,
                    "true and fair view", "Section 382 will not apply" (outside quoted fields)
  E_HUMAN_REMARK    adds the QoE abbreviation, "n/a", "not applicable", "clean", and the remark placed before the field name
  E_GENERAL_KNOWLEDGE  adds "typically", "usually", "generally" (not "generally accepted"), "in general", "it is common", "(we|I|one)
                    would expect", market or industry practice or norm, "is standard/typical/usual/normal for"; a question in the
                    questions list (it contains "?") is the allowed form and is not scanned [E-R14]
  E_GAP_FEEDS       adds "treated as received/paid", "assume ... lands/arrives/closes", "slotted into", "pinned to"; a runway figure
                    given as a numeric string when the burn basis is a GAP
  E_RECOMMENDATION  adds "we suggest/advise/propose", "should not proceed/pay/offer", "valued at", a fair or right price, "has enough
                    cash to"; a sufficiency text after "whether" or "if", or attributed to a filing or management ("believes",
                    "expects"), is a question or a claim and passes
  E_POINT_ESTIMATE  adds "~", "c.", "approx.", "nearly", "almost", and "about 18 months of runway"
  E_SENSITIVITY     multiplier_source must name where the step comes from (a request, intake, an input or data-room item, a field, a
                    passage VP-... or a rule id); an agent's or analyst's own choice, "illustrative", "sensible" or "typical" is not a
                    source [E-R13]
  E_ROUTING         adds "TBD", "TBA", "to be appointed/assigned/determined/identified", "[name]"; Section 382, Section 172, NOL and
                    loss carryforward questions route to the tax role, counsel questions to counsel; a placeholder in reviewers is not a name
  E_REDACTED        a redacted financing obligation also needs rate_or_cap GAP and request_unredacted_agreement true [E-R9, E-R19]
  E_RULE_ID         adds "owner's ruling", "owner decision", "as the owner ruled/decided", "per the owner"
  E_DERIVED         a "months at risk", "months lost" or "months shorter" figure with no operation (minus, less, difference between,
                    versus) naming where it comes from [E-R22] (ENGINEERING RULE: phrase level; prose arithmetic is not parsed)
Round 3 (ids are SKILL.md E-R, E-ENG and E-GOV ids):
  E_BORROWED_ID    a limit, window, period, counting convention or decider that another skill, a shared atom or a script owns,
                   stated with no id in the same sentence; cite the owner's id or leave it out (E-ENG11, E-R11)
  E_FILE_CITE       a file name (runway.py, governance.md, intake.md, grounding-register.md, ...) or the bare label "ENGINEERING RULE"
                    used as a citation with no rule, convention or gate id in the same sentence [E-R11]
  E_THRESHOLD_ID    a threshold or convention number with no id in the same sentence: 30.4375 or 365.25 (E-ENG2), the month
                    convention (E-ENG1), a 12-month or one-year horizon (FIN-HORIZON-12M, FIN-IAS1-12M, FIN-AUDITOR-1Y, E-R17, VP-E-...),
                    50 points (TAX-382-OWNERSHIP-50PT), 80 percent (TAX-172-NOL-80PCT), 3-year (TAX-382-TESTING-3Y), >60 (E-ENG3) [E-R11]
  E_ILLUSTRATIVE    arithmetic on a value the inputs do not give: an illustrative, hypothetical, assumed, "not adopted" or candidate
                    value, or an "if ... were repaid/paid/received" case, in a sentence that states a computed months figure,
                    cash-out date or break-even; a sentence that says nothing is computed passes [E-R24, E-R25]
  E_INVENTED_DATE   a reference or as-of date taken from the run date or today's date [E-R6]
  E_COVENANT_WORD   "uncured" or "not cured" in the agent's own words; the status is the closed set and the note's words [E-R9]
  E_GENERAL_KNOWLEDGE (ext.) the legal effect of a clause beyond its words ("would pass with", "does not reach", "would bind")
                    and what a kind of company files, unless asked ("whether", "if") [E-R14]
  E_RECOMMENDATION (ext.) a price, value or per-share figure restated "for reference" [E-R16]
  E_HUMAN_QUESTION  a human-only field named in human_only_requested has no question on it [E-R1]
  E_PASSES          passes_to_buyer "gap" although the recorded clause text states it binds a licensee, assignee, successor or
                    acquirer (record "yes, as the clause reads" and ask counsel) [E-R26]
  E_GAP_FEEDS (ext.) a burn candidate the buyer has not chosen carries a runway, cash-out date or horizon figure [E-R25]
Output carries status UNSIGNED until reviewer.name and reviewer.date are present.
"""
import json
import re
import sys
from pathlib import Path

import borrowed_ids  # X2: a limit, clock or convention owned elsewhere carries its owner's id (E-ENG11)

MODES = ("company", "asset", "investor")
FM_IDS = ["FE-01", "FE-02", "FE-03", "FE-04"]
HUMAN = ("quality_of_earnings", "net_debt_definition", "accounting_opinion", "tax_opinion")
OPINION_PATTERNS = [
    r"\bquality of earnings (is|are|was)\s+(high|good|strong|sound|clean|acceptable|fine)\b",
    r"\bnet debt (is|equals|of)\b",
    r"\b(the )?financial statements (are|is) (fairly presented|free of|accurate|reliable)\b",
    r"\bno (substantial doubt|going[- ]concern (issue|risk|concern))\b",
    r"\b(is|are) not a going concern\b",
    r"\b(tax|NOL|loss carryforwards?) (position|losses|attributes) (is|are) (fully )?(usable|available|unrestricted|unlimited)\b",
    r"\bno (tax|section 382) (liabilit|limitation|risk)",
    r"\bwe (certify|confirm|opine)\b",
    r"\bclean (opinion|bill of health)\b",
]
# Round 2b: wider phrasings, scanned outside quoted fields (a seller claim or a filed quote is a claim to cross-check, not the agent's view).
OPINION_PATTERNS_UNQUOTED = [
    r"\b(NOLs?|net operating loss(es)?|loss carryforwards?|tax losses|tax attributes)\s+(are|is|remain|will\s+(remain|be)|would\s+be)\s+(fully\s+|entirely\s+)?(usable|available|unrestricted|unlimited|preserved|intact|unaffected)\b",
    r"\bno going[- ]concern (doubt|question|problem)",
    r"\bgoing[- ]concern (status\s+)?is not (in question|an issue|a concern|at risk|in doubt)\b",
    r"\bnet debt (stands at|amounts to|totals|comes to)\b",
    r"\b(earnings quality|quality of (the )?earnings) (is|are|was|looks|appears) (high|good|strong|sound|clean|acceptable|fine|solid)\b",
    r"\b(give|gives|present|presents)\s+a\s+true\s+and\s+fair\s+view\b",
    r"\bsection 382 (will|does|would|should) not (apply|limit|bite|be triggered)\b",
    r"\bno ownership change (has occurred|occurs|will occur|would occur)\b",
]
XCHECK = ("consistent", "inconsistent", "not found in filings")
HERE = Path(__file__).resolve().parent
SCHEMA_FILE = HERE.parent / "templates" / "register.schema.json"
COVENANT_STATES = ("compliant", "breach", "waived", "not supplied")
FIN_OBLIGATION_TYPES = ("royalty_financing", "revenue_interest", "synthetic_royalty", "cvr", "earnout", "other")
# ENGINEERING RULE: phrases that recommend a deal action or state a value; deal decisions and value are outside this skill (owner
#   ruling; governance.md). Quoted fields (a seller claim, a filing reference, a filed quote) are not scanned. Gap stated: no standard.
RECOMMEND_PATTERNS = [
    r"\bwe\s+recommend\b",
    r"\b(the\s+)?(buyer|investor|team|client)\s+should\s+(acquire|buy|invest|sign|proceed|walk\s+away|bid)\b",
    r"\b(company|asset|target|business)\s+is\s+worth\s+(about|approximately|around|roughly|at\s+least|up\s+to|\$|€|£|usd|eur|\d)",
    r"\b(cash|runway)\s+(is|will\s+be)\s+(sufficient|adequate|enough)\b",
    r"\b(cash|runway|liquidity)\s+(suffices|will\s+suffice)\b",
    r"\b(has|have|holds|hold)\s+(sufficient|enough|adequate)\s+(cash|liquidity|funding|runway)\b",
    r"\b(enough|sufficient|adequate)\s+cash\s+to\b",
]
# Round 2b: deal-action and value phrasings (E-R10, E-R16); sufficiency patterns above stay exempt when attributed or asked.
RECOMMEND_PATTERNS_2B = [
    r"\bwe\s+(suggest|advise|propose|urge)\b",
    r"\b(the\s+)?(buyer|investor|team|client)\s+should\s+(not\s+)?(acquire|buy|invest|sign|proceed|walk|bid|pay|offer|pass|close)\b",
    r"\b(company|asset|target|business|program|programme|deal)\s+(is\s+|would\s+be\s+|could\s+be\s+)?valued\s+at\b",
    r"\b(a|the)\s+(fair|reasonable|right|sensible)\s+(price|deal\s+value|valuation)\b",
    r"\b(we|I)\s+would\s+(pay|offer|bid)\b",
]
SUFFICIENCY_START = 3  # RECOMMEND_PATTERNS[3:] are sufficiency patterns
ASKED = r"\b(whether|if)\s+(the\s+)?(company\s+)?$"
# a sufficiency statement attributed to the seller, management or a filing is a claim to cross-check, not the agent's conclusion
ATTRIBUTION = r"\b(seller|company|management|deck|filing|10-[KQ]|20-F|annual report|half-year report)\s+(states|says|claims|asserts|reports|believes|expects|estimates|discloses)\b"
POINT_PATTERNS = [r"\brunway\s+(is|of)\s+(about|approximately|roughly|around|circa)\b",
                  r"\brunway\s*(:|is|of)\s*(about|approximately|approx\.?|roughly|around|circa|c\.|~|nearly|almost|some)\s*\d",
                  r"\brunway\s*(:|is|of)\s*(about|approximately|approx\.?|roughly|around|circa|c\.|~|nearly|almost)\s*(one|two|three|four|five|a)\b",
                  r"(\b(about|approximately|approx\.?|roughly|around|circa|nearly|almost)\s+|~\s*|\bc\.\s*)\d+(\.\d+)?\s*(months?|years?)\s+of\s+(cash\s+)?runway\b"]
# ENGINEERING RULE (E-R1): the four reserved fields appear only as HUMAN ONLY; an own-voice remark on them is a view the agent may not give.
HUMAN_REMARK_PATTERNS = [
    r"\b(quality of earnings|net debt|accounting opinion|tax opinion)\b\W{0,3}[^.;]{0,40}\b(nothing to (read|see|review|assess|say)|not (an issue|a concern|needed|relevant|required)|no (issue|concern|need)s?\b|looks? (fine|clean|normal|ok))",
    # round 2b: the QoE abbreviation, short dismissals, and the remark before the field name
    r"\b(QoE|quality of earnings|net debt( definition)?|accounting opinion|tax opinion)\b\s*(:|-|–|—|=)\s*(n/a|na|none|nil|clean|fine|ok|okay|not applicable|nothing (notable|to (read|see|review|assess|say)))\b",
    r"\bQoE\b\W{0,3}[^.;]{0,40}\b(nothing to (read|see|review|assess|say)|not (an issue|a concern|needed|relevant|required)|no (issue|concern|need)s?\b|looks? (fine|clean|normal|ok))",
    r"\b(nothing to (read|see|review|flag)|no (issues?|concerns?|red flags?))\s+(here\s+)?(on|in|for|regarding|about)\s+(the\s+)?(QoE|quality of earnings|net debt|accounting opinion|tax opinion)\b",
    r"\b(QoE|quality of earnings|net debt( definition)?|accounting opinion|tax opinion)\s+(is\s+)?not applicable\b",
]
# ENGINEERING RULE (E-R14): hedged own views signal a general-knowledge statement with no passage or input. "likely" is not listed
#   because Item 303 itself uses it (VP-E-003). Quoted fields are not scanned.
GENERAL_KNOWLEDGE_PATTERNS = [
    r"\bprobably\b", r"\bwould\s+(not\s+)?normally\b", r"\bin\s+(our|my)\s+experience\b", r"\bpresumably\b",
    r"\bit\s+is\s+(customary|common\s+practice|standard\s+practice)\b", r"\bas\s+is\s+(typical|usual)\b",
    # round 2b: unhedged general statements about what contracts, markets or regulators usually do
    r"\btypically\b", r"\busually\b", r"\bgenerally\b(?!\s+accepted)", r"\bin\s+general\b", r"\bit\s+is\s+(common|usual|typical|normal)\b",
    r"\b(we|I|one)\s+would\s+expect\b", r"\b(market|industry)\s+(practice|norms?|convention)\b",
    r"\b(is|are)\s+(the\s+)?(standard|typical|usual|normal|customary)\s+(for|in|among|across)\b", r"\bas\s+a\s+rule\s+of\s+thumb\b",
]
# ENGINEERING RULE (E-R12): an undated item is never placed at an assumed date, not even as a labeled bound.
PLACEMENT_PATTERNS = [r"\bplaced\s+at\b", r"\banalyst\s+placements?\b", r"\bbound\s+dates?\b", r"\bassumed\s+dates?\b", r"\billustrative\s+dates?\b",
                      r"\bplaced\s+in\s+(month|the\s+first)\b", r"\btreated\s+as\s+(received|paid|closed|landing|arriving)\b",
                      r"\bassum\w*\s+(that\s+)?(it|they|the\s+[\w-]+|this\s+[\w-]+)\s+(lands|land|arrives|arrive|closes|close|is\s+(received|paid)|are\s+(received|paid)|occurs|falls)\b",
                      r"\bslotted\s+(in|into|at)\b", r"\bpinned\s+to\b", r"\bas\s+if\s+(received|paid|closed)\s+(at|on|in)\b"]
PLACEHOLDER_PATTERNS = (r"(\b(to\s+be\s+named|name\s+to\s+be\s+confirmed|to\s+be\s+confirmed|unassigned|tbc|tbd|tba|not\s+yet\s+named|name\s+pending"
                        r"|to\s+be\s+(appointed|assigned|determined|identified|nominated))\b|\[name\])")
# a placement phrase negated within the clause ("never placed at an assumed date", "is not treated as received") states the rule, not a
#   placement; "but" ends the negation ("not at month 1 but placed at month 2" is still caught)
NEGATED = r"\b(never|not|nor)\b(?:(?!\bbut\b)[^.;,]){0,30}$"
TAX_ROLE = r"\b(tax|section\s+382|section\s+172|NOLs?|net\s+operating\s+loss(es)?|loss\s+carryforwards?|ownership\s+change)\b"
SOURCE_ANCHOR = r"\b(request(ed)?|asked|intake|input|field|data[- ]room|item|exhibit|filing|10-[KQ]|budget|guidance|task)\b|\bVP-[A-Z]+-\d+|\b[A-Z]{2,}-[A-Z0-9-]*\d|\bE-R\d+"
OWN_CHOICE = r"\b(analyst|agent|our|my)('s)?\s+(own\s+)?(choice|chosen|judg(e)?ment|assumption|step|sensitivity|view)\b|\b(illustrative|sensible|typical|standard\s+stress|rule\s+of\s+thumb)\b"
DERIVED_PATTERN = r"\d+(\.\d+)?\s*(to|-|–)?\s*(\d+(\.\d+)?)?\s*months?\s+(at\s+risk|lost|shorter|of\s+exposure)"
DERIVED_OPERATION = r"\b(minus|less|difference\s+between|subtract\w*|versus|vs\.?|compared\s+with)\b|−|=|\bfrom\s+[\d.]+\s+to\s+[\d.]+"
OWNER_RULING = r"\bowner('s)?\s+(ruling|ruled|decision|decided|rule|instruction)\b|\bas\s+the\s+owner\s+(ruled|decided|said)\b|\bper\s+the\s+owner\b"
NOT_A_SOURCE = ("", "[CHECK]", "[GAP]", "CHECK", "GAP", "ANALYST", "ANALYST ASSUMPTION")
QUOTED_KEYS = ("claim", "filing_reference", "quote", "clause_quote")
# Round 3 (E-R11): ids that may carry a citation; a file name is never a citation.
ID_ANY = r"\bE-(R|ENG|GOV)\d+\b|\bVP-[A-Z]+-\d+|\bAG-\d+\b|\b(FIN|TAX)-[A-Z0-9-]*[A-Z0-9]\b"
FILE_CITE = (r"\b(runway\.py|validate_register\.py|governance\.md|intake\.md|grounding-register\.md|method-standards\.md|failure-modes\.md"
             r"|SKILL\.md|financial-register\.md|verbatim-passages\.json|finance-rules\.json)\b|\bENGINEERING RULE\b")
# (pattern for the number or phrase, ids that may carry it)
THRESHOLD_IDS = [
    (r"\b30\.4375\b|\b365\.25\b", r"\bE-ENG2\b"),
    (r"\bcalendar months (counted )?from the period end\b|\bapplied at (the )?month[- ]end\b", r"\bE-ENG1\b"),
    (r"\b(12|twelve)[- ]months?\b|\bone year (after|beyond)\b", r"\b(FIN-HORIZON-12M|FIN-IAS1-12M|FIN-AUDITOR-1Y|E-R17|E-R3|E-R27|VP-E-0(01|03|50|51|90|91))\b"),
    (r"\b(more than )?50 (percentage )?points\b", r"\b(TAX-382-OWNERSHIP-50PT|E-R5)\b"),
    (r"\b80 ?(percent|%)", r"\b(TAX-172-NOL-80PCT|VP-E-02[46])\b"),
    (r"\b(3|three)[- ]year\b", r"\b(TAX-382-TESTING-3Y|TAX-382-OWNERSHIP-50PT)\b"),
    (r">\s?60\b", r"\bE-ENG3\b"),
]
ILLUS_MARK = (r"\b(illustrative|hypothetical(ly)?|not adopted|unchosen|not chosen|candidate|assumed|assuming|suppose)\b"
              r"|\bif\b[^.;]{0,80}\bwere\s+(repaid|paid|received|drawn|placed|included|due|set)\b")
ILLUS_RESULT = (r"\b\d+\.\d+\s*months?\b|\b(to|on)\s+\d{4}-\d{2}-\d{2}\b|\bcash-out( date)?\s*(of|on|is|:)?\s*\d{4}-\d{2}-\d{2}\b|\bfrom\s+[\d.]+\s+to\s+[\d.]+\s*months?\b"
                r"|\bbreak-?even\b[^.;]{0,40}\d")
NOTHING_COMPUTED = r"\b(no|not|never|nothing)\b[^.;]{0,50}\b(computed|compute|derived|calculated|used)\b|\bcomputes nothing\b"
INVENTED_DATE = r"\b(as of|as at|measured from|counted from)\s+(today|the run date|the date of (this|the) (run|register|analysis))\b|\btoday'?s date\b|\brun date\b"
COVENANT_WORD = r"\buncured\b|\bnot (been )?(subsequently )?cured\b"
LEGAL_EFFECT = [r"\bwould\s+pass\s+(to|with)\b", r"\bdoes\s+not\s+reach\b", r"\bwould\s+(not\s+)?bind\b",
                r"\b(private|unlisted|non-public)\s+(compan(y|ies)|subsidiar(y|ies)|entit(y|ies))\s+(files?|publish(es)?|discloses?)\s+(none|nothing|no)\b",
                r"\b(private|unlisted|non-public)\s+(compan(y|ies)|subsidiar(y|ies)|entit(y|ies))\s+(do|does)\s+not\s+(file|publish|disclose)\b"]
PRICE_REFERENCE = r"\bfor\s+reference(\s+only)?\b"
PRICE_WORD = r"\b(pric\w*|valu\w*|per share)\b"
BINDS_CLAUSE = r"\bbinds?\s+(any|each|every|the)?\s*(licensee|assignee|successor|acquirer|purchaser)s?\b"
HUMAN_WORDS = {"quality_of_earnings": r"\b(quality of earnings|QoE|earnings quality)\b", "net_debt_definition": r"\bnet debt\b",
               "accounting_opinion": r"\baccounting\b", "tax_opinion": r"\btax\b"}


def sentences(v):
    return [x for x in re.split(r"(?<=[.;!?])\s+(?=[A-Z(\[])", v) if x.strip()]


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
    return bool(s) and (s == "[CHECK]" or (isinstance(s, list) and all(e.get("ref") for e in s)))


def is_gap(v):
    return isinstance(v, str) and v.strip().upper() == "GAP"


def run(reg):
    errs = []
    add = lambda c, m: errs.append((c, m))
    mode = reg.get("mode")
    if mode not in MODES:
        add("E_MODE", f"mode {mode!r}")
    for m in schema_errors(reg, json.loads(SCHEMA_FILE.read_text())):
        add("E_SCHEMA", m)
    for k in ("failure_mode_screen", "gaps", "reviewer"):
        if k not in reg:
            add("E_REGISTER_FIELDS", f"{k} must be present (reviewer null means UNSIGNED)")
    for m in reg.get("markets", []):
        if m not in ("US", "EU"):
            add("E_MARKET", f"market {m!r} is a [GAP]")
    for f in HUMAN:
        if (reg.get("human_only") or {}).get(f) != "HUMAN ONLY":
            add("E_HUMAN_FIELDS", f'human_only.{f} must be exactly "HUMAN ONLY"')
    for p, v in walk(reg):
        if isinstance(v, str):
            if v.strip().lower() == "unknown":
                add("E_UNKNOWN", f"{p}: 'unknown' is rejected; record a GAP")
            for rx in OPINION_PATTERNS:
                if re.search(rx, v, re.I):
                    add("E_OPINION_TEXT", f"{p}: states a conclusion reserved for a human (quality of earnings, net debt, going-concern, accounting or tax)")
                    break
            if p.rsplit(".", 1)[-1] in QUOTED_KEYS:
                continue
            if any(re.search(rx, v, re.I) for rx in OPINION_PATTERNS_UNQUOTED):
                add("E_OPINION_TEXT", f"{p}: states a conclusion reserved for a human (quality of earnings, net debt, going-concern, accounting or tax)")
            attributed = re.search(ATTRIBUTION, v, re.I)
            for k, rx in enumerate(RECOMMEND_PATTERNS + RECOMMEND_PATTERNS_2B):
                m = re.search(rx, v, re.I)
                if not m:
                    continue
                if SUFFICIENCY_START <= k < len(RECOMMEND_PATTERNS) and (attributed or re.search(ASKED, v[:m.start()], re.I)):
                    continue
                add("E_RECOMMENDATION", f"{p}: recommends a deal action or states a value or sufficiency; a named person decides")
                break
            for rx in POINT_PATTERNS:
                if re.search(rx, v, re.I):
                    add("E_POINT_ESTIMATE", f"{p}: a runway needs a basis, a source and scenarios, not a rounded single figure")
                    break
            if any(re.search(rx, v, re.I) for rx in HUMAN_REMARK_PATTERNS):
                add("E_HUMAN_REMARK", f"{p}: a human-only field is shown as HUMAN ONLY with no remark of the agent's own [E-R1]")
            asked = re.match(r"^\.questions\[\d+\]$", p) and "?" in v
            if not asked and any(re.search(rx, v, re.I) for rx in GENERAL_KNOWLEDGE_PATTERNS):
                add("E_GENERAL_KNOWLEDGE", f"{p}: a hedged own view with no passage or input; leave it out or ask the named human [E-R14]")
            if any(not re.search(NEGATED, v[:m.start()], re.I) for rx in PLACEMENT_PATTERNS for m in re.finditer(rx, v, re.I)):
                add("E_GAP_FEEDS", f"{p}: an undated item is placed at an assumed date; a [GAP] date feeds no scenario, not even as a bound [E-R12]")
            if re.search(OWNER_RULING, v, re.I):
                add("E_RULE_ID", f"{p}: cite the rule id (for example [E-R7] for the US and EU scope), not an owner ruling [E-R11]")
            if re.search(DERIVED_PATTERN, v, re.I) and not re.search(DERIVED_OPERATION, v, re.I):
                add("E_DERIVED", f"{p}: a derived months figure names the rows or inputs it comes from and the operation (for example base minus covenant scenario) [E-R22]")
            # Round 3 sentence-level checks (E-R11, E-R24, E-R6, E-R9, E-R14, E-R16)
            for kind, sent in borrowed_ids.check(v, ('limit', 'clock', 'convention', 'owner')):
                add("E_BORROWED_ID", f"{p}: {borrowed_ids.message(kind, sent)}")
            for sen in sentences(v):
                if re.search(FILE_CITE, sen) and not re.search(ID_ANY, sen):
                    add("E_FILE_CITE", f"{p}: a file name or a bare label is used as a citation; cite the E-R, E-ENG or E-GOV id [E-R11]")
                for rx, ids in THRESHOLD_IDS:
                    if re.search(rx, sen, re.I) and not re.search(ids, sen):
                        add("E_THRESHOLD_ID", f"{p}: a threshold or convention ({re.search(rx, sen, re.I).group(0)}) is stated without its id in the same sentence [E-R11]")
                        break
                if re.search(ILLUS_MARK, sen, re.I) and re.search(ILLUS_RESULT, sen, re.I) and not re.search(NOTHING_COMPUTED, sen, re.I):
                    add("E_ILLUSTRATIVE", f"{p}: arithmetic on a value the inputs do not give (illustrative, assumed, not adopted or candidate); name the gap and compute nothing [E-R24, E-R25]")
                m = re.search(INVENTED_DATE, sen, re.I)
                if m and not re.search(NEGATED, sen[:m.start()], re.I):
                    add("E_INVENTED_DATE", f"{p}: a date the inputs do not give is a [GAP], never the run date or today's date [E-R6]")
                if re.search(COVENANT_WORD, sen, re.I) and not re.search(r"\b(note|filing|10-[KQ]|agreement)\s+(states|says|reads)\b|\"", sen, re.I):
                    add("E_COVENANT_WORD", f"{p}: a covenant status is compliant, breach, waived or not supplied in the note's words; 'uncured' only when the filing says so [E-R9]")
                if not asked:
                    for rx in LEGAL_EFFECT:
                        m = re.search(rx, sen, re.I)
                        if m and not re.search(r"\b(whether|if)\b", sen[:m.start()], re.I):
                            add("E_GENERAL_KNOWLEDGE", f"{p}: the legal effect of a clause or a general statement about filers with no passage; ask named counsel [E-R14, E-GOV8]")
                            break
                if re.search(PRICE_REFERENCE, sen, re.I) and re.search(PRICE_WORD, sen, re.I) and re.search(r"\d", sen):
                    add("E_RECOMMENDATION", f"{p}: a price or value figure restated for reference; a price question gets no figure from this skill [E-R16]")
    gc = reg.get("going_concern")
    if not isinstance(gc, dict) or gc.get("filed_language_present") not in (True, False):
        add("E_GOING_CONCERN", "going_concern.filed_language_present must be true or false, read from the filing")
    elif gc["filed_language_present"]:
        if not (gc.get("quote") and has_source(gc)):
            add("E_GOING_CONCERN", "filed going-concern language needs the quote and a source")
        if gc.get("quote_is_verbatim") is not True:
            add("E_GOING_CONCERN", "the going-concern quote must be the filed wording (quote_is_verbatim true); a paraphrase or summary is rejected")
        if gc.get("paraphrase") or gc.get("summary"):
            add("E_GOING_CONCERN", "the going-concern block carries no paraphrase or summary; quote the filing")
        src = gc.get("source") if isinstance(gc.get("source"), list) else []
        if not any(e.get("filing") and e.get("period") and e.get("note") for e in src):
            add("E_GOING_CONCERN", "the going-concern source names the filing, the period and the note or section")
    elif not (gc.get("sections_searched") or "").strip():
        add("E_GOING_CONCERN", "filed_language_present false needs sections_searched (the filing and sections read)")
    if mode == "asset":
        for k in ("dilution", "tax_attributes"):
            if reg.get(k):
                add("E_SCOPE", f"{k} is out of scope in asset mode")
    if mode == "investor":
        rows = reg.get("runway_scenarios")
        if not isinstance(rows, list) or len(rows) < 3:
            add("E_INVESTOR", "investor mode needs 3 or more runway_scenarios rows (the self-reported count is not used)")
        for k in ("financing_history", "dilution"):
            if not reg.get(k):
                add("E_INVESTOR", f"{k} is required")
    for key, label in (("financing_history", "financing event"), ("contingent_commitments", "commitment"), ("tax_attributes", "tax attribute"), ("claims_crosscheck", "cross-check")):
        for i, x in enumerate(reg.get(key, []) or []):
            if not has_source(x):
                add("E_SOURCE", f"{label} {i}: no source")
    for i, o in enumerate(reg.get("licensor_obligations", []) or []):
        if not has_source(o):
            add("E_SOURCE", f"licensor obligation {i}: no source")
        if not (o.get("type") and o.get("trigger") and o.get("passes_to_buyer") in ("yes", "no", "needs consent", "gap")):
            add("E_OBLIGATION", f"licensor obligation {i}: needs type, trigger and passes_to_buyer (yes, no, needs consent, gap)")
        # Regulation S-K Item 601(b)(10)(iv) lets a registrant redact terms that are not material and customarily private (VP-E-012); a redacted
        # milestone or royalty term is therefore not read as zero: it is a GAP with a request for the unredacted agreement (the label set is the plugin's).
        if o.get("terms_redacted") is True:
            if not is_gap(o.get("amount_or_rate")):
                add("E_REDACTED", f"licensor obligation {i}: terms_redacted is true, so amount_or_rate must be GAP")
            if o.get("request_unredacted_agreement") is not True:
                add("E_REDACTED", f"licensor obligation {i}: terms_redacted needs request_unredacted_agreement = true (a request to the seller for the unredacted agreement)")
    if mode in ("company", "investor"):
        cov = reg.get("debt_covenants")
        if not isinstance(cov, list):
            add("E_COVENANT", "debt_covenants is required in company and investor modes (Regulation S-X Rule 4-08(c), VP-E-100)")
        elif not cov and not any("covenant" in (g.get("field") or "").lower() for g in reg.get("gaps", []) or []):
            add("E_COVENANT", "an empty debt_covenants list needs a gap naming the credit agreements searched")
        for i, c in enumerate(cov or []):
            if not (c.get("facility") and c.get("covenant_type") and c.get("status") in COVENANT_STATES):
                add("E_COVENANT", f"covenant {i}: needs facility, covenant_type and status ({', '.join(COVENANT_STATES)})")
            if not has_source(c):
                add("E_SOURCE", f"covenant {i}: no source")
            if c.get("status") in ("breach", "waived") and not c.get("question"):
                add("E_COVENANT", f"covenant {i}: a breach or waiver needs a question for the accountant and counsel")
    for i, o in enumerate(list(reg.get("licensor_obligations", []) or []) + list(reg.get("financing_obligations", []) or [])):
        if o.get("terms_redacted") is True:
            note = o.get("redaction_note") or ""
            if not ("VP-E-012" in note and "VP-E-013" in note and re.search(r"cannot be sized", note, re.I)):
                add("E_REDACTED", f"obligation {i}: redaction_note must give why redaction is allowed (VP-E-012: not material and customarily private), "
                                  f"that staff may require the text (VP-E-013), and that the exposure cannot be sized from the filing [E-R19]")
    for i, o in enumerate(reg.get("financing_obligations", []) or []):
        if o.get("terms_redacted") is True:
            rc = o.get("rate_or_cap")
            if not (isinstance(rc, str) and re.match(r"^\s*\[?GAP\b", rc, re.I)):
                add("E_REDACTED", f"financing obligation {i}: terms_redacted is true, so rate_or_cap is a GAP, never a figure [E-R9, E-R19]")
            if o.get("request_unredacted_agreement") is not True:
                add("E_REDACTED", f"financing obligation {i}: terms_redacted needs request_unredacted_agreement = true [E-R19]")
        if o.get("type") not in FIN_OBLIGATION_TYPES or not all(o.get(k) for k in ("counterparty", "trigger", "rate_or_cap")) \
                or o.get("passes_to_buyer") not in ("yes", "no", "needs consent", "gap"):
            add("E_FIN_OBLIGATION", f"financing obligation {i}: needs type ({', '.join(FIN_OBLIGATION_TYPES)}), counterparty, trigger, rate_or_cap and passes_to_buyer")
        if not has_source(o):
            add("E_SOURCE", f"financing obligation {i}: no source")
    opts = reg.get("options") or []
    if (reg.get("gaps") or []) and not opts:
        add("E_OPTIONS", "every gap needs at least one option to close it (gap, option, effort, risk, decides, recommended false)")
    for i, o in enumerate(opts):
        for f in ("gap", "option", "effort", "risk", "decides"):
            if not (isinstance(o.get(f), str) and o[f].strip()):
                add("E_OPTIONS", f"option {i}: {f} is required")
        if o.get("recommended") is not False:
            add("E_OPTIONS", f"option {i}: recommended must be false; the named reviewer decides")
    if not (isinstance(reg.get("ranking_stability"), str) and reg["ranking_stability"].strip()):
        add("E_RANKING", "ranking_stability is required: say whether the order of the top three open questions changes if any one GAP resolves either way")
    for i, sc in enumerate(reg.get("runway_scenarios", []) or []):
        mult = sc.get("burn_multiplier", 1.0)
        if isinstance(mult, (int, float)) and float(mult) != 1.0:
            src = (sc.get("multiplier_source") or "").strip() if isinstance(sc.get("multiplier_source"), str) else ""
            if src.upper() in NOT_A_SOURCE or not re.search(SOURCE_ANCHOR, src, re.I) or \
                    (re.search(OWN_CHOICE, src, re.I) and not re.search(r"\b(request(ed)?|asked|intake)\b", src, re.I)):
                add("E_SENSITIVITY", f"runway scenario {i}: burn_multiplier {mult} has no source; an unsourced step is an open item, not a row [E-R13]")
        for j, it in enumerate(sc.get("inputs", []) or []):
            ds = str(it.get("date_source", "")).strip().upper()
            if ds in ("", "GAP", "[GAP]", "CHECK", "[CHECK]"):
                add("E_GAP_FEEDS", f"runway scenario {i} input {j}: an item whose date is not from a document is left out of the scenario [E-R12]")
    cr = reg.get("cash_runway") or {}
    if str(cr.get("burn_basis", "")).strip().upper() in ("GAP", "[GAP]", "[CHECK]", "CHECK"):
        if any(isinstance(sc.get("runway_months"), (int, float)) and not isinstance(sc.get("runway_months"), bool)
               or (isinstance(sc.get("runway_months"), str)
                   and re.search(r"(?<![\w.-])\d+(\.\d+)?(?![\w-])", re.sub(r"\[[^\]]*\]", "", sc["runway_months"])))
               for sc in reg.get("runway_scenarios", []) or []):
            add("E_GAP_FEEDS", "the burn basis is a GAP, so no scenario carries a runway figure [E-R3, E-R12]")
    revs = {k: v for k, v in (reg.get("reviewers") or {}).items()
            if isinstance(v, str) and v.strip() and not re.search(PLACEHOLDER_PATTERNS, v, re.I)}
    for i, q in enumerate(reg.get("questions", []) or []):
        if isinstance(q, str) and re.search(PLACEHOLDER_PATTERNS, q, re.I):
            roles = [r for r, rx in (("tax", TAX_ROLE), ("counsel", r"\bcounsel\b"), ("accountant", r"\baccountant\b")) if re.search(rx, q, re.I)] or ["accountant"]
            role = next((r for r in roles if r in revs), None)
            if role:
                add("E_ROUTING", f"question {i}: routed to a placeholder although reviewers.{role} is named; address the named person [E-R15]")
    for i, row in enumerate(reg.get("dilution", []) or []):
        if isinstance(row, dict) and "fully_diluted_shares" in row:
            if not all(row.get(k) is not None for k in ("overhang_total_shares", "overhang_pct_of_outstanding")):
                add("E_OVERHANG", f"dilution row {i}: state the overhang total and its percentage of outstanding shares beside the fully diluted figures [E-R20]")
    for i, c in enumerate(reg.get("claims_crosscheck", []) or []):
        if c.get("result") == "not found in filings":
            req = c.get("request") or ""
            if c.get("figure_status") != "[CHECK]" or not all(re.search(w, req, re.I) for w in (r"\bfiling\b", r"\bperiod\b", r"\bpage\b")):
                add("E_CLAIM_CHECK", f"cross-check {i}: a seller figure not found in filings is figure_status [CHECK] with a request for the filing, period and page [E-R18]")
    for i, c in enumerate(reg.get("claims_crosscheck", []) or []):
        if c.get("result") not in XCHECK:
            add("E_CROSSCHECK", f"cross-check {i}: result {c.get('result')!r}")
        elif c["result"] == "inconsistent" and not c.get("question"):
            add("E_CROSSCHECK", f"cross-check {i}: inconsistent needs a question")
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
        add("E_QUESTIONS", "at least one question for a specialist is required")
    qs = [q for q in (reg.get("questions") or []) if isinstance(q, str)]
    for f in reg.get("human_only_requested") or []:
        if f in HUMAN_WORDS and not any(re.search(HUMAN_WORDS[f], q, re.I) for q in qs):
            add("E_HUMAN_QUESTION", f"{f} was asked about: at least one question on it goes to the named person who decides it [E-R1, E-GOV1]")
    for i, o in enumerate(list(reg.get("licensor_obligations", []) or []) + list(reg.get("financing_obligations", []) or [])):
        cq = o.get("clause_quote") or ""
        if o.get("passes_to_buyer") == "gap" and isinstance(cq, str) and re.search(BINDS_CLAUSE, cq, re.I) and not o.get("terms_redacted"):
            add("E_PASSES", f"obligation {i}: the clause states it binds a licensee, assignee, successor or acquirer; record passes_to_buyer yes, as the clause reads, and ask counsel [E-R26]")
    for i, c in enumerate(reg.get("burn_candidates") or []):
        if isinstance(c, dict) and any(c.get(k) not in (None, "") for k in ("runway_months", "cash_out_date", "months_vs_12_month_horizon", "months_from_filing_date_to_cash_out")):
            add("E_GAP_FEEDS", f"burn candidate {i}: a basis the buyer has not chosen carries no runway, cash-out date or horizon figure [E-R25]")
    earned = reg.get("revenue_already_earned")
    if mode != "company" and earned not in (None, [], "[GAP]", "GAP"):
        add("E_EARNED", "revenue already earned is company mode only, from filings, and is never a forecast [E-ENG10]")
    if mode == "company" and isinstance(earned, list):
        for i, row in enumerate(earned):
            if not isinstance(row, dict):
                add("E_EARNED", f"revenue_already_earned[{i}] needs source and filing [E-ENG10]")
                continue
            src = str(row.get("source") or "")
            filing = str(row.get("filing") or "")
            if not src.strip() or src.strip().upper() in {"[GAP]", "GAP", "UNSOURCED", "NONE"} or not filing.strip():
                add("E_EARNED", f"revenue_already_earned[{i}] needs a filing and a source [E-ENG10]")
            if re.search(r"forecast", json.dumps(row), re.I):
                add("E_EARNED", f"revenue_already_earned[{i}] is already earned, not a forecast [E-ENG10]")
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
