"""Batch D step 2, offline: search the thread titles already held for the lexicon terms.

Titles come only from finished runs already on disk (docs/coverage.md, "Tier 1"):
- the Wayback list pages (step 1, wayback/list_pages);
- the frs/page lists of step 3 (tieba_app/list_depth);
- the lists of step 7 (tieba_app/feixue_list, tieba_app/feixueba_list).
No network. A title qualifies by echotrace.tier1.match_title. Threads already in
tier 2 or 3 (every tid requested in tieba_app/survival or tieba_app/feixueba_threads)
are left out.

Writes, under data/ (gitignored):
- crawl_queue/tier1.txt: the queue, one tid per line, sorted, with NO approval line;
  the crawl session ignores it until Yuhan's line `# approved <date> cap <K>` is added.
- crawl_queue/tier1_narrow.txt: the same without hostile-only matches.
- phase0/tier1_titles.csv: tid, forum, hostile_only, the qualifying terms (no titles).
Prints counts per forum.

Run from backend/:
    uv run python -I ../scripts/phase0/title_search.py
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from echotrace.fetch.store import MANIFEST, RawRun, RawStore
from echotrace.lexicon import PACK_0_2_0, load
from echotrace.sources.base import ParseError
from echotrace.sources.tieba import app_api, list_html
from echotrace.tier1 import match_title

DATA = Path(__file__).resolve().parents[2] / "data"
QUEUE = DATA / "crawl_queue"
OUT = DATA / "phase0"
APP_LISTS = {"list_depth": None, "feixue_list": "feixue", "feixueba_list": "feixueba"}
TIER23 = ("survival", "feixueba_threads")
FRS_FORUM = re.compile(r"^frs_([a-z]+)_")
PB_FILE = re.compile(r"^pb_(\d+)_pn\d+\.bin$")
RN = 30  # floors per pb/page, as every run so far


def est_pages(replies: int | None) -> int | None:
    """An estimate, not a count: pages from the largest reply count a list showed."""
    return None if replies is None else replies // RN + 1


def entries(run: RawRun) -> list[str]:
    lines = (run.path / MANIFEST).read_text(encoding="utf-8").splitlines()
    return [json.loads(line)["file"] for line in lines]


Held = dict[int, tuple[str, set[str]]]


def held_titles(store: RawStore) -> tuple[Held, dict[int, int], Counter[str]]:
    """tid -> (forum, every title seen for it); tid -> the most replies any list showed;
    and counts of pages that did not parse."""
    titles: Held = {}
    replies: dict[int, int] = {}
    skipped: Counter[str] = Counter()

    def add(tid: int, forum: str, title: str, n: int | None) -> None:
        titles.setdefault(tid, (forum, set()))[1].add(title)
        if n is not None:
            replies[tid] = max(n, replies.get(tid, 0))

    run = store.finished_run("wayback", "list_pages")
    for name in entries(run):
        try:
            rows = list_html.parse_list((run.path / name).read_bytes())
        except ParseError:
            skipped["wayback"] += 1
            continue
        for r in rows:
            add(r.tid, name.split("_")[0], r.title, r.replies)
    for key, forum in APP_LISTS.items():
        run = store.finished_run("tieba_app", key)
        for name in entries(run):
            try:
                page = app_api.parse_frs((run.path / name).read_bytes())
            except ParseError:
                skipped[key] += 1
                continue
            m = FRS_FORUM.match(name)
            f = forum or (m.group(1) if m else "?")
            for t in page.threads:
                add(t.tid, f, t.title, t.replies)
    return titles, replies, skipped


def tier23(store: RawStore) -> set[int]:
    out = set()
    for key in TIER23:
        for name in entries(store.finished_run("tieba_app", key)):
            m = PB_FILE.match(name)
            if m:
                out.add(int(m.group(1)))
    return out


def main() -> int:
    store = RawStore(DATA)
    lx = load(PACK_0_2_0)  # the tier-1 queue was drawn and approved with 0.2.0
    matcher = lx.matcher()
    titles, replies, skipped = held_titles(store)
    excluded = tier23(store)
    rows = []
    seen: Counter[str] = Counter()
    for tid, (forum, ts) in titles.items():
        seen[forum] += 1
        found = set().union(*(matcher.find(t) for t in ts))
        m = match_title(found, lx)
        if m is not None:
            rows.append((tid, forum, m.hostile_only, m.terms, tid in excluded))
    rows.sort()
    queue = [r for r in rows if not r[4]]
    QUEUE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (QUEUE / "tier1.txt").write_text("".join(f"{r[0]}\n" for r in queue), encoding="utf-8")
    narrow = [r for r in queue if not r[2]]
    (QUEUE / "tier1_narrow.txt").write_text("".join(f"{r[0]}\n" for r in narrow), encoding="utf-8")
    with (OUT / "tier1_titles.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["tid", "forum", "hostile_only", "in_tier23", "est_pages", "terms"])
        for tid, forum, hostile_only, terms, in_t23 in rows:
            n = est_pages(replies.get(tid))
            cells = [tid, forum, int(hostile_only), int(in_t23), "" if n is None else n]
            w.writerow([*cells, "|".join(terms)])

    by: dict[str, Counter[str]] = defaultdict(Counter)
    for _, forum, hostile_only, _, in_t23 in rows:
        by[forum]["match"] += 1
        by[forum]["in_tier23"] += in_t23
        by[forum]["queued"] += not in_t23
        by[forum]["queued_hostile_only"] += (not in_t23) and hostile_only
    print(f"lexicon {lx.version}; pages skipped (no rows): {dict(skipped)}")
    print("forum      titles  match  in_t23  queued  hostile_only")
    for forum in sorted(seen):
        c = by[forum]
        print(
            f"{forum:9} {seen[forum]:7} {c['match']:6} {c['in_tier23']:7} "
            f"{c['queued']:7} {c['queued_hostile_only']:13}"
        )
    print(f"queue {len(queue)} (narrow {len(narrow)}); tier 2/3 tids {len(excluded)}")
    for name, q in (("queue", queue), ("narrow", narrow)):
        est = [est_pages(replies.get(r[0])) for r in q]
        known = [n for n in est if n is not None]
        unknown = len(est) - len(known)
        print(f"{name}: est. pages {sum(known)} (estimate), reply count unknown for {unknown}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
