"""Batch C step 2: which threads seen in Wayback list pages still open today.

Frame: every thread listed in the finished Wayback run of step 1 (wayback_frame.py),
once, at its earliest snapshot. Sample: up to --per-cell unpinned threads per
(forum, snapshot year), seeded (SEED). Each sampled thread is asked for with
pb/page page 1 (30 floors). Outcome: opened, or gone (an errorno in app_api.GONE_CODES,
kept per code); any other answer stops the run. Budget: 1,200 requests (docs/phase0-plan.md).

Run from backend/:
    uv run python -I ../scripts/phase0/survival.py frame
    uv run python -I ../scripts/phase0/survival.py fetch --per-cell 35
    uv run python -I ../scripts/phase0/survival.py finish
    uv run python -I ../scripts/phase0/survival.py summary
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

from echotrace.fetch.context import CrawlContext, post_key
from echotrace.fetch.http import Fetcher, FetchError, NotFound
from echotrace.fetch.limiter import RateLimiter
from echotrace.fetch.store import MANIFEST, RawRun, RawStore
from echotrace.sources.base import ParseError
from echotrace.sources.tieba import app_api
from echotrace.sources.tieba.frame import FrameRow, build_frame, sample
from echotrace.sources.tieba.list_html import parse_list
from echotrace.sources.tieba.tid_dates import bounds, calibration_breaks

DATA = Path(__file__).resolve().parents[2] / "data"
OUT = DATA / "phase0"
PLATFORM, KEY = "tieba_app", "survival"
BUDGET = 1200
SEED = "echotrace-phase0-step2"
RN = 30
CHINA = timezone(timedelta(hours=8))


def load_frame() -> list[FrameRow]:
    run = RawStore(DATA).finished_run("wayback", "list_pages")
    pages = []
    for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        if entry.get("file") and entry["status"] == 200:
            forum, ts = entry["file"].removesuffix(".html").split("_")
            pages.append((forum, ts, parse_list((run.path / entry["file"]).read_bytes())))
    return build_frame(pages)


def cmd_frame(per_cell: int) -> int:
    frame = load_frame()
    picked = sample(frame, per_cell, SEED)
    cells: dict[tuple[str, int], Counter[str]] = defaultdict(Counter)
    for r in frame:
        cells[(r.forum, r.year)]["pinned" if r.pinned else "unpinned"] += 1
    for r in picked:
        cells[(r.forum, r.year)]["sampled"] += 1
    print("forum   year  unpinned pinned sampled")
    for (forum, year), c in sorted(cells.items()):
        print(f"{forum:7} {year}  {c['unpinned']:8} {c['pinned']:6} {c['sampled']:7}")
    print(
        f"frame {len(frame)} threads; sample {len(picked)} at {per_cell} per cell (budget {BUDGET})"
    )
    return 0 if len(picked) <= BUDGET else 1


def open_run() -> RawRun:
    return RawStore(DATA).open_run(PLATFORM, KEY, now=datetime.now(UTC))


def cmd_fetch(per_cell: int) -> int:
    picked = sample(load_frame(), per_cell, SEED)
    if len(picked) > BUDGET:
        print(f"stop: {len(picked)} threads exceed the budget of {BUDGET}")
        return 1
    run = open_run()
    fetcher = Fetcher(RateLimiter())
    ctx = CrawlContext(run, fetcher)
    outcomes: Counter[str] = Counter()
    try:
        for i, r in enumerate(picked, 1):
            body = app_api.multipart(app_api.pb_body(r.tid, 1, RN))
            item = ctx.post(
                app_api.PB_URL,
                content=body,
                kind="pb",
                name=f"pb_{r.tid}_pn1.bin",
                headers=app_api.HEADERS,
            )
            try:
                page = app_api.parse_pb(item.body)
                outcomes["opened"] += 1
                note = f"opened, created {datetime.fromtimestamp(page.created, UTC):%Y-%m-%d}"
            except app_api.ApiError as exc:
                if exc.code not in app_api.GONE_CODES:
                    raise
                outcomes[f"gone_{exc.code}"] += 1
                note = f"gone ({exc.code})"
            if i % 25 == 0 or i == len(picked):
                print(
                    f"{i:4}/{len(picked)} {r.forum} {r.year} tid {r.tid}: {note}  {dict(outcomes)}"
                )
    except (FetchError, NotFound, ParseError) as exc:
        record = {"at": datetime.now(UTC).isoformat(), "error": f"{type(exc).__name__}: {exc}"}
        with (run.path / "refused.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(record) + "\n")
        print(f"STOP {type(exc).__name__}: {exc}")
        return 3
    finally:
        fetcher.close()
    print(f"run {run.id}: {ctx.counts} {dict(outcomes)}")
    return 0


def cmd_finish() -> int:
    run = open_run()
    run.finish({"requests": len(run)}, datetime.now(UTC))
    digest = hashlib.sha256((run.path / MANIFEST).read_bytes()).hexdigest()
    print(f"finished run {run.id}: {len(run)} requests, manifest sha256 {digest}")
    return 0


def cmd_summary(per_cell: int) -> int:
    """Re-read the finished run (no network) and write data/phase0/survival.csv: one line
    per sampled thread with its outcome, its creation date if it opened, and else the
    years its creation is bounded by (tid_dates). Dates and years are China time (UTC+8)."""
    run = RawStore(DATA).finished_run(PLATFORM, KEY)
    picked = sample(load_frame(), per_cell, SEED)
    results: list[
        tuple[FrameRow, str, int | None, int | None]
    ] = []  # row, outcome, created, floors
    for r in picked:
        item = run.lookup(
            post_key(app_api.PB_URL, app_api.multipart(app_api.pb_body(r.tid, 1, RN)))
        )
        if item is None:
            results.append((r, "not_fetched", None, None))
            continue
        try:
            page = app_api.parse_pb(item.body)
            results.append((r, "opened", page.created, len(page.posts)))
        except app_api.ApiError as exc:
            if exc.code not in app_api.GONE_CODES:
                raise
            results.append((r, f"gone_{exc.code}", None, None))
    known = sorted({(r.tid, c) for r, o, c, _ in results if o == "opened" and c})
    print(
        f"calibration: {len(known)} opened threads, {calibration_breaks(known)} id/time inversions"
    )

    OUT.mkdir(parents=True, exist_ok=True)
    by_snapshot: dict[tuple[str, int], Counter[str]] = defaultdict(Counter)
    by_created: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    with (OUT / "survival.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["forum", "snapshot", "tid", "outcome", "created", "created_year_min",
             "created_year_max", "floors_on_page1"]
        )  # fmt: skip
        for r, outcome, created, floors in results:
            lo, hi = (created, created) if created else bounds(r.tid, known)
            y_lo, y_hi = (china_year(t) if t else None for t in (lo, hi))
            gone = outcome.startswith("gone")
            by_snapshot[(r.forum, r.year)]["gone" if gone else outcome] += 1
            year = str(y_lo) if y_lo is not None and y_lo == y_hi else "uncertain"
            by_created[(r.forum, year)]["gone" if gone else outcome] += 1
            w.writerow(
                [r.forum, r.snapshot, r.tid, outcome, china_day(created) if created else "",
                 y_lo or "", y_hi or "", floors if floors is not None else ""]
            )  # fmt: skip
    print_rates("snapshot year", by_snapshot)
    print_rates("creation year (gone threads: bounded by id)", by_created)
    print(f"run {run.id}; wrote {OUT / 'survival.csv'}")
    return 0


def china_year(ts: int) -> int:
    return datetime.fromtimestamp(ts, CHINA).year


def china_day(ts: int) -> str:
    return datetime.fromtimestamp(ts, CHINA).strftime("%Y-%m-%d")


def print_rates(
    title: str, cells: dict[tuple[str, int], Counter[str]] | dict[tuple[str, str], Counter[str]]
) -> None:
    print(f"--- by {title}")
    print("forum   year       sampled opened gone not_fetched survival")
    for (forum, year), c in sorted(cells.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        n = c["opened"] + c["gone"]
        rate = f"{c['opened'] / n:.0%}" if n else "-"
        print(
            f"{forum:7} {year!s:10} {sum(c.values()):7} {c['opened']:6} {c['gone']:4}"
            f" {c['not_fetched']:11} {rate}"
        )


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("cmd", choices=["frame", "fetch", "finish", "summary"])
    p.add_argument("--per-cell", type=int, default=35)
    a = p.parse_args()
    if a.cmd == "frame":
        return cmd_frame(a.per_cell)
    if a.cmd == "fetch":
        return cmd_fetch(a.per_cell)
    if a.cmd == "finish":
        return cmd_finish()
    return cmd_summary(a.per_cell)


if __name__ == "__main__":
    sys.exit(main())
