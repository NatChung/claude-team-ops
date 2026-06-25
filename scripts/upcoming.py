#!/usr/bin/env python3
"""upcoming.py — extract date-marked items in next N days from plan / daily / client docs.

Usage:
    ./scripts/upcoming.py            # next 14 days (default)
    ./scripts/upcoming.py 7          # next 7 days
    ./scripts/upcoming.py 30         # next 30 days

Scans:
    sprints/W*/plan.md
    sprints/W*/goal.md
    sprints/W*/daily/*.md
    clients/*/notes.md
    clients/*/README.md

Catches date patterns:
    (M/DD)       e.g. (5/14)        — year inferred from today
    (M/DD-DD)    e.g. (5/13-14)     — uses first date
    YYYY-MM-DD   e.g. 2026-05-14    — full ISO date

Skips:
    Completed items   [x]
    Struck-through    ~~...~~
    Past dates relative to today
"""

import re
import subprocess
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path


PAREN_DATE = re.compile(r"\(\s*(\d{1,2})/(\d{1,2})(?:\s*-\s*\d{1,2})?[^)]*\)")
FULL_DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b(?!-[a-zA-Z])")
DONE = re.compile(r"\[x\]", re.IGNORECASE)


def repo_root() -> Path:
    out = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return Path(out)


def collect_files(root: Path) -> list[Path]:
    patterns = [
        "sprints/*/plan.md",
        "sprints/*/goal.md",
        "sprints/*/daily/*.md",
        "clients/*/notes.md",
        "clients/*/README.md",
    ]
    files: list[Path] = []
    for pat in patterns:
        files.extend(sorted(root.glob(pat)))
    return files


def extract_dates(line: str, current_year: int) -> set[date]:
    found: set[date] = set()
    for m in PAREN_DATE.finditer(line):
        try:
            found.add(date(current_year, int(m.group(1)), int(m.group(2))))
        except ValueError:
            continue
    for m in FULL_DATE.finditer(line):
        try:
            found.add(date(int(m.group(1)), int(m.group(2)), int(m.group(3))))
        except ValueError:
            continue
    return found


def main() -> int:
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    today = date.today()
    end = today + timedelta(days=days)
    year = today.year

    root = repo_root()
    files = collect_files(root)

    items_by_date: dict[date, list[tuple[str, int, str]]] = defaultdict(list)

    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        rel = str(f.relative_to(root))
        for lineno, raw in enumerate(text.splitlines(), 1):
            line = raw.strip()
            if not line:
                continue
            if DONE.search(line):
                continue
            if line.startswith("~~") or "~~" in line[:4]:
                continue
            dates = extract_dates(line, year)
            for d in dates:
                if today <= d <= end:
                    items_by_date[d].append((rel, lineno, line))

    print(f"📅 Upcoming: {today} → {end} (next {days} days)")
    print("─" * 64)

    if not items_by_date:
        print(f"\n(no date-marked items in range)\n")
        return 0

    for d in sorted(items_by_date):
        days_out = (d - today).days
        label = "today" if days_out == 0 else f"+{days_out}d"
        weekday = d.strftime("%a")
        print(f"\n## {d} ({weekday}, {label})")
        seen: set[tuple[str, int]] = set()
        for rel, lineno, line in items_by_date[d]:
            key = (rel, lineno)
            if key in seen:
                continue
            seen.add(key)
            display = line if len(line) <= 200 else line[:197] + "..."
            print(f"  {display}")
            print(f"    └─ {rel}:{lineno}")

    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
