#!/usr/bin/env python3
"""Exclusivity clock skeleton (buyer DD craft) — prints calendar slots; never invents end dates.

Refuses:
- US-NCE1-4Y automatic arithmetic (rule stays [CHECK])
- FTO / clearance conclusions
- Treating Orange Book as validity

Usage:
  exclusivity_clock_skeleton.py --nda-approval 2020-01-15 --label demo
"""

from __future__ import annotations

import argparse
from datetime import date, datetime


def parse_d(s: str) -> date:
    return datetime.strptime(s, "%Y-%m-%d").date()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--nda-approval", required=True, help="YYYY-MM-DD NDA approval (US NCE context)")
    ap.add_argument("--label", default="asset")
    args = ap.parse_args()
    nda = parse_d(args.nda_approval)
    print(f"# Exclusivity clock skeleton — {args.label}")
    print(f"NDA approval (input): {nda.isoformat()}")
    print("US NCE 5y submission block — compute only via enabled US-NCE-5Y rule + Orange Book posting")
    print("US NCE-1 (4y ¶IV filing window) — [CHECK] arithmetic DISABLED (US-NCE1-4Y); see VP-C-189 / S19")
    print("7.5y stay interaction — NOT MODELED; counsel / FDA practice")
    print("Orange Book / Purple Book — listings only; NOT validity; NOT FTO")
    print("EU DP/SPC — use enabled EU-* rules only; manufacturing waiver ≠ duration cut (IP-07)")
    print("STATUS: skeleton only — no end dates invented")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
