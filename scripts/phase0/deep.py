"""Batch C step 8: later pages of the sampled threads, and the comments inside floors.

Over the opened threads of two finished pb/page runs (SOURCES): step 2 (survival)
and step 7 (feixueba_threads). Approved 2026-12-10; the full crawl is P2 in
docs/PROPOSALS.md.
- probe: page 1 of the comments of the PROBE step-2 floors with the most comments,
  through pb/floor, anonymously. Any errorno or refusal stops the run.
- pages: pages 2..10 of every thread; for a longer thread also its last page and up to
  5 pages spread evenly over 11..last-1 (fixed positions, no randomness).
  Cap: PAGE_BUDGET pb/page requests.
- comments: every comment page of every fetched floor (page 1 from the source runs,
  later pages from the pages run) whose sub_post_number is not 0.
  Cap: COMMENT_BUDGET pb/floor requests.
A thread or floor deleted since (an errorno in app_api.GONE_CODES) is counted and
skipped; any other errorno, refusal or over-cap stops the run.

Run from backend/:
    uv run python -I ../scripts/phase0/deep.py probe
    uv run python -I ../scripts/phase0/deep.py finish probe
    uv run python -I ../scripts/phase0/deep.py pages
    uv run python -I ../scripts/phase0/deep.py finish pages
    uv run python -I ../scripts/phase0/deep.py comments
    uv run python -I ../scripts/phase0/deep.py finish comments
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

from echotrace.fetch.context import CrawlContext
from echotrace.fetch.http import Fetcher, FetchError, NotFound
from echotrace.fetch.limiter import RateLimiter
from echotrace.fetch.store import MANIFEST, RawRun, RawStore
from echotrace.sources.base import ParseError
from echotrace.sources.tieba import app_api
from echotrace.sources.tieba.frame import later_pages

DATA = Path(__file__).resolve().parents[2] / "data"
PLATFORM = "tieba_app"
SOURCES = ("survival", "feixueba_threads")
STAGES = ("probe", "pages", "comments")
FULL_PAGES, SPREAD = 10, 5
PAGE_BUDGET, COMMENT_BUDGET, PROBE = 2200, 3000, 10
RN_PB = 30  # as in steps 2 and 7, so page n holds the same floors
COMMENT_PAGE = 30  # comments per pb/floor page, as the probe measured (page_size 30)


class OverBudget(Exception):
    pass


def open_run(stage: str) -> RawRun:
    return RawStore(DATA).open_run(PLATFORM, f"deep_{stage}", now=datetime.now(UTC))


def pages_of(key: str) -> Iterator[app_api.PbPage]:
    """The opened pages of a finished pb/page run, in manifest order."""
    run = RawStore(DATA).finished_run(PLATFORM, key)
    for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
        try:
            yield app_api.parse_pb((run.path / json.loads(line)["file"]).read_bytes())
        except app_api.ApiError as exc:
            if exc.code not in app_api.GONE_CODES:
                raise


def stop(run: RawRun, exc: Exception) -> int:
    record = {"at": datetime.now(UTC).isoformat(), "error": f"{type(exc).__name__}: {exc}"}
    with (run.path / "refused.jsonl").open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(record) + "\n")
    print(f"STOP {type(exc).__name__}: {exc}")
    return 3


def floor(ctx: CrawlContext, tid: int, pid: int, pn: int) -> app_api.FloorPage:
    item = ctx.post(
        app_api.FLOOR_URL,
        content=app_api.multipart(app_api.floor_body(tid, pid, pn)),
        kind="floor",
        name=f"floor_{tid}_{pid}_pn{pn}.bin",
        headers=app_api.HEADERS,
    )
    return app_api.parse_floor(item.body)


def cmd_probe() -> int:
    posts = [(p.sub_posts, pg.tid, p.pid) for pg in pages_of("survival") for p in pg.posts]
    top = sorted((x for x in posts if x[0]), reverse=True)[:PROBE]
    run = open_run("probe")
    fetcher = Fetcher(RateLimiter())
    ctx = CrawlContext(run, fetcher)
    try:
        for subs, tid, pid in top:
            got = floor(ctx, tid, pid, 1)
            print(
                f"tid {tid} pid {pid}: sub_post_number {subs}; page {got.page};"
                f" {len(got.comments)} comments, {sum(bool(c.text) for c in got.comments)}"
                f" with text, times {min((c.time for c in got.comments), default=0)}.."
                f"{max((c.time for c in got.comments), default=0)}"
            )
    except (FetchError, NotFound, ParseError) as exc:
        return stop(run, exc)
    finally:
        fetcher.close()
    print(f"run {run.id}: {len(run)} requests")
    return 0


def cmd_pages() -> int:
    plan = [
        (key, pg.tid, pn)
        for key in SOURCES
        for pg in sorted(pages_of(key), key=lambda p: p.tid)
        for pn in later_pages(pg.page.total_page, FULL_PAGES, SPREAD)
    ]
    print(f"{len(plan)} pages planned: {dict(Counter(k for k, _, _ in plan))}")
    if len(plan) > PAGE_BUDGET:
        print(f"stop: over the cap of {PAGE_BUDGET}")
        return 1
    run = open_run("pages")
    fetcher = Fetcher(RateLimiter())
    ctx = CrawlContext(run, fetcher)
    outcomes: Counter[str] = Counter()
    gone: set[int] = set()
    try:
        for i, (key, tid, pn) in enumerate(plan, 1):
            if tid in gone:
                outcomes["skipped_after_gone"] += 1
                continue
            item = ctx.post(
                app_api.PB_URL,
                content=app_api.multipart(app_api.pb_body(tid, pn, RN_PB)),
                kind="pb",
                name=f"pb_{tid}_pn{pn}.bin",
                headers=app_api.HEADERS,
            )
            try:
                app_api.parse_pb(item.body)
                outcomes["opened"] += 1
            except app_api.ApiError as exc:
                if exc.code not in app_api.GONE_CODES:
                    raise
                outcomes[f"gone_{exc.code}"] += 1
                gone.add(tid)
            if i % 100 == 0 or i == len(plan):
                print(f"{i:5}/{len(plan)} {key} {dict(outcomes)}", flush=True)
    except (FetchError, NotFound, ParseError) as exc:
        return stop(run, exc)
    finally:
        fetcher.close()
    print(f"run {run.id}: {ctx.counts} {dict(outcomes)}")
    return 0


def cmd_comments() -> int:
    floors = [
        (pg.tid, p.pid)
        for key in (*SOURCES, "deep_pages")
        for pg in pages_of(key)
        for p in pg.posts
        if p.sub_posts
    ]
    floors = sorted(set(floors))
    print(f"{len(floors)} floors with comments")
    run = open_run("comments")
    fetcher = Fetcher(RateLimiter())
    ctx = CrawlContext(run, fetcher)
    outcomes: Counter[str] = Counter()
    try:
        for i, (tid, pid) in enumerate(floors, 1):
            pn, last = 1, 1
            while pn <= last:
                if len(run) >= COMMENT_BUDGET:
                    raise OverBudget(f"cap of {COMMENT_BUDGET} reached at floor {i}/{len(floors)}")
                try:
                    got = floor(ctx, tid, pid, pn)
                except app_api.ApiError as exc:
                    if exc.code not in app_api.GONE_CODES:
                        raise
                    outcomes[f"gone_{exc.code}"] += 1
                    break
                outcomes["pages"] += 1
                outcomes["comments"] += len(got.comments)
                # The probe saw total_page 0 on floors that hold comments, so a full page
                # (COMMENT_PAGE) also means "ask for the next one".
                full = len(got.comments) >= COMMENT_PAGE
                last = max(got.page.total_page, pn + 1 if full else 0)
                pn += 1
            if i % 50 == 0 or i == len(floors):
                print(f"{i:5}/{len(floors)} {dict(outcomes)}", flush=True)
    except (FetchError, NotFound, ParseError, OverBudget) as exc:
        return stop(run, exc)
    finally:
        fetcher.close()
    print(f"run {run.id}: {ctx.counts} {dict(outcomes)}")
    return 0


def cmd_finish(stage: str) -> int:
    run = open_run(stage)
    run.finish({"requests": len(run)}, datetime.now(UTC))
    digest = hashlib.sha256((run.path / MANIFEST).read_bytes()).hexdigest()
    print(f"finished run {run.id}: {len(run)} requests, manifest sha256 {digest}")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("cmd", choices=[*STAGES, "finish"])
    p.add_argument("stage", nargs="?", choices=STAGES)
    a = p.parse_args()
    if a.cmd == "finish":
        if a.stage is None:
            p.error("finish needs a stage")
        return cmd_finish(a.stage)
    return {"probe": cmd_probe, "pages": cmd_pages, "comments": cmd_comments}[a.cmd]()


if __name__ == "__main__":
    sys.exit(main())
