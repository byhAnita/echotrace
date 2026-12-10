"""Batch C step 7: what the app API serves today of the duo's CP forums.

Forums (--forum): feixue (the CP forum named by Yuhan) and feixueba (the forum its
moderator sent readers to in its pinned thread of 2006-06-28).

Wayback holds no snapshot of this forum (Batch B), so there is no frame and no
survival rate; this measures what is reachable now.
- list: page 1 of the featured list, page 1 of the reply-sorted list, then the whole
  creation-sorted list (rn 100). Cap: LIST_BUDGET frs/page requests.
- threads: page 1 (30 floors) of every thread the list run found,
  or, over THREAD_BUDGET, a seeded sample per creation year (China time) with the
  largest per-year size that fits (frame.per_cell_for_cap). Gone threads are counted.
- summary: threads per creation year, from both runs (no network).
Any refusal or unexpected answer stops a run.

Run from backend/:
    uv run python -I ../scripts/phase0/feixue.py list --forum feixue
    uv run python -I ../scripts/phase0/feixue.py finish list --forum feixue
    uv run python -I ../scripts/phase0/feixue.py threads --forum feixue
    uv run python -I ../scripts/phase0/feixue.py finish threads --forum feixue
    uv run python -I ../scripts/phase0/feixue.py summary --forum feixue
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

from echotrace.fetch.context import CrawlContext
from echotrace.fetch.http import Fetcher, FetchError, NotFound
from echotrace.fetch.limiter import RateLimiter
from echotrace.fetch.store import MANIFEST, RawRun, RawStore
from echotrace.sources.base import ParseError
from echotrace.sources.tieba import app_api
from echotrace.sources.tieba.frame import per_cell_for_cap

DATA = Path(__file__).resolve().parents[2] / "data"
PLATFORM = "tieba_app"
# forum key -> name; run keys are f"{forum}_list" and f"{forum}_threads"
FORUMS = {"feixue": "\u98de\u96ea\u738b\u9053", "feixueba": "\u98de\u96ea"}
STAGES = ("list", "threads")
LIST_BUDGET, THREAD_BUDGET = 40, 360
RN_LIST, RN_PB = 100, 30
SEED = "echotrace-phase0-step7"
CHINA = timezone(timedelta(hours=8))


class OverBudget(Exception):
    pass


def open_run(forum: str, stage: str) -> RawRun:
    return RawStore(DATA).open_run(PLATFORM, f"{forum}_{stage}", now=datetime.now(UTC))


def china_year(ts: int) -> int:
    return datetime.fromtimestamp(ts, CHINA).year


def day(ts: int) -> str:
    return datetime.fromtimestamp(ts, CHINA).strftime("%Y-%m-%d") if ts else "-"


def stop(run: RawRun, exc: Exception) -> int:
    record = {"at": datetime.now(UTC).isoformat(), "error": f"{type(exc).__name__}: {exc}"}
    with (run.path / "refused.jsonl").open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(record) + "\n")
    print(f"STOP {type(exc).__name__}: {exc}")
    return 3


def frs(
    ctx: CrawlContext, forum: str, pn: int, *, sort: int, good: bool = False
) -> app_api.FrsPage:
    if len(ctx.run) >= LIST_BUDGET:
        raise OverBudget(f"budget of {LIST_BUDGET} requests used")
    tag = f"{'good' if good else 'all'}_s{sort}_pn{pn}"
    item = ctx.post(
        app_api.FRS_URL,
        content=app_api.multipart(
            app_api.frs_body(FORUMS[forum], pn, RN_LIST, sort=sort, good=good)
        ),
        kind="frs",
        name=f"frs_{tag}.bin",
        headers=app_api.HEADERS,
    )
    page = app_api.parse_frs(item.body)
    created = [t.created for t in page.threads if t.created]
    span = f"{day(min(created))}..{day(max(created))}" if created else "-"
    print(
        f"{tag:14} forum {page.forum_name!r} id {page.forum_id} threads {len(page.threads):3}"
        f" total_count {page.page.total_count} total_page {page.page.total_page} created {span}"
    )
    return page


def cmd_list(forum: str) -> int:
    run = open_run(forum, "list")
    fetcher = Fetcher(RateLimiter())
    ctx = CrawlContext(run, fetcher)
    try:
        first = frs(ctx, forum, 1, sort=app_api.SORT_CREATE)
        good = frs(ctx, forum, 1, sort=app_api.SORT_CREATE, good=True)
        frs(ctx, forum, 1, sort=app_api.SORT_REPLY)
        last = first.page.total_page
        if last - 1 > LIST_BUDGET - len(run):
            print(f"full walk needs {last - 1} more requests, {LIST_BUDGET - len(run)} left: stop")
            return 1
        for pn in range(2, last + 1):
            frs(ctx, forum, pn, sort=app_api.SORT_CREATE)
        # The featured list is the only one that reaches before 2016 (step 3), so walk
        # it too when it fits; otherwise say so and keep what the run has.
        good_last = good.page.total_page
        if good_last - 1 > LIST_BUDGET - len(run):
            print(f"featured walk needs {good_last - 1}, {LIST_BUDGET - len(run)} left: skipped")
        else:
            for pn in range(2, good_last + 1):
                frs(ctx, forum, pn, sort=app_api.SORT_CREATE, good=True)
    except (FetchError, NotFound, ParseError, OverBudget) as exc:
        return stop(run, exc)
    finally:
        fetcher.close()
    print(f"run {run.id}: {len(run)} requests")
    return 0


def listed_threads(forum: str) -> dict[int, app_api.ThreadRow]:
    """Every thread in the finished list run, once (all three lists)."""
    run = RawStore(DATA).finished_run(PLATFORM, f"{forum}_list")
    out: dict[int, app_api.ThreadRow] = {}
    for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
        page = app_api.parse_frs((run.path / json.loads(line)["file"]).read_bytes())
        for t in page.threads:
            out.setdefault(t.tid, t)
    return out


def pick(threads: dict[int, app_api.ThreadRow]) -> list[int]:
    by_year: dict[int, list[int]] = defaultdict(list)
    for t in threads.values():
        by_year[china_year(t.created) if t.created else 0].append(t.tid)
    k = per_cell_for_cap({y: len(v) for y, v in by_year.items()}, THREAD_BUDGET)
    out = []
    for y, tids in sorted(by_year.items()):
        tids.sort()
        out += random.Random(f"{SEED}:{y}").sample(tids, min(k, len(tids)))
    print(f"{len(threads)} listed threads; per-year cap {k}; {len(out)} picked")
    return sorted(out)


def cmd_threads(forum: str) -> int:
    picked = pick(listed_threads(forum))
    run = open_run(forum, "threads")
    fetcher = Fetcher(RateLimiter())
    ctx = CrawlContext(run, fetcher)
    outcomes: Counter[str] = Counter()
    try:
        for i, tid in enumerate(picked, 1):
            item = ctx.post(
                app_api.PB_URL,
                content=app_api.multipart(app_api.pb_body(tid, 1, RN_PB)),
                kind="pb",
                name=f"pb_{tid}_pn1.bin",
                headers=app_api.HEADERS,
            )
            try:
                app_api.parse_pb(item.body)
                outcomes["opened"] += 1
            except app_api.ApiError as exc:
                if exc.code not in app_api.GONE_CODES:
                    raise
                outcomes[f"gone_{exc.code}"] += 1
            if i % 25 == 0 or i == len(picked):
                print(f"{i:4}/{len(picked)} {dict(outcomes)}")
    except (FetchError, NotFound, ParseError) as exc:
        return stop(run, exc)
    finally:
        fetcher.close()
    print(f"run {run.id}: {ctx.counts} {dict(outcomes)}")
    return 0


def cmd_finish(forum: str, stage: str) -> int:
    run = open_run(forum, stage)
    run.finish({"requests": len(run)}, datetime.now(UTC))
    digest = hashlib.sha256((run.path / MANIFEST).read_bytes()).hexdigest()
    print(f"finished run {run.id}: {len(run)} requests, manifest sha256 {digest}")
    return 0


def cmd_summary(forum: str) -> int:
    threads = listed_threads(forum)
    years: Counter[int] = Counter(china_year(t.created) for t in threads.values() if t.created)
    undated = sum(not t.created for t in threads.values())
    print(f"listed threads {len(threads)} (no creation time: {undated})")
    print("created  threads")
    for y, n in sorted(years.items()):
        print(f"{y}  {n:7}")
    run = RawStore(DATA).finished_run(PLATFORM, f"{forum}_threads")
    outcomes: Counter[str] = Counter()
    for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
        try:
            app_api.parse_pb((run.path / json.loads(line)["file"]).read_bytes())
            outcomes["opened"] += 1
        except app_api.ApiError as exc:
            outcomes[f"gone_{exc.code}"] += 1
    print(f"threads run {run.id}: {dict(outcomes)}")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("cmd", choices=["list", "threads", "finish", "summary"])
    p.add_argument("stage", nargs="?", choices=STAGES)
    p.add_argument("--forum", choices=list(FORUMS), required=True)
    a = p.parse_args()
    if a.cmd == "finish":
        if a.stage is None:
            p.error("finish needs a stage: list or threads")
        return cmd_finish(a.forum, a.stage)
    cmds = {"list": cmd_list, "threads": cmd_threads, "summary": cmd_summary}
    return cmds[a.cmd](a.forum)


if __name__ == "__main__":
    sys.exit(main())
