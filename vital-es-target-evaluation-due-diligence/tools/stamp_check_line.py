#!/usr/bin/env python3
"""Emit a one-line diligence work-record stamp (offline). It records what ran; it is not a sign-off."""

from __future__ import annotations

import argparse


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill", required=True, help="skill id / slug")
    ap.add_argument(
        "--mode",
        default="offline",
        choices=("offline", "method", "assemble"),
    )
    ap.add_argument("--extra", default="", help="optional count summary")
    args = ap.parse_args()
    extra = f" · {args.extra}" if args.extra.strip() else ""
    print(
        f"DD / {args.skill}: {args.mode} · UNSIGNED{extra} · Draft"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
