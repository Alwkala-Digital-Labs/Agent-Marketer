#!/usr/bin/env python3
"""Check shots.csv: id,duration,type,method,assets,description,vo,status. type: gen|edit|real."""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path


def validate_shots(
    csv_file: str | Path,
    target: float | None = None,
    max_clip: float | None = None,
    handles: float = 1.0,
    wps: float = 2.5,
    bible: str | Path | None = None,
) -> tuple[int, float, list[str]]:
    """Validate a shots CSV against duration, method, WPM, and continuity bible rules."""
    with open(csv_file, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or not {"id", "duration", "type"} <= set(rows[0]):
        raise ValueError("CSV needs a header with id,duration,type and at least one shot")

    defined = None
    if bible:
        text = Path(bible).read_text(encoding="utf-8")
        defined = set(re.findall(r"^\s*(?:[-*]|#+)\s*\**([A-Z]+_[A-Z0-9]+)", text, re.M))

    problems: list[str] = []
    seen: set[str] = set()
    total = 0.0
    for r in rows:
        sid = (r["id"] or "").strip()
        if not sid or sid in seen:
            problems.append(f"{sid or '?'}: missing or duplicate id")
        seen.add(sid)
        try:
            d = float(r["duration"])
            if d <= 0:
                raise ValueError
        except (ValueError, TypeError):
            problems.append(f"{sid}: invalid duration {r['duration']!r}")
            continue
        total += d
        kind = (r.get("type") or "").strip().lower()
        if kind not in ("gen", "edit", "real"):
            problems.append(f"{sid}: type must be gen, edit or real, got {kind!r}")
        if kind == "gen" and not (r.get("method") or "").strip():
            problems.append(f"{sid}: generated shot has no method")
        if max_clip and kind == "gen" and d + handles > max_clip:
            problems.append(f"{sid}: {d:g}s + {handles:g}s handles exceeds max clip {max_clip:g}s")
        words = len((r.get("vo") or "").split())
        if words / d > wps:
            problems.append(f"{sid}: voice-over {words} words in {d:g}s; check it fits (may span shots)")
        if defined is not None:
            for asset in filter(None, (x.strip() for x in (r.get("assets") or "").split(";"))):
                if asset not in defined:
                    problems.append(f"{sid}: asset {asset} is not defined in the continuity bible")

    if target and abs(total - target) > 0.5:
        problems.append(f"total {total:g}s differs from target {target:g}s")
    return len(rows), total, problems


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("csv_file")
    p.add_argument("--target", type=float, help="video length, seconds")
    p.add_argument("--max-clip", type=float, help="longest clip the tool generates, seconds")
    p.add_argument("--handles", type=float, default=1.0, help="extra seconds generated for trimming")
    p.add_argument("--wps", type=float, default=2.5, help="max voice-over words per second")
    p.add_argument("--bible", help="continuity bible; asset IDs must be defined there")
    a = p.parse_args()
    try:
        count, total, problems = validate_shots(a.csv_file, a.target, a.max_clip, a.handles, a.wps, a.bible)
    except ValueError as exc:
        sys.exit(f"error: {exc}")
    print(f"{count} shots, {total:g}s total")
    print("\n".join(problems) if problems else "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
