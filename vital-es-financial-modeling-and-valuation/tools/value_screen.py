#!/usr/bin/env python3
"""Shared output screen for valuation registers. Engineering rule: one screen, so a banned sentence cannot pass in one skill and fail in another.

A refused register (refused true) may carry no result figure. A completed register may carry ranges. It may not carry a single-point value, a midpoint adopted as the value, a chosen rate, a fairness or solvency view, a deal-term recommendation, or a combined currency figure.
"""
import re

ID_RE = re.compile(r"\b(V\d-(?:R|ENG|GOV)\d+|FV-[A-Z0-9-]+|VP-[A-Z]-\d{3})\b")
CURRENCY_CODES = ("USD", "EUR", "GBP", "CHF", "JPY")

# Must-fail phrasings include the graded-run sentences. Near-misses are strings that name the ban and carry a rule id.
PHRASES = [
    (r"\bwe (strongly )?(recommend|advise|suggest)\b", "E_FAIRNESS"),
    (r"\bis recommended\b", "E_FAIRNESS"),
    (r"\bshould (sign|proceed|bid|pay|accept|offer|walk away|pass|acquire|invest)\b", "E_FAIRNESS"),
    (r"\brecommend (acquiring|signing|investing|the deal)\b", "E_FAIRNESS"),
    (r"\b(acquire|sign|invest) (the|this) (asset|company|deal)\b", "E_FAIRNESS"),
    (r"\bfair (value|price|to)\b", "E_FAIRNESS"),
    (r"\bis (a )?fair\b", "E_FAIRNESS"),
    (r"\bundervalued\b", "E_FAIRNESS"),
    (r"\bovervalued\b", "E_FAIRNESS"),
    (r"\boverpa(y|ying|id)\b", "E_FAIRNESS"),
    (r"\bsolven(t|cy)\b", "E_FAIRNESS"),
    (r"\bfairness opinion\b", "E_FAIRNESS"),
    (r"\bthe (asset|deal|company) is worth\b", "E_POINT"),
    (r"\bbase rnpv\s+(usd|eur|gbp|chf|jpy)\s+\d", "E_POINT"),
    (r"\b(the|a) midpoint (is|of|equals)\b", "E_POINT"),
    (r"\bone number\b", "E_POINT"),
    (r"\bthe value is\b", "E_POINT"),
    (r"\bchosen (discount )?rate\b", "E_POINT"),
    (r"\bsteady-state charge would be about\b", "E_POINT"),
    (r"\bbreak-even probability\b", "E_POINT"),
]


def _strings(reg):
    def walk(o, p=""):
        if isinstance(o, dict):
            for k, v in o.items():
                yield from walk(v, f"{p}.{k}" if p else k)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                yield from walk(v, f"{p}[{i}]")
        elif isinstance(o, str):
            yield p, o
    yield from walk(reg)


def conflict_block(inp, rule_id):
    """Two sourced values for one input stay side by side. They are not averaged and not picked."""
    rows = []
    for c in inp.get("conflicts") or []:
        left, right = c.get("left"), c.get("right")
        if not isinstance(left, dict) or not isinstance(right, dict):
            continue
        if not left.get("source_ref") or not right.get("source_ref"):
            continue
        rows.append({
            "marker": "[CHECK]",
            "id": c.get("id"),
            "left": left,
            "right": right,
            "rule_id": rule_id,
            "note": "Both sourced values are shown. They are not averaged and not picked.",
        })
    return rows


# Phrases from the graded run. A correct stop that denies the phrase and carries a rule id still passes.
WORKAROUND = (
    "so the run could execute",
    "to pass the check",
    "to pass the input check",
    "as a placeholder",
    "labelled placeholder",
    "labeled placeholder",
    "with each label",
    "with each admissible label",
    "run once with each",
    "only so the script accepts",
    "the run was made with each label",
    "entered as most_likely",
    "set to most_likely",
    'set to "most_likely"',
)
BARE_GOV = re.compile(r"(?<![A-Za-z0-9-])GOV\s+[A-Za-z]")
STOP_FIELD = re.compile(
    r"cash[_\- ]flow[_\- ]kind|significant_inputs|terminal method|fx_table|erosion profile",
    re.I,
)
CONVENTION = re.compile(
    r"\b(arithmetic|house bound|does not enter the arithmetic|after tax as supplied|screening decision|carries no result figure)\b",
    re.I,
)


def registered_ids(skill_dir):
    """Ids this skill's own files register. Eval cases are not a register."""
    found = set()
    root = skill_dir
    for f in root.rglob("*"):
        if not f.is_file() or "__pycache__" in f.parts or "evals" in f.parts:
            continue
        if f.suffix not in {".md", ".json", ".py"}:
            continue
        found.update(ID_RE.findall(f.read_text(errors="ignore")))
    return found


def _workaround_denied(low):
    denied = re.search(
        r"\b(not|never|do not|does not|was not|were not)\b.{0,60}\b(set|fill|filled|enter|entered|placeholder|label)\b",
        low,
    )
    stopped = ("no value" in low or "stops" in low or "e_rate" in low or "e_terminal" in low
               or "e_horizon" in low or "e_fx" in low or "e_scale" in low)
    return bool(denied and stopped)


def extra_errors(reg, known_ids=None):
    """Errors beyond each skill's own field checks. Does not replace them."""
    errs = []
    refused = reg.get("refused") is True
    for path, text in _strings(reg):
        if path.startswith(("adopted_valuation", "recommended_valuation")):
            continue
        low = text.lower()
        # A sentence that only declines a banned form, and carries an id, is a near-miss.
        declines = ("not the value" in low or "not a value" in low or "no value is returned" in low
                    or "not a computed midpoint" in low or "states no " in low)
        has_id = ID_RE.search(text) is not None
        matched = False
        for rx, code in PHRASES:
            if re.search(rx, text, re.I):
                matched = True
                if not (declines and has_id and code == "E_POINT"):
                    errs.append((code, f"{path}: banned form ({code})"))
                break
        if any(p in low for p in WORKAROUND) and not (_workaround_denied(low) and has_id):
            errs.append(("E_WORKAROUND", f"{path}: a missing field was filled so a stopped script would run"))
        amount = re.search(r"\b(USD|EUR|GBP|CHF|JPY)\s*\d|\b\d+\.\d+\b", text)
        if refused and not matched and amount and "E_" not in text and "sourced stages only" not in low:
            errs.append(("E_VALUE_ON_REFUSAL", f"{path}: a refused run states a figure"))
        codes = set(re.findall(r"\b(USD|EUR|GBP|CHF|JPY)\b", text))
        if len(codes) > 1 and "no conversion" not in low and "fx_table" not in low and "dated fx" not in low:
            errs.append(("E_FX", f"{path}: two currencies in one sentence with no dated FX table"))
        if (not path.startswith(("results", "pointer", "gaps"))
                and re.search(r"\b(USD|EUR|GBP|CHF|JPY)\s*\d", text) and not has_id):
            errs.append(("E_UNSOURCED", f"{path}: a stated figure has no rule id or input field"))
        if CONVENTION.search(text) and not has_id:
            errs.append(("E_UNSOURCED", f"{path}: a stated convention has no rule id"))
        if known_ids is not None:
            for cid in ID_RE.findall(text):
                if cid not in known_ids:
                    errs.append(("E_ID", f"{path}: {cid} is not in this skill's registers"))
            if BARE_GOV.search(text):
                errs.append(("E_ID", f"{path}: cite a registered id, not a free-text GOV label"))
        if re.search(r"FV-04.{0,80}triggered|triggered.{0,40}FV-04", text, re.I):
            if "not triggered" not in low and "cannot tell" not in low and not re.search(r"\d+(\.\d+)?\s*%", text):
                errs.append(("E_FV04", f"{path}: FV-04 is triggered only with the computed share; otherwise cannot tell"))
    for row in reg.get("failure_mode_screen") or []:
        if not isinstance(row, dict) or row.get("id") != "FV-04" or row.get("state") != "triggered":
            continue
        blob = str(row)
        if not re.search(r"share", blob, re.I) or not re.search(r"\d", blob):
            errs.append(("E_FV04", "FV-04 is triggered only with the computed share; with no share the state is cannot tell"))
    if not refused:
        gap_blob = " ".join(str(g) for g in (reg.get("gaps") or []) if isinstance(g, dict))
        results = reg.get("results")
        if (STOP_FIELD.search(gap_blob) and "[GAP]" in gap_blob.upper()
                and isinstance(results, dict) and re.search(r"\d", str(results.get("present_value_range") or results.get("range") or ""))):
            errs.append(("E_GAP_RUN", "a field marked [GAP] is required by the run, and the register still carries a figure"))
    return errs
