#!/usr/bin/env python3
"""Guard a draft integrated report (or any text) against recommendation, decision and opinion language.

Thin wrapper over scripts/preflight_refuse_scan.py. Usage: guard_assemble_report.py [file] (stdin when no file).
Exit 0 = no refusal hit; exit 2 = at least one refusal hit.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from preflight_refuse_scan import scan  # noqa: E402


def main() -> int:
    text = sys.stdin.read() if len(sys.argv) < 2 else Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    hard, adv = scan(text)
    for m in adv:
        print(f"[ADVISORY] {m}")
    for m in hard:
        print(f"[REFUSE] {m}")
    if hard:
        return 2
    print("guard_assemble_report: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
