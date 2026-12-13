"""The crawl-all corpus (tiers 1-3) and the measures M1-M6 of docs/coverage.md, offline.

No network. Three commands, run in order (from backend/):
    uv run python -I ../scripts/phase0/crawl_corpus.py build
    uv run python -I ../scripts/phase0/crawl_corpus.py tables
    uv run python -I ../scripts/phase0/crawl_corpus.py sample

- build: every held page and floor-comment page of the tier 1-3 threads, found with
  crawl_all.py's own have-index and tier definitions (imported, not copied), into
  data/phase0/crawl_corpus.jsonl: one unit per line (a title, floor or comment, each
  once by id) with its set (A: step 2's threads, tiers 2-3; B: feixueba's; C: tier 1),
  forum, thread, time and text. Author ids are replaced by a pseudonym (1, 2, ... in
  order of first appearance) and the mapping is not kept. Also crawl_threads.csv.
- tables: M1 (terms per year, lexicon 0.2.0; 0.3.0 as exploratory), M2-M4 and M6
  (crawl_measures.csv), M5 (crawl_m5.csv) and the corpus overview. It prints the
  overview, M1's narrative / source_2012 rows, M5 and the cue-L2 part of M6 only:
  M2-M4 and H are not printed before the proxy check (coverage.md, frozen rules).
- sample: the proxy check's seeded sample (seed 20261211) of 100 H units of sets A and
  B in P0-P2, and every cue-L2 unit up to 200, into data/phase0/proxy_check.csv with
  empty columns for the hand codes.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from types import ModuleType

from echotrace.lexicon import PACK, PACK_0_2_0, Lexicon, Matcher, load
from echotrace.measures import (
    BROADCAST,
    CHINA,
    MEASURES,
    PERIODS,
    Cues,
    Share,
    cues,
    draw,
    fmt,
    period,
    thread_context,
    unit_measures,
)
from echotrace.sources.tieba import app_api

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data"
OUT = DATA / "phase0"
CORPUS = OUT / "crawl_corpus.jsonl"
THREADS = OUT / "crawl_threads.csv"
SETS = {1: "C", 2: None, 3: "A"}  # tier 2 holds sets A and B
RATE_SETS = ("A", "B")  # set C never enters a rate
PROXY_N, CUE_L2_N = 100, 200


def crawl_all() -> ModuleType:
    spec = importlib.util.spec_from_file_location("crawl_all", HERE / "crawl_all.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["crawl_all"] = mod  # dataclasses look their module up here
    spec.loader.exec_module(mod)
    return mod


@dataclass(frozen=True)
class Unit:
    set: str
    forum: str
    tid: int
    kind: str  # title, floor or comment
    id: int  # tid for a title, pid for a floor, cid for a comment
    time: int
    author: int  # pseudonym; 0 = unknown
    text: str


def day(ts: int) -> str:
    return datetime.fromtimestamp(ts, CHINA).strftime("%Y-%m-%d")


def year(ts: int) -> int:
    return datetime.fromtimestamp(ts, CHINA).year


# ---------------------------------------------------------------- build


def cmd_build() -> int:
    ca = crawl_all()
    held, absent, refused = ca.have_index(DATA)
    print(
        f"have-index: {len(held.pages)} pages, {len(held.floors)} comment pages, "
        f"{absent} manifest files absent, {refused} stored refusals left out"
    )
    src = ca.source_threads(DATA)
    tiers = {t: ca.tier_tids(DATA, t)[0] for t in (1, 2, 3)}
    with (OUT / "survival.csv").open(encoding="utf-8", newline="") as f:
        step2_forum = {int(r["tid"]): r["forum"] for r in csv.DictReader(f)}
    with (OUT / "tier1_titles.csv").open(encoding="utf-8", newline="") as f:
        t1_forum = {int(r["tid"]): r["forum"] for r in csv.DictReader(f)}

    where: dict[int, tuple[str, str, int]] = {}  # tid -> set, forum, tier
    for tier, tids in tiers.items():
        for tid in tids:
            if tier == 1:
                s, forum = "C", t1_forum[tid]
            elif tid in src["survival"]:
                s, forum = "A", step2_forum[tid]
            else:
                s, forum = "B", "feixueba"
            if tid in where:
                raise SystemExit(f"thread {tid} is in two tiers")
            where[tid] = (s, forum, tier)

    pages: dict[int, list[tuple[int, str]]] = defaultdict(list)
    for (tid, pn), path in held.pages.items():
        if tid in where:
            pages[tid].append((pn, path))
    floors: dict[int, list[str]] = defaultdict(list)
    for (tid, _, _), path in held.floors.items():
        if tid in where:
            floors[tid].append(path)

    pseudonym: dict[int, int] = {}

    def who(author_id: int) -> int:
        return pseudonym.setdefault(author_id, len(pseudonym) + 1) if author_id else 0

    n_units = 0
    with (
        CORPUS.open("w", encoding="utf-8", newline="\n") as out,
        THREADS.open("w", encoding="utf-8", newline="") as tf,
    ):
        tw = csv.writer(tf, lineterminator="\n")
        tw.writerow(
            [
                "set",
                "forum",
                "tier",
                "tid",
                "status",
                "created",
                "pages_held",
                "total_page",
                "floors",
                "comments",
            ]
        )
        for tid in sorted(where):
            s, forum, tier = where[tid]
            units: dict[tuple[str, int], Unit] = {}
            status, created, total = "absent", 0, 0
            for pn, path in sorted(pages[tid]):
                page = ca.parse_pb_file(path)
                if page is None:
                    status = "gone" if status == "absent" else status
                    continue
                status = "opened"
                if pn == 1 or not created:
                    created, total = page.created, page.page.total_page
                    units[("title", tid)] = Unit(
                        s, forum, tid, "title", tid, page.created, 0, page.title
                    )
                for p in page.posts:
                    units[("floor", p.pid)] = Unit(
                        s, forum, tid, "floor", p.pid, p.time, who(p.author_id), p.text
                    )
            for path in sorted(floors[tid]):
                try:
                    fl = app_api.parse_floor(Path(path).read_bytes())
                except app_api.ApiError as exc:
                    if exc.code not in app_api.GONE_CODES:
                        raise
                    continue
                for c in fl.comments:
                    units[("comment", c.cid)] = Unit(
                        s, forum, tid, "comment", c.cid, c.time, who(c.author_id), c.text
                    )
            # a title has no author of its own here: floor 1 carries the thread starter
            for u in units.values():
                out.write(json.dumps(u.__dict__, ensure_ascii=False) + "\n")
            n_units += len(units)
            kinds = Counter(k for k, _ in units)
            tw.writerow(
                [
                    s,
                    forum,
                    tier,
                    tid,
                    status,
                    day(created) if created else "",
                    len(pages[tid]),
                    total,
                    kinds["floor"],
                    kinds["comment"],
                ]
            )
    print(f"{len(where)} threads, {n_units} units, {len(pseudonym)} authors -> {CORPUS}")
    return 0


# ---------------------------------------------------------------- tables


def read_corpus() -> Iterator[Unit]:
    with CORPUS.open(encoding="utf-8") as f:
        for line in f:
            yield Unit(**json.loads(line))


@dataclass(frozen=True)
class Coded:
    unit: Unit
    found: frozenset[str]
    cues: Cues
    ctx: tuple[bool, bool]


def code(lx: Lexicon) -> list[Coded]:
    """Every unit with the terms of `lx` found in it, its cues and its thread context."""
    matcher: Matcher = lx.matcher()
    by_thread: dict[int, list[tuple[Unit, frozenset[str], Cues]]] = defaultdict(list)
    for u in read_corpus():
        found = frozenset(matcher.find(u.text))
        by_thread[u.tid].append((u, found, cues(set(found), lx)))
    out: list[Coded] = []
    for items in by_thread.values():
        ctx = thread_context([(u.time, c.lina, c.narrative) for u, _, c in items])
        out += [Coded(u, f, c, x) for (u, f, c), x in zip(items, ctx, strict=True)]
    return out


def m1(coded: list[Coded], lx: Lexicon, name: str) -> None:
    """M1: per set, term and year, the units (and distinct authors) that contain the term,
    with the year's units and authors as the first rows."""
    units: dict[tuple[str, int], Share] = defaultdict(Share)
    hits: dict[tuple[str, str, int], Share] = defaultdict(Share)
    for c in coded:
        key = (c.unit.set, year(c.unit.time))
        units[key].add(True, c.unit.author)
        for t in c.found:
            hits[(c.unit.set, t, key[1])].add(True, c.unit.author)
    years = sorted({y for _, y in units})
    group_of: dict[str, list[str]] = defaultdict(list)
    for g, ts in lx.groups.items():
        for t in ts:
            group_of[t].append(g)
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["set", "term", "group", "context_dependent", "basis", *years])
        for s in ("A", "B", "C"):
            for basis in ("units", "authors"):
                w.writerow(
                    [
                        s,
                        "(all)",
                        "",
                        "",
                        basis,
                        *(
                            (units[(s, y)].n if basis == "units" else len(units[(s, y)].n_authors))
                            for y in years
                        ),
                    ]
                )
            for t in lx.terms():
                for basis in ("units", "authors"):
                    cells = []
                    for y in years:
                        h = hits.get((s, t, y))
                        cells.append(
                            0 if h is None else h.n if basis == "units" else len(h.n_authors)
                        )
                    w.writerow(
                        [s, t, "+".join(group_of[t]), int(t in lx.context_dependent), basis, *cells]
                    )


def cmd_tables() -> int:
    lx = load(PACK_0_2_0)
    coded = code(lx)
    print(f"lexicon {lx.version}: {len(coded)} units coded")
    m1(coded, lx, "crawl_terms_by_year.csv")
    lx3 = load(PACK)
    m1(code(lx3), lx3, f"crawl_terms_by_year_lexicon_{lx3.version}.csv")

    with (OUT / "survival.csv").open(encoding="utf-8", newline="") as f:
        surv: dict[tuple[str, int], Counter[str]] = defaultdict(Counter)
        for r in csv.DictReader(f):
            if r["created"]:
                y = int(r["created"][:4])
                surv[(r["forum"], y)]["opened" if r["outcome"] == "opened" else "gone"] += 1
    created: dict[int, int] = {}
    giants: set[int] = set()
    with THREADS.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["created"]:
                created[int(r["tid"])] = int(r["created"][:4])
            if r["tier"] == "3":
                giants.add(int(r["tid"]))

    # overview: units, threads and authors per set, forum and period
    over: dict[tuple[str, str, str], Share] = defaultdict(Share)
    kinds: Counter[tuple[str, str, str, str]] = Counter()
    threads: dict[tuple[str, str, str], set[int]] = defaultdict(set)
    for c in coded:
        u = c.unit
        for key in (
            (u.set, u.forum, period(u.time)),
            (u.set, "all", period(u.time)),
            (u.set, u.forum, "all"),
            (u.set, "all", "all"),
        ):
            over[key].add(True, u.author)
            kinds[(*key, u.kind)] += 1
            threads[key].add(u.tid)
    with (OUT / "crawl_overview.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "set",
                "forum",
                "period",
                "units",
                "titles",
                "floors",
                "comments",
                "threads",
                "authors",
            ]
        )
        for key in sorted(over):
            w.writerow(
                [
                    *key,
                    over[key].n,
                    kinds[(*key, "title")],
                    kinds[(*key, "floor")],
                    kinds[(*key, "comment")],
                    len(threads[key]),
                    len(over[key].n_authors),
                ]
            )

    # M2-M4 and M6, sets A and B only
    cells: dict[tuple[str, str, str, str], Share] = defaultdict(Share)
    for c in coded:
        u = c.unit
        if u.set not in RATE_SETS:
            continue
        groups = [u.forum, "all"]
        if u.set == "A":
            groups.append(f"giant {u.tid}" if u.tid in giants else "A without giants")
        for name, hit in unit_measures(c.cues, c.ctx).items():
            if hit is None:
                continue
            for g in groups:
                for p in (period(u.time), "all"):
                    cells[(name, u.set, g, p)].add(hit, u.author)
    with (OUT / "crawl_measures.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["measure", "denominator", "set", "group", "period", "k", "n", "k_authors", "n_authors"]
        )
        for (name, s, g, p), sh in sorted(
            cells.items(),
            key=lambda kv: (list(MEASURES).index(kv[0][0]), kv[0][1], kv[0][2], kv[0][3]),
        ):
            w.writerow(
                [name, MEASURES[name], s, g, p, sh.k, sh.n, len(sh.k_authors), len(sh.n_authors)]
            )

    # M5: cue-L2 units per forum, before and after the broadcast, earliest first
    l2 = sorted((c for c in coded if c.cues.narrative), key=lambda c: c.unit.time)
    with (OUT / "crawl_m5.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "set",
                "forum",
                "tid",
                "kind",
                "id",
                "date",
                "period",
                "terms",
                "thread_created",
                "survival_of_creation_year",
            ]
        )
        for c in l2:
            u = c.unit
            cy = created.get(u.tid)
            sv = surv.get((u.forum, cy)) if cy else None
            rate = fmt(sv["opened"], sv["opened"] + sv["gone"]) if sv else fmt(0, 0)
            terms = sorted(
                t
                for t in c.found
                if t in set(lx.groups["narrative"]) | set(lx.groups["source_2012"])
                and t not in lx.context_dependent
            )
            w.writerow(
                [
                    u.set,
                    u.forum,
                    u.tid,
                    u.kind,
                    u.id,
                    day(u.time),
                    period(u.time),
                    "|".join(terms),
                    cy or "",
                    rate,
                ]
            )

    print_summary(over, kinds, threads, l2, cells)
    return 0


def print_summary(
    over: dict[tuple[str, str, str], Share],
    kinds: Counter[tuple[str, str, str, str]],
    threads: dict[tuple[str, str, str], set[int]],
    l2: list[Coded],
    cells: dict[tuple[str, str, str, str], Share],
) -> None:
    print("\nset forum period: units (titles/floors/comments), threads, authors")
    for key in sorted(over):
        if key[1] == "all" or key[2] == "all":
            print(
                f"  {' '.join(key)}: {over[key].n} ({kinds[(*key, 'title')]}/"
                f"{kinds[(*key, 'floor')]}/{kinds[(*key, 'comment')]}), "
                f"{len(threads[key])} threads, {len(over[key].n_authors)} authors"
            )
    print("\nM5: cue-L2 units per set and forum, before / from the broadcast; earliest")
    by: dict[tuple[str, str], list[Coded]] = defaultdict(list)
    for c in l2:
        by[(c.unit.set, c.unit.forum)].append(c)
    for (s, forum), cs in sorted(by.items()):
        before = sum(c.unit.time < BROADCAST for c in cs)
        first = cs[0].unit
        print(
            f"  {s} {forum}: {before} before, {len(cs) - before} from; earliest "
            f"{day(first.time)} ({first.kind}, thread {first.tid})"
        )
    print("\nM6 (cue-L2 part only): per unit")
    for (name, s, g, p), sh in sorted(cells.items()):
        if (
            name == "cue-L2"
            and s == "A"
            and p == "all"
            and (g.startswith("giant") or g == "A without giants")
        ):
            print(f"  {g}: {fmt(sh.k, sh.n)}")
    for p in PERIODS:
        sh = cells.get(("cue-L2", "A", "all", p))
        if sh:
            print(f"  cue-L2 in set A, {p}: {fmt(sh.k, sh.n)}")


# ---------------------------------------------------------------- sample


def cmd_sample() -> int:
    lx = load(PACK_0_2_0)
    coded = [c for c in code(lx) if c.unit.set in RATE_SETS]
    key = {(c.unit.set, c.unit.tid, c.unit.kind, c.unit.id): c for c in coded}
    h = [k for k, c in key.items() if c.cues.hostile and period(c.unit.time) in ("P0", "P1", "P2")]
    l2 = [k for k, c in key.items() if c.cues.narrative]
    picked = [("H", k) for k in draw(h, PROXY_N)] + [("cue-L2", k) for k in draw(l2, CUE_L2_N)]
    path = OUT / "proxy_check.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "n",
                "drawn_as",
                "set",
                "forum",
                "tid",
                "kind",
                "id",
                "date",
                "terms",
                "slur",
                "text",
                "hostile",
                "toward_xufei",
                "refers_to_2012",
            ]
        )
        for i, (why, k) in enumerate(picked, 1):
            c = key[k]
            u = c.unit
            terms = sorted(c.found - set(lx.groups["identity_slur"]))
            slur = int(bool(c.found & set(lx.groups["identity_slur"])))
            w.writerow(
                [
                    i,
                    why,
                    u.set,
                    u.forum,
                    u.tid,
                    u.kind,
                    u.id,
                    day(u.time),
                    "|".join(terms),
                    slur,
                    u.text,
                    "",
                    "",
                    "",
                ]
            )
    print(
        f"H pool {len(h)} (sets A+B, P0-P2), drew {min(len(h), PROXY_N)}; cue-L2 pool "
        f"{len(l2)}, drew {min(len(l2), CUE_L2_N)} -> {path}"
    )
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("command", choices=("build", "tables", "sample"))
    a = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    return {"build": cmd_build, "tables": cmd_tables, "sample": cmd_sample}[a.command]()


if __name__ == "__main__":
    sys.exit(main())
