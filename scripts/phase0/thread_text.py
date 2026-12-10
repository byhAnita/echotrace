"""Batch C steps 4 and 5, offline: term counts per year and posts per author.

Reads one finished pb/page run (--source: step 2, survival.py, by default; or a
step-7 run of feixue.py) and nothing else; no network. Other sources write CSVs
with the source as a suffix.
- Step 4 (design-draft 5.4, D3): for each year, the posts fetched (floors 1-30 of
  page 1 of each opened thread) and, per lexicon term, how many of them contain it.
  A post's year is its own time in China time (UTC+8), not its thread's.
- Step 5 (L4 input): how many posts each author wrote in that same set, as a
  distribution only. No author id is written anywhere.

Run from backend/:
    uv run python -I ../scripts/phase0/thread_text.py
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from echotrace.fetch.store import MANIFEST, RawStore
from echotrace.lexicon import Matcher, load
from echotrace.sources.tieba import app_api

DATA = Path(__file__).resolve().parents[2] / "data"
OUT = DATA / "phase0"
CHINA = timezone(timedelta(hours=8))
# finished tieba_app pb/page runs: step 2, and step 7 (feixue.py)
SOURCES = ("survival", "feixue_threads", "feixueba_threads")
BUCKETS = [(1, 1), (2, 2), (3, 5), (6, 10), (11, 50), (51, None)]


def opened_pages(source: str) -> tuple[str, list[app_api.PbPage]]:
    run = RawStore(DATA).finished_run("tieba_app", source)
    pages = []
    for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        try:
            pages.append(app_api.parse_pb((run.path / entry["file"]).read_bytes()))
        except app_api.ApiError as exc:
            if exc.code not in app_api.GONE_CODES:
                raise
    return run.id, pages


def year(ts: int) -> int:
    return datetime.fromtimestamp(ts, CHINA).year


def terms_by_year(pages: list[app_api.PbPage], suffix: str) -> None:
    lexicon = load()
    terms = lexicon.terms()
    matcher = Matcher(terms)
    posts: Counter[int] = Counter()
    threads: dict[int, set[int]] = defaultdict(set)
    hits: dict[int, Counter[str]] = defaultdict(Counter)
    for page in pages:
        for p in page.posts:
            y = year(p.time)
            posts[y] += 1
            threads[y].add(page.tid)
            for t in matcher.find(p.text):
                hits[y][t] += 1
    years = sorted(posts)
    with (OUT / f"terms_by_year{suffix}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["term", "group", "context_dependent", *years])
        w.writerow(["(posts)", "", "", *(posts[y] for y in years)])
        w.writerow(["(threads)", "", "", *(len(threads[y]) for y in years)])
        group_of: dict[str, list[str]] = defaultdict(list)  # a term may sit in two groups
        for g, ts in lexicon.groups.items():
            for t in ts:
                group_of[t].append(g)
        for t in terms:
            flag = int(t in lexicon.context_dependent)
            w.writerow([t, "+".join(group_of[t]), flag, *(hits[y][t] for y in years)])
    print(f"lexicon {lexicon.version}: {len(terms)} terms")
    print("year  posts threads  terms with hits (posts)")
    for y in years:
        top = ", ".join(f"{t} {n}" for t, n in hits[y].most_common(6))
        print(f"{y}  {posts[y]:5} {len(threads[y]):7}  {top}")


def authors(pages: list[app_api.PbPage], suffix: str) -> None:
    by_author: Counter[int] = Counter(p.author_id for page in pages for p in page.posts)
    unknown = by_author.pop(0, 0)
    counts = sorted(by_author.values(), reverse=True)
    total = sum(counts)
    rows = []
    for lo, hi in BUCKETS:
        n = sum(1 for c in counts if c >= lo and (hi is None or c <= hi))
        rows.append((f"{lo}" if lo == hi else f"{lo}-{hi or ''}", n))
    top10 = sum(counts[:10])
    top1pct = sum(counts[: max(1, len(counts) // 100)])
    with (OUT / f"posts_per_author{suffix}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["posts_by_author", "authors"])
        w.writerows(rows)
    print(f"posts {total + unknown} (author id 0: {unknown}); authors {len(counts)}")
    print("posts by one author -> authors: " + ", ".join(f"{b}: {n}" for b, n in rows))
    if total:
        share10, share1 = top10 / total, top1pct / total
        print(f"top 10 authors {share10:.1%} of posts; top 1% of authors {share1:.1%}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("--source", choices=SOURCES, default="survival")
    source = p.parse_args().source
    suffix = "" if source == "survival" else f"_{source}"
    run_id, pages = opened_pages(source)
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"run {run_id}: {len(pages)} opened threads")
    terms_by_year(pages, suffix)
    authors(pages, suffix)
    print(f"wrote {OUT / f'terms_by_year{suffix}.csv'} and {OUT / f'posts_per_author{suffix}.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
