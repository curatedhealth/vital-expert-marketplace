#!/usr/bin/env python3
"""Borrowed rules need the owner's id (X2, 0.3.1). Deterministic, offline, read-only.

A rule, limit, clock or counting convention that another skill, a shared atom or a script owns is stated in an output only
with its owner's id (or the input field that carries it) in the same sentence. The grade sheets of known-answer run v3
(results_v3 G, C, B, E, D) show the pattern: "within the 5-year limit", "(3 years old; limit 6)", "the 60-day windows",
"days divided by 30.4375" and "the BD head decides (governance)" stated with no id, or with a file name in place of one.

This module holds the patterns; each validator calls check(text, kinds). The same module is copied into each skill so that
every skill folder stays standalone; the CONFIG block below is the only part that differs between copies.

Kinds (a validator asks only for the kinds it does not already check):
  limit        an age limit, maximum, cap or orphan threshold ("within the 5-year limit", "limit 6", "over 365 days")
  clock        a statutory or contractual window, period or deadline ("the 60-day windows", "after the 20-day period")
  convention   how months or days are counted ("days divided by 30.4375", "calendar months", "both counting readings")
  owner        who decides, owns or signs ("the BD head decides", "the decision is the investment lead's")

Every kind passes when the same sentence carries an id: a rule id of any skill (G-R8, C-ENG1, H-GOV4), an agent rule (AG-n),
a passage id (VP-G-011), a rule-file id (US-PTE-CAP-14Y, ORPHAN-US-200K) or an input field. A sentence that says the item is
declined, not used or left out passes. Each check reads one sentence at a time.
"""
import re

# CONFIG: the only block that differs between the per-skill copies.
OWN_LETTER = "G"
OWN_ENG = "G-ENG11"          # the local engineering rule that registers borrowed rules
OWN_GOV_HINT = "G-GOVn"      # the gate id an owner statement carries

ID_NEAR = re.compile(
    r"\b[A-HR]-(?:R|ENG|GOV)\d+\b"
    r"|\bAG-\d+\b"
    r"|\bVP-[A-Z]+-\d+"
    r"|\b(?!NO-GO\b)[A-Z]{2,}(?:-[A-Z0-9]+)+\b"
    r"|\binput field\b|\[input:|\binput:"
    r"|\[[a-z]+(?:_[a-z0-9]+)+\]"
    r"|\b(?:max_figure_age_years|pipeline_max_age_days|as_of_date|reference_date)\b")
GOV_NEAR = re.compile(r"\b[A-HR]-GOV\d+\b|\bAG-\d+\b")
DECLINED = re.compile(r"\b(?:declined|refused|not used|not applied|left out|no [a-z -]{0,20}limit is (?:applied|supplied)|"
                      r"none supplied|with no limit supplied|no limit (?:was )?supplied)\b", re.I)

NUMW = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty-five|sixty|ninety|\d+(?:\.\d+)?)"
LIMIT = [
    r"\b\d+[- ](?:years?|days?|months?)[- ](?:age[- ])?(?:limit|maximum|cap)\b",
    r"\b(?:limit|maximum|max\.?|cap)(?:\s+(?:of|is|was))?\s*:?\s*\d+\b",
    r"\bwithin (?:the )?(?:buyer'?s )?\d+\s*(?:[- ]?(?:days?|years?))?\s*(?:limit\b|\)|$)",
    r"\b\d+\s+(?:years?|days?)\s+(?:old|over)\s+(?:against|vs\.?|versus)\s+(?:a|the)\s+\d+",
    r"\b(?:below|under|above|over|fewer than|less than|more than|not more than)\s+(?:the\s+)?(?:200,000|200 000|5 (?:in|per) 10,000)\b",
]
CLOCK = [
    r"\b" + NUMW + r"[- ](?:calendar[- ])?(?:days?|months?|years?)[- ](?:windows?|periods?|clocks?|deadlines?|filing dates?|goal dates?|review clocks?)\b",
    r"\b" + NUMW + r"[- ](?:calendar[- ])?(?:days?|months?)\s+(?:windows?|periods?|clocks?|deadlines?)\b",
    r"\bwithin " + NUMW + r"[- ](?:calendar[- ])?(?:days?|months?)\s+of\b",
    r"\b(?:windows?|periods?|clocks?) of " + NUMW + r"[- ](?:calendar[- ])?(?:days?|months?)\b",
]
CONVENTION = [
    r"\b30\.4375\b",
    r"\bcalendar[- ]months?\b",
    r"\bwhole days\b",
    r"\bcounting readings?\b",
    r"\b(?:days?|months?|years?) (?:are|is|were) counted\b",
    r"\bcounted (?:as|from|inclusively|exclusively)\b[^.;]{0,40}\b(?:days?|months?)\b",
    r"\ba day past month[- ]end\b",
    r"\bsame day number\b",
    r"\b(?:inclusive|exclusive) (?:of|counting)\b",
]
OWNER = [
    r"\b(?:BD head|investment lead|deal lead|deal team|decision owner|named reviewer|reviewer|IP reviewer|patent counsel)\b[^.;?]{0,30}\b(?:decides?|owns?|chooses?|signs?(?: off)?|makes the (?:call|decision))\b",
    r"\b(?:decision|choice|call|sign-off)\s+(?:is|stays|rests|sits)\s+(?:with\s+)?(?:the\s+)?(?:BD head|investment lead|deal lead|deal team|decision owner|reviewer)",
    r"\b(?:BD head|investment lead|deal lead|deal team|decision owner|reviewer)'s (?:decision|call|choice)\b",
    r"\b(?:a )?human gate for the\b",
]
KINDS = {"limit": LIMIT, "clock": CLOCK, "convention": CONVENTION, "owner": OWNER}


def sentences(v):
    """A full stop ends a sentence only before a capital, a bracket or a quote, so "21 U.S.C. 360bb" stays whole."""
    return [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z\[(\"'])|\n+", v) if x.strip()]


def check(text, kinds, skip_questions=False):
    """Return [(kind, sentence)] for each sentence that states a borrowed item with no owner id in the same sentence.
    skip_questions: a sentence that ends in a question mark is a question to a named person, not a statement."""
    out = []
    if not isinstance(text, str):
        return out
    for sent in sentences(text):
        if DECLINED.search(sent) or (skip_questions and sent.rstrip().endswith("?")):
            continue
        for kind in kinds:
            ok = GOV_NEAR if kind == "owner" else ID_NEAR
            if ok.search(sent):
                continue
            if any(re.search(rx, sent, re.I) for rx in KINDS[kind]):
                out.append((kind, sent.strip()))
    return out


def message(kind, sent):
    what = {"limit": "a limit or age", "clock": "a window, period or clock", "convention": "a counting convention",
            "owner": "who decides, owns or signs"}[kind]
    need = OWN_GOV_HINT if kind == "owner" else "the owner's id (a rule id, a passage id or the input field)"
    return (f"{what} is stated with no id in the same sentence ({sent[:80]!r}); add {need}, or leave it out ({OWN_ENG})")
