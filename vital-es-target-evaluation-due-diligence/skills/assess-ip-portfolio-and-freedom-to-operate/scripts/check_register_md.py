#!/usr/bin/env python3
"""Check the markdown exclusivity register for unsourced statements. Deterministic, offline, read-only.

Usage: check_register_md.py register.md [--pretty]
Exit 0 ok, 1 findings, 2 usage or file error.

Every check is an engineering rule of this skill (C-ENG6); none is a legal rule. A unit is a prose sentence or a table row
(a row may carry its id in any cell, or the column header may carry it). Code fences are skipped.
  M_DATE_ID    an ISO date with no date id beside it (C-R10): a rule id from the rules file (US-..., EU-..., EP-...), a passage id
               (VP-C-...), an input field ([input: ...]) or an engineering or governance id (C-ENGn, C-GOVn). In prose each date needs
               one in the text between it and the next or previous date, so two dates cannot share a bare skill rule such as
               [C-R5]. In a table the row or the column header carries it.
  M_CLOCK_ID   a period, clock, day count or statute section ("60-day", "45 days", "six months", "262(m)(2)", "Art 8(2)") with
               no id of any kind (rule id, passage id, C-Rn, C-ENGn, C-GOVn, AG-n or [input: ...]) in the same unit (C-R10)
  M_BORROWED_ID a counting convention ("calendar months", "whole days", "days divided by 30.4375", "a day past month end") or a
               statement of who decides, owns or signs ("the BD head decides", "the decision is the investment lead's") with no id
               of any kind in the same unit; a convention cites C-ENG1 or its owner's id, a decider its C-GOVn id (C-ENG8, C-R10)
  M_FILE_CITE  a file name used as a citation (for example governance.md, intake.md, grounding-register.md, runway.py) or the
               words "ENGINEERING RULE" without a C-ENGn id: cite the id, never a file (C-R10)
  M_UNKNOWN    the word "unknown": absence is a [GAP] with its consequence
  M_ASOF       the as-of line gives no date ([GAP]) and a unit says something has ended, expired, closed or passed (C-ENG4)
  M_GAP_ARITH  arithmetic on a value marked [GAP], [CHECK] or "not adopted" (C-R11)
"""
import json
import re
import sys
from pathlib import Path

import borrowed_ids  # X2: a convention or decider owned elsewhere carries its owner's id (C-ENG8)

ISO = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
DATE_ID = re.compile(r"\b(?:US|EU|EP)-[A-Z0-9*]+(?:-[A-Z0-9*]+)*-?[A-Z0-9*]*|\bVP-C-\d{3}\b|\[input(?::[^\]]*)?\]|\binput:\s*[\w.\[\]]+|\bC-(?:ENG|GOV)\d+\b")
ANY_ID = re.compile(DATE_ID.pattern + r"|\bC-R\d+\b|\bAG-\d+\b")
NUMW = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|twenty|thirty|forty-five|sixty|ninety|\d+)"
CLOCK = re.compile(rf"\b{NUMW}[- ](?:calendar[- ])?(?:day|month|year)s?\b"
                   r"|\b\d{2,3}[a-z]?(?:\([A-Za-z0-9]+\))+"
                   r"|\bArt(?:icle)?\.?\s*\d+(?:\(\d+\))?", re.I)
FILE_CITE = re.compile(r"(?<![:/\w.-])[\w-]+(?:\.[\w-]+)*\.(?:md|py|json)\b(?<!register\.json)")
POINTER = re.compile(r"CF-\d{2}(?:\.\d{2})+\.\d+\.\d+:\S+")
ENG_WORD = re.compile(r"\bENGINEERING RULE\b")
ENG_ID = re.compile(r"\bC-ENG\d+\b")
UNKNOWN = re.compile(r"\bunknown\b", re.I)
ENDED = re.compile(r"\b(?:has|have|had)\s+(?:already\s+)?(?:ended|expired|closed|passed|lapsed|run\s+out)\b|\b(?:ended|expired|closed|lapsed)\s+on\b"
                   r"|\b(?:ended|expired|lapsed)\s+\d{4}-\d{2}-\d{2}|\balready\s+(?:ended|expired|closed)\b|\b(?:is|are|now)\s+(?:closed|expired|over)\b|\bCLOSED\b")
ASOF_LINE = re.compile(r"as[- ]of[^|\n]*", re.I)
GAP_MARK = re.compile(r"\[(?:GAP|CHECK)\]|\bnot\s+adopted\b", re.I)
ARITH = re.compile(r"\+\s*\d|\bplus\s+\d|\bgives\s+\d{4}-|\b(?:would|will)\s+(?:be|end|run|expire|give|move)\s+(?:on\s+|to\s+|until\s+)?\d{4}-"
                   r"|\bmoves?\s+(?:it\s+|the\s+date\s+)?to\s+\d{4}-|\b=\s*\d{4}-", re.I)


def sentences(text):
    return [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z(\[])", text) if x.strip()]


def as_of_missing(lines):
    """The register header names the date the documents were read; with none given, nothing is said to have ended."""
    for ln in lines:
        if re.search(r"documents\s+read\s+as\s+of|as_of_date", ln, re.I):
            seg = ASOF_LINE.search(ln)
            seg = seg.group(0) if seg else ln
            return not ISO.search(seg)
    return True


def date_findings(text):
    out = []
    ms = list(ISO.finditer(text))
    for i, m in enumerate(ms):
        before = text[(ms[i - 1].end() if i else 0):m.start()]
        after = text[m.end():(ms[i + 1].start() if i + 1 < len(ms) else len(text))]
        if not (DATE_ID.search(before) or DATE_ID.search(after)):
            out.append(m.group(0))
    return out


def unit_findings(unit, header_ids=False, header_any=False, asof_gap=False):
    f = []
    if ISO.search(unit) and not header_ids:
        if "|" in unit:
            if not DATE_ID.search(unit):
                f.append(("M_DATE_ID", "date(s) " + ", ".join(ISO.findall(unit)) + " with no rule, passage or input id in the row"))
        else:
            bad = date_findings(unit)
            if bad:
                f.append(("M_DATE_ID", "date(s) " + ", ".join(bad) + " with no rule, passage or input id beside them"))
    if CLOCK.search(unit) and not (ANY_ID.search(unit) or header_any):
        f.append(("M_CLOCK_ID", f"period, clock or section {CLOCK.search(unit).group(0)!r} with no id"))
    for kind, sent in borrowed_ids.check(unit, ("convention", "owner")):
        f.append(("M_BORROWED_ID", borrowed_ids.message(kind, sent)))
    fc = FILE_CITE.search(POINTER.sub("", unit))
    if fc:
        f.append(("M_FILE_CITE", f"file name {fc.group(0)!r} used as a citation; cite the id"))
    if ENG_WORD.search(unit) and not ENG_ID.search(unit):
        f.append(("M_FILE_CITE", "'ENGINEERING RULE' without its C-ENGn id"))
    if UNKNOWN.search(unit):
        f.append(("M_UNKNOWN", "'unknown' used; write a [GAP] with its consequence"))
    if asof_gap and ENDED.search(unit) and not re.search(r"\b(?:whether|if)\b", unit, re.I):
        f.append(("M_ASOF", f"{ENDED.search(unit).group(0)!r} stated while the as-of date is a [GAP]"))
    for s in (unit.split("|") if "|" in unit else sentences(unit)):
        if GAP_MARK.search(s) and ARITH.search(s):
            f.append(("M_GAP_ARITH", f"arithmetic on a [GAP], [CHECK] or not-adopted value: {s.strip()[:90]!r}"))
            break
    return f


def check(md):
    lines = md.splitlines()
    asof_gap = as_of_missing(lines)
    out, fence, header = [], False, None
    for n, ln in enumerate(lines, 1):
        if ln.strip().startswith("```"):
            fence = not fence
            continue
        if fence or not ln.strip():
            header = None if not ln.strip() else header
            continue
        if ln.lstrip().startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            if header is None:
                header = cells
                hdr = " | ".join(cells)
                for code, msg in unit_findings(hdr):
                    if code in ("M_FILE_CITE", "M_UNKNOWN"):
                        out.append({"line": n, "code": code, "message": msg})
                continue
            hd_date = [bool(DATE_ID.search(h)) for h in header]
            hd_any = [bool(ANY_ID.search(h)) for h in header]
            row = " | ".join(cells)
            date_cells = [i for i, c in enumerate(cells) if ISO.search(c)]
            clock_cells = [i for i, c in enumerate(cells) if CLOCK.search(c)]
            hdr_dates_ok = bool(date_cells) and all(i < len(hd_date) and hd_date[i] for i in date_cells)
            hdr_any_ok = bool(clock_cells) and all(i < len(hd_any) and hd_any[i] for i in clock_cells)
            for code, msg in unit_findings("| " + row, header_ids=hdr_dates_ok, header_any=hdr_any_ok, asof_gap=asof_gap):
                out.append({"line": n, "code": code, "message": msg})
            continue
        header = None
        text = re.sub(r"^\s*(?:#+|[-*]|\d+\.)\s*", "", ln)
        if re.search(r"documents\s+read\s+as\s+of", text, re.I):
            text = re.sub(r"documents\s+read\s+as\s+of[^|]*", "", text, flags=re.I)
        for s in sentences(text):
            for code, msg in unit_findings(s, asof_gap=asof_gap):
                out.append({"line": n, "code": code, "message": msg})
    return {"findings": out, "as_of_date_given": not asof_gap}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        md = Path(args[0]).read_text()
    except Exception as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    res = check(md)
    for f in res["findings"]:
        print(f"{f['code']}: line {f['line']}: {f['message']}", file=sys.stderr)
    print(json.dumps({"ok": not res["findings"], "finding_count": len(res["findings"]), "as_of_date_given": res["as_of_date_given"]},
                     indent=2 if "--pretty" in argv else None))
    return 1 if res["findings"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
