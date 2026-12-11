"""Batch C steps 4, 5 and 8, offline: term counts per year and posts per author.

Reads one finished pb/page run (--source: step 2, survival.py, by default; or a
step-7 run of feixue.py) and nothing else; no network. With --deep, it adds the
step-8 runs of deep.py for the same threads: floors from later pages (deep_pages)
and comments inside floors (deep_comments). Other sources than the default, and
--deep, write CSVs with a suffix.
- Step 4 (design-draft 5.4, D3): for each year, the units of text fetched (floors,
  and with --deep comments) and, per lexicon term, how many units contain it, for
  all units and for comments alone. A unit's year is its own time in China time
  (UTC+8), not its thread's. Floors and comments are each counted once (by id).
- Step 5 (L4 input): how many units each author wrote in that same set, as a
  distribution only. No author id is written anywhere.
- Batch D (venue x year table): per forum and year, the units, threads and
  distinct authors (units_by_forum*.csv). A step-2 thread's forum is the one in
  data/phase0/survival.csv (survival.py summary); a step-7 thread's is its source.
  For the L4 rule (design-draft 5.2), author_years_by_forum*.csv: per forum, how
  many (author, calendar year) pairs wrote 1, 2, 3-5, ... units there that year.

Run from backend/:
    uv run python -I ../scripts/phase0/thread_text.py [--source KEY] [--deep]
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from echotrace.fetch.store import MANIFEST, RawRun, RawStore
from echotrace.lexicon import PACK, load
from echotrace.sources.tieba import app_api

DATA = Path(__file__).resolve().parents[2] / "data"
OUT = DATA / "phase0"
CHINA = timezone(timedelta(hours=8))
# finished tieba_app pb/page runs: step 2, and step 7 (feixue.py)
SOURCES = ("survival", "feixue_threads", "feixueba_threads")
BUCKETS = [(1, 1), (2, 2), (3, 5), (6, 10), (11, 50), (51, None)]
FLOOR_FILE = re.compile(r"^floor_(\d+)_(\d+)_pn\d+\.bin$")


@dataclass(frozen=True)
class Unit:
    """One piece of text someone wrote: a floor or a comment inside a floor."""

    tid: int
    comment: bool
    time: int
    author_id: int
    text: str


def bodies(run: RawRun) -> list[tuple[str, bytes]]:
    out = []
    for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
        name = json.loads(line)["file"]
        out.append((name, (run.path / name).read_bytes()))
    return out


def floors_of(run: RawRun) -> list[app_api.PbPage]:
    pages = []
    for _, body in bodies(run):
        try:
            pages.append(app_api.parse_pb(body))
        except app_api.ApiError as exc:
            if exc.code not in app_api.GONE_CODES:
                raise
    return pages


def units(source: str, deep: bool) -> tuple[str, list[Unit]]:
    store = RawStore(DATA)
    run = store.finished_run("tieba_app", source)
    pages = floors_of(run)
    tids = {pg.tid for pg in pages}
    ids = [run.id]
    if deep:
        more = store.finished_run("tieba_app", "deep_pages")
        pages += [pg for pg in floors_of(more) if pg.tid in tids]
        ids.append(more.id)
    floors: dict[int, Unit] = {}
    for pg in pages:
        for f in pg.posts:
            floors[f.pid] = Unit(pg.tid, False, f.time, f.author_id, f.text)
    comments: dict[int, Unit] = {}
    if deep:
        run_c = store.finished_run("tieba_app", "deep_comments")
        ids.append(run_c.id)
        for name, body in bodies(run_c):
            m = FLOOR_FILE.match(name)
            if m is None:
                raise ValueError(f"unexpected file in deep_comments: {name}")
            tid = int(m.group(1))
            if tid not in tids:
                continue
            try:
                page = app_api.parse_floor(body)
            except app_api.ApiError as exc:
                if exc.code not in app_api.GONE_CODES:
                    raise
                continue
            for c in page.comments:
                comments[c.cid] = Unit(tid, True, c.time, c.author_id, c.text)
    return "+".join(ids), [*floors.values(), *comments.values()]


def year(ts: int) -> int:
    return datetime.fromtimestamp(ts, CHINA).year


def terms_by_year(items: list[Unit], suffix: str, lexicon_path: Path) -> None:
    lexicon = load(lexicon_path)
    terms = lexicon.terms()
    matcher = lexicon.matcher(terms)
    n_floors: Counter[int] = Counter()
    n_comments: Counter[int] = Counter()
    threads: dict[int, set[int]] = defaultdict(set)
    hits: dict[int, Counter[str]] = defaultdict(Counter)
    comment_hits: dict[int, Counter[str]] = defaultdict(Counter)
    for u in items:
        y = year(u.time)
        (n_comments if u.comment else n_floors)[y] += 1
        threads[y].add(u.tid)
        for t in matcher.find(u.text):
            hits[y][t] += 1
            if u.comment:
                comment_hits[y][t] += 1
    years = sorted(set(n_floors) | set(n_comments))
    with (OUT / f"terms_by_year{suffix}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["term", "group", "context_dependent", "unit", *years])
        w.writerow(["(floors)", "", "", "", *(n_floors[y] for y in years)])
        w.writerow(["(comments)", "", "", "", *(n_comments[y] for y in years)])
        w.writerow(["(threads)", "", "", "", *(len(threads[y]) for y in years)])
        group_of: dict[str, list[str]] = defaultdict(list)  # a term may sit in two groups
        for g, ts in lexicon.groups.items():
            for t in ts:
                group_of[t].append(g)
        for t in terms:
            flag = int(t in lexicon.context_dependent)
            g = "+".join(group_of[t])
            w.writerow([t, g, flag, "all", *(hits[y][t] for y in years)])
            w.writerow([t, g, flag, "comment", *(comment_hits[y][t] for y in years)])
    print(f"lexicon {lexicon.version}: {len(terms)} terms")
    print("year  floors comments threads  terms with hits (units)")
    for y in years:
        top = ", ".join(f"{t} {n}" for t, n in hits[y].most_common(6))
        print(f"{y}  {n_floors[y]:6} {n_comments[y]:8} {len(threads[y]):7}  {top}")


def authors(items: list[Unit], suffix: str) -> None:
    by_author: Counter[int] = Counter(u.author_id for u in items)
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


def forum_of(source: str) -> dict[int, str] | str:
    """Forum key per tid for step 2 (from survival.csv), or the one forum of a step-7 source."""
    if source != "survival":
        return "feixue" if source == "feixue_threads" else "feixueba"
    with (OUT / "survival.csv").open(encoding="utf-8", newline="") as f:
        return {int(r["tid"]): r["forum"] for r in csv.DictReader(f)}


def units_by_forum(items: list[Unit], suffix: str, forums: dict[int, str] | str) -> None:
    n_floors: Counter[tuple[str, int]] = Counter()
    n_comments: Counter[tuple[str, int]] = Counter()
    threads: dict[tuple[str, int], set[int]] = defaultdict(set)
    people: dict[tuple[str, int], set[int]] = defaultdict(set)
    per_author_year: Counter[tuple[str, int, int]] = Counter()
    for u in items:
        key = (forums if isinstance(forums, str) else forums[u.tid], year(u.time))
        (n_comments if u.comment else n_floors)[key] += 1
        threads[key].add(u.tid)
        if u.author_id:
            people[key].add(u.author_id)
            per_author_year[(*key, u.author_id)] += 1
    with (OUT / f"units_by_forum{suffix}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["forum", "year", "floors", "comments", "threads", "authors"])
        for key in sorted(threads):
            w.writerow([*key, n_floors[key], n_comments[key], len(threads[key]), len(people[key])])
    dist: Counter[tuple[str, str]] = Counter()
    for (forum, _, _), n in per_author_year.items():
        lo, hi = next((lo, hi) for lo, hi in BUCKETS if n >= lo and (hi is None or n <= hi))
        dist[(forum, f"{lo}" if lo == hi else f"{lo}-{hi or ''}")] += 1
    with (OUT / f"author_years_by_forum{suffix}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["forum", "units_in_year", "author_years"])
        for forum in sorted({k[0] for k in dist}):
            for lo, hi in BUCKETS:
                b = f"{lo}" if lo == hi else f"{lo}-{hi or ''}"
                w.writerow([forum, b, dist[(forum, b)]])


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("--source", choices=SOURCES, default="survival")
    p.add_argument("--deep", action="store_true", help="add step 8's later pages and comments")
    p.add_argument("--lexicon", type=Path, default=PACK, help="lexicon pack (default: current)")
    a = p.parse_args()
    suffix = ("" if a.source == "survival" else f"_{a.source}") + ("_deep" if a.deep else "")
    run_ids, items = units(a.source, a.deep)
    OUT.mkdir(parents=True, exist_ok=True)
    n_comments = sum(u.comment for u in items)
    print(f"runs {run_ids}: {len(items) - n_comments} floors, {n_comments} comments")
    terms_by_year(items, suffix, a.lexicon)
    authors(items, suffix)
    units_by_forum(items, suffix, forum_of(a.source))
    print(f"wrote {OUT / f'terms_by_year{suffix}.csv'} and {OUT / f'posts_per_author{suffix}.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
