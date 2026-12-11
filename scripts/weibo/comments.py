"""Crawl the comments of one Weibo post, logged in with the cookie in .env (D4 in docs/SOURCES.md).

The cookie comes from WEIBO_COOKIE in the repo's .env, which Yuhan fills in herself.
It is sent as a header and never printed, logged or saved. 5 s between requests;
the run stops at the first refusal, unexpected page, error or over-budget. A run
that stopped resumes from its saved responses when started again.

Run from backend/:
    uv run python -I ../scripts/weibo/comments.py crawl <post url> [--flow 0|1] [--budget N]
    uv run python -I ../scripts/weibo/comments.py summary <post url> [--flow 0|1]

flow 0 is the page's "by heat" order, flow 1 "by time". One run per (post, flow):
data/raw/weibo/post_<id>_f<flow>/<run id>/.
"""

from __future__ import annotations

import argparse
import logging
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from echotrace.fetch.context import CrawlContext
from echotrace.fetch.http import Fetcher, FetchError
from echotrace.fetch.limiter import RateLimiter
from echotrace.fetch.store import RawRun, RawStore
from echotrace.sources.base import ParseError
from echotrace.sources.weibo import (
    FLOW_HOT,
    FLOW_TIME,
    OverBudget,
    PostRef,
    crawl_post,
    parse_page,
    parse_post_url,
)

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
ENV = ROOT / ".env"
PLATFORM = "weibo"
DELAY_S = 5.0  # above the 3 s floor: this crawl acts as an account
MAX_PAGES, MAX_REPLY_PAGES = 200, 50
DEFAULT_BUDGET = 300  # requests per run; raise it per run on purpose, not here


def read_cookie(env: Path) -> str:
    """WEIBO_COOKIE from .env. Exits without echoing anything of the value."""
    for line in env.read_text(encoding="utf-8").splitlines():
        if line.startswith("WEIBO_COOKIE="):
            value = line.split("=", 1)[1].strip().strip("'\"")
            if "SUB=" not in value:
                sys.exit("WEIBO_COOKIE has no SUB= part: copy the whole cookie header again")
            return value
    sys.exit(f"no WEIBO_COOKIE line in {env}")


def run_key(ref: PostRef, flow: int) -> str:
    return f"post_{ref.post_id}_f{flow}"


def crawl(ref: PostRef, flow: int, budget: int) -> int:
    cookie = read_cookie(ENV)
    run = RawStore(DATA).open_run(PLATFORM, run_key(ref, flow), now=datetime.now(UTC))
    print(f"run {run.id} ({len(run)} saved responses)")
    fetcher = Fetcher(RateLimiter(DELAY_S))
    ctx = CrawlContext(run, fetcher)
    try:
        result = crawl_post(
            ctx,
            ref,
            cookie=cookie,
            flow=flow,
            max_pages=MAX_PAGES,
            max_reply_pages=MAX_REPLY_PAGES,
            budget=budget,
        )
    except (ParseError, FetchError, OverBudget) as exc:  # Refused is a ParseError
        print(f"STOP {type(exc).__name__}: {exc}")
        print(f"counts {ctx.counts}; the run stays unfinished and resumes when started again")
        return 2
    finally:
        fetcher.close()
    print(f"counts {ctx.counts}; {result}")
    run.finish(
        {**ctx.counts, "pages": result.pages, "reply_pages": result.reply_pages}, datetime.now(UTC)
    )
    if not result.complete:
        print(f"incomplete: the page cap of {MAX_PAGES} was reached")
    return 0


def summary(ref: PostRef, flow: int) -> int:
    base = DATA / "raw" / PLATFORM / run_key(ref, flow)
    runs = sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []
    if not runs:
        sys.exit(f"no run in {base}")
    run = RawRun(DATA / "raw", runs[-1])
    top: dict[int, datetime] = {}
    replies: dict[int, datetime] = {}
    reported: int | None = None
    regions = 0
    for item in run.responses():
        page = parse_page(item)
        if item.kind == "comments" and reported is None:
            reported = page.total_number
        for c in page.comments:
            if item.kind == "comments":
                top[c.id] = c.created_at
                regions += c.region is not None
                for r in c.inline:
                    replies[r.id] = r.created_at
            else:
                replies[c.id] = c.created_at
    state = "finished" if run.finished else "UNFINISHED"
    print(f"run {run.id} ({state}): {len(run)} responses")
    print(
        f"top-level comments {len(top)}, replies {len(replies)}, together {len(top) + len(replies)}"
    )
    print(f"total_number on page 1: {reported if reported is not None else '-'}")
    print(f"top-level comments with an IP region: {regions}")
    dates = sorted([*top.values(), *replies.values()])
    if dates:
        print(f"first {dates[0].isoformat()}, last {dates[-1].isoformat()}")
        years = Counter(d.year for d in dates)
        print("per year: " + ", ".join(f"{y}: {n}" for y, n in sorted(years.items())))
    return 0


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("crawl", "summary"))
    parser.add_argument("url", help="https://weibo.com/<uid>/<code>")
    parser.add_argument("--flow", type=int, choices=(FLOW_HOT, FLOW_TIME), default=FLOW_TIME)
    parser.add_argument("--budget", type=int, default=DEFAULT_BUDGET)
    args = parser.parse_args()
    ref = parse_post_url(args.url)
    if args.command == "crawl":
        return crawl(ref, args.flow, args.budget)
    return summary(ref, args.flow)


if __name__ == "__main__":
    sys.exit(main())
