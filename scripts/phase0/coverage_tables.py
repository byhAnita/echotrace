"""Batch D step 4, offline: the tables of docs/coverage.md, printed as Markdown.

Reads only derived CSVs under data/phase0/ (no raw files, no network):
- survival.csv (survival.py summary): survival by creation year, per forum;
- units_by_forum_deep.csv and units_by_forum_feixueba_threads_deep.csv
  (thread_text.py --deep): units, threads and authors per forum and year;
- terms_by_year_deep.csv and terms_by_year_feixueba_threads_deep.csv: units per
  term per year.
Identity slurs are printed as a group total only (design-draft 5.3: counted, never quoted).

Run from backend/:
    uv run python -I ../scripts/phase0/coverage_tables.py
"""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

from echotrace.stats import wilson

OUT = Path(__file__).resolve().parents[2] / "data" / "phase0"
NAMES = {
    "xufei": "\u8bb8\u98de\u5427",
    "lina": "\u5389\u5a1c\u5427",
    "chaonv": "\u8d85\u7ea7\u5973\u58f0\u5427",
    "feixueba": "\u98de\u96ea\u5427",
}
STEP2 = ("xufei", "lina", "chaonv")
# design-draft 4 / coverage.md: P0 to 2012-06-30, P1 to 2019, P2 2020-2025, P3 2026.
# By calendar year, 2012 is split out because it holds both P0 and P1 days.
PERIODS = (
    ("2004-2011", 2004, 2011),
    ("2012", 2012, 2012),
    ("2013-2019", 2013, 2019),
    ("2020-2025", 2020, 2025),
    ("2026", 2026, 2026),
)
TERM_GROUPS = ("narrative", "source_2012", "events", "hostility", "identity_slur")


def read(name: str) -> list[dict[str, str]]:
    with (OUT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def year_label(y: int) -> str:
    return "2013-2015" if 2013 <= y <= 2015 else str(y)


def pct(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k / n:.0%} [{lo:.0%}, {hi:.0%}]"


def survival_table() -> None:
    cells: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for r in read("survival.csv"):
        lo, hi = r["created_year_min"], r["created_year_max"]
        y = year_label(int(lo)) if lo and lo == hi else "uncertain"
        cells[(r["forum"], y)]["n"] += 1
        cells[(r["forum"], y)]["opened"] += r["outcome"] == "opened"
    years = sorted({y for _, y in cells}, key=lambda s: (s == "uncertain", s))
    print("| Creation year | " + " | ".join(NAMES[f] for f in STEP2) + " |")
    print("| --- |" + " --- |" * len(STEP2))
    for y in years:
        row = []
        for f in STEP2:
            c = cells.get((f, y))
            row.append(pct(c["opened"], c["n"]) if c else "\u2013")
        print(f"| {y} | " + " | ".join(row) + " |")
    print()


def units_table() -> None:
    rows = read("units_by_forum_deep.csv") + read("units_by_forum_feixueba_threads_deep.csv")
    forums = (*STEP2, "feixueba")
    by: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for r in rows:
        y = int(r["year"])
        label = next(p for p, a, b in PERIODS if a <= y <= b) if y >= 2004 else "2004-2011"
        for k in ("floors", "comments", "threads"):
            by[(r["forum"], label)][k] += int(r[k])
    print(
        "Units (floors + comments) by the unit's own year; in brackets, threads with a unit then."
    )
    print("| Period | " + " | ".join(NAMES[f] for f in forums) + " |")
    print("| --- |" + " --- |" * len(forums))
    for label, _, _ in PERIODS:
        cells = []
        for f in forums:
            c = by.get((f, label))
            cells.append(f"{c['floors'] + c['comments']:,} ({c['threads']})" if c else "0")
        print(f"| {label} | " + " | ".join(cells) + " |")
    print()


def per_period(by_year: dict[str, int]) -> list[int]:
    return [sum(n for y, n in by_year.items() if a <= int(y) <= b) for _, a, b in PERIODS]


def term_tables() -> None:
    for name, label in (
        ("terms_by_year_deep.csv", "step 2 threads (set A so far)"),
        ("terms_by_year_feixueba_threads_deep.csv", "feixueba sample (set B so far)"),
    ):
        rows = read(name)
        years = [c for c in rows[0] if c.isdigit()]
        total = Counter[str]()
        for r in rows[:2]:  # (floors), (comments)
            for y in years:
                total[y] += int(r[y])
        group_sum: dict[str, Counter[str]] = defaultdict(Counter)
        print(f"### {label}: units per period")
        print("| Term (group) | " + " | ".join(p for p, _, _ in PERIODS) + " | all |")
        print("| --- |" + " --- |" * (len(PERIODS) + 1))

        print(
            "| (units) | "
            + " | ".join(f"{n:,}" for n in per_period(dict(total)))
            + f" | {sum(total.values()):,} |"
        )
        for r in rows[3:]:
            if r["unit"] != "all":
                continue
            groups = [g for g in r["group"].split("+") if g in TERM_GROUPS]
            if not groups:
                continue
            counts = {y: int(r[y]) for y in years}
            if r["context_dependent"] != "1":
                for g in groups:
                    group_sum[g].update(counts)
            if "identity_slur" in groups or not any(counts.values()):
                continue
            flag = ", flagged" if r["context_dependent"] == "1" else ""
            cells = per_period(counts)
            print(
                f"| {r['term']} ({'+'.join(groups)}{flag}) | "
                + " | ".join(map(str, cells))
                + f" | {sum(cells)} |"
            )
        for g in TERM_GROUPS:
            cells = per_period(dict(group_sum[g]))
            print(
                f"| **{g}, unflagged terms, sum** | "
                + " | ".join(map(str, cells))
                + f" | {sum(cells)} |"
            )
        print()
        print("(A group sum adds term hits, so a unit with two terms of a group counts twice.)")
        print()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    print("## Survival by creation year (step 2): opened/sampled, Wilson 95%\n")
    survival_table()
    print("## Units per forum and period (step 8 text)\n")
    units_table()
    term_tables()
    return 0


if __name__ == "__main__":
    sys.exit(main())
