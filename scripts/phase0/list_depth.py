"""Batch C step 3: how far back each forum's thread list reaches through frs/page.

In this order, so a large forum cannot use the budget up before the cheap answers:
1. per forum, page 1 and the last page of the creation-sorted list (rn 100): how far
   back the list reaches;
2. per forum, page 1 of the featured (is_good) list and page 1 and the last page of
   the reply-sorted list: does either reach further back;
3. per forum, the rest of the creation-sorted list, if it fits in what is left,
   to compare against step 2's survivors.
Cap: 80 requests (docs/phase0-plan.md). Any refusal or unexpected answer stops the run.

Run from backend/:
    uv run python -I ../scripts/phase0/list_depth.py fetch
    uv run python -I ../scripts/phase0/list_depth.py finish
    uv run python -I ../scripts/phase0/list_depth.py summary
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import defaultdict
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

from echotrace.fetch.context import CrawlContext
from echotrace.fetch.http import Fetcher, FetchError, NotFound
from echotrace.fetch.limiter import RateLimiter
from echotrace.fetch.store import MANIFEST, RawRun, RawStore
from echotrace.sources.base import ParseError
from echotrace.sources.tieba import app_api

DATA = Path(__file__).resolve().parents[2] / "data"
OUT = DATA / "phase0"
PLATFORM, KEY = "tieba_app", "list_depth"
BUDGET = 80
CHINA = timezone(timedelta(hours=8))  # days are China days, as in survival.py
RN = 100
FORUMS = {"xufei": "\u8bb8\u98de", "lina": "\u5389\u5a1c", "chaonv": "\u8d85\u7ea7\u5973\u58f0"}


class OverBudget(Exception):
    pass


def open_run() -> RawRun:
    return RawStore(DATA).open_run(PLATFORM, KEY, now=datetime.now(UTC))


def day(ts: int) -> str:
    return datetime.fromtimestamp(ts, CHINA).strftime("%Y-%m-%d") if ts else "-"


class Walker:
    def __init__(self, ctx: CrawlContext) -> None:
        self.ctx = ctx

    def left(self) -> int:
        return BUDGET - len(self.ctx.run)

    def page(self, key: str, pn: int, *, sort: int, good: bool = False) -> app_api.FrsPage:
        if self.left() <= 0:
            raise OverBudget(f"budget of {BUDGET} requests used")
        tag = f"{key}_{'good' if good else 'all'}_s{sort}_pn{pn}"
        body = app_api.multipart(app_api.frs_body(FORUMS[key], pn, RN, sort=sort, good=good))
        item = self.ctx.post(
            app_api.FRS_URL,
            content=body,
            kind="frs",
            name=f"frs_{tag}.bin",
            headers=app_api.HEADERS,
        )
        page = app_api.parse_frs(item.body)
        created = [t.created for t in page.threads if t.created]
        span = f"{day(min(created))}..{day(max(created))}" if created else "-"
        print(
            f"{tag:24} threads {len(page.threads):3} total_count {page.page.total_count}"
            f" total_page {page.page.total_page} has_more {page.page.has_more} created {span}"
        )
        return page


def cmd_fetch() -> int:
    run = open_run()
    fetcher = Fetcher(RateLimiter())
    walk = Walker(CrawlContext(run, fetcher))
    try:
        pages = {}
        for key in FORUMS:
            pages[key] = walk.page(key, 1, sort=app_api.SORT_CREATE).page.total_page
            if pages[key] > 1:
                walk.page(key, pages[key], sort=app_api.SORT_CREATE)
        for key in FORUMS:
            walk.page(key, 1, sort=app_api.SORT_CREATE, good=True)
            last = walk.page(key, 1, sort=app_api.SORT_REPLY).page.total_page
            if last > 1:
                walk.page(key, last, sort=app_api.SORT_REPLY)
        for key in FORUMS:
            middle = range(2, pages[key])
            if len(middle) > walk.left():
                print(f"{key}: full walk needs {len(middle)} requests, {walk.left()} left: skipped")
                continue
            for pn in middle:
                walk.page(key, pn, sort=app_api.SORT_CREATE)
    except (FetchError, NotFound, ParseError, OverBudget) as exc:
        record = {"at": datetime.now(UTC).isoformat(), "error": f"{type(exc).__name__}: {exc}"}
        with (run.path / "refused.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(record) + "\n")
        print(f"STOP {type(exc).__name__}: {exc}")
        return 3
    finally:
        fetcher.close()
    print(f"run {run.id}: {len(run)} requests")
    return 0


def cmd_finish() -> int:
    run = open_run()
    run.finish({"requests": len(run)}, datetime.now(UTC))
    digest = hashlib.sha256((run.path / MANIFEST).read_bytes()).hexdigest()
    print(f"finished run {run.id}: {len(run)} requests, manifest sha256 {digest}")
    return 0


def cmd_summary() -> int:
    """Re-read the finished run (no network). Writes data/phase0/list_threads.csv, one
    line per (list page, thread). Prints, per forum and list, the creation dates it
    spans; then, per forum, how many step-2 survivors created in 2016 or later the
    creation-sorted list contains (needs data/phase0/survival.csv from survival.py)."""
    run = RawStore(DATA).finished_run(PLATFORM, KEY)
    OUT.mkdir(parents=True, exist_ok=True)
    spans: dict[tuple[str, str], list[int]] = defaultdict(list)
    listed: dict[str, set[int]] = defaultdict(set)  # creation-sorted, all pages
    with (OUT / "list_threads.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["file", "forum", "tid", "created", "last_reply", "replies", "is_top", "is_good"]
        )
        for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
            entry = json.loads(line)
            page = app_api.parse_frs((run.path / entry["file"]).read_bytes())
            _, forum, which, sort, _pn = entry["file"].removesuffix(".bin").split("_")
            for t in page.threads:
                spans[(forum, f"{which}_{sort}")].append(t.created)
                if which == "all" and sort == f"s{app_api.SORT_CREATE}":
                    listed[forum].add(t.tid)
                w.writerow(
                    [entry["file"], forum, t.tid, day(t.created), day(t.last_reply), t.replies,
                     int(t.is_top), int(t.is_good)]
                )  # fmt: skip
    for (forum, which), created in sorted(spans.items()):
        dated = sorted(c for c in created if c)
        span = f"{day(dated[0])} .. {day(dated[-1])}" if dated else "-"
        print(f"{forum:7} {which:8} threads {len(created):5}  created {span}")
    survival = OUT / "survival.csv"
    if survival.exists():
        with survival.open(encoding="utf-8") as f:
            late = [
                r for r in csv.DictReader(f) if r["outcome"] == "opened" and r["created"] >= "2016"
            ]
        for forum in sorted({r["forum"] for r in late}):
            mine = [int(r["tid"]) for r in late if r["forum"] == forum]
            found = sum(t in listed[forum] for t in mine)
            print(f"{forum:7} survivors created 2016+: {len(mine)}, in the creation list: {found}")
    print(f"run {run.id}; wrote {OUT / 'list_threads.csv'}")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("cmd", choices=["fetch", "finish", "summary"])
    a = p.parse_args()
    return {"fetch": cmd_fetch, "finish": cmd_finish, "summary": cmd_summary}[a.cmd]()


if __name__ == "__main__":
    sys.exit(main())
