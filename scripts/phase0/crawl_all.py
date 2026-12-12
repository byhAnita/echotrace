"""Crawl-all: every page and every floor comment of the threads Phase 0 sampled.

The brief is docs/crawl-all-plan.md; results and the chunk log are in docs/crawl-all.md.
Tiers (each a complete set of threads):
- 2: the opened threads of step 2 (survival) and step 7 (feixueba_threads), except the
  two giant threads;
- 3: the two giant threads (the two largest total_page in survival);
- 1: the thread ids in <data>/crawl_queue/tier1.txt, only with its approval line.
Nothing is fetched twice: the have-index is built from the `file` field of every
manifest under raw/tieba_app/, finished runs and unfinished ones. Each run fetches the
missing pages first, then the comment pages of every floor with comments read so far.
A thread or floor deleted since (app_api.GONE_CODES) is counted and skipped. An errorno in
crawl_index.RETRY_CODES closes the run (written to retried.jsonl), waits (retry_wait) and
goes on in a new run with the rest of the budget; the refused body is not held, so the
request is made again. Any other errorno, refusal or 404, or a request that keeps failing
after its retries, stops the crawl and is written to refused.jsonl.

Run from backend/ (--data defaults to the main checkout's data folder):
    uv run python -I ../scripts/phase0/crawl_all.py plan --tier 2
    uv run python -I ../scripts/phase0/crawl_all.py run --tier 2 --cap 200
    uv run python -I ../scripts/phase0/crawl_all.py finish --tier 2
    uv run python -I ../scripts/phase0/crawl_all.py summary
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections import Counter, defaultdict, deque
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from echotrace.fetch.context import CrawlContext
from echotrace.fetch.http import Fetcher, FetchError, NotFound
from echotrace.fetch.limiter import RateLimiter
from echotrace.fetch.store import FINISHED, MANIFEST, RawRun, RawStore, RunNotFound
from echotrace.sources.base import ParseError
from echotrace.sources.tieba import app_api
from echotrace.sources.tieba.crawl_index import (
    FLOOR_RE,
    PB_RE,
    Held,
    has_next_comment_page,
    index_usable,
    missing_pages,
    next_comment_page,
    parse_approval,
    retry_wait,
)

DEFAULT_DATA = Path("D:/EchoTrace/data")
PLATFORM = "tieba_app"
SOURCES = ("survival", "feixueba_threads")
GIANTS = 2
TIER_CAPS = {2: 70_000, 3: 45_000}  # Yuhan's approval, 2026-12-11; tier 1's cap is in its file
RN_PB = 30  # as in steps 2, 7 and 8, so page n holds the same floors
COMMENT_PAGE = 30  # comments per pb/floor page
EXIT_REFUSED, EXIT_TIER_CAP = 3, 4


class Refused(Exception):
    pass


@dataclass
class Retry:
    """A run closed on an errorno that is retried: what failed, and the requests it used."""

    name: str
    code: int
    requests: int


@dataclass
class State:
    """What the held files say about a tier's threads."""

    tids: list[int]
    totals: dict[int, int | None] = field(default_factory=dict)
    gone: set[int] = field(default_factory=set)
    floors: set[tuple[int, int]] = field(default_factory=set)  # (tid, pid) with comments
    comments: dict[tuple[int, int], dict[int, bool | None]] = field(
        default_factory=lambda: defaultdict(dict)
    )


def manifests(data: Path) -> Iterable[tuple[Path, dict[str, object]]]:
    for path in sorted((data / "raw" / PLATFORM).glob("*/*/" + MANIFEST)):
        for line in path.read_text(encoding="utf-8").splitlines():
            yield path.parent, json.loads(line)


def have_index(data: Path) -> tuple[Held, int, int]:
    """The have-index, how many manifest lines point at a file that is not on disk, and
    how many held files are a stored refusal (left out of the index, so fetched again)."""
    pairs, absent = [], 0
    for run_dir, entry in manifests(data):
        name = entry["file"]
        if isinstance(name, str):
            if not (run_dir / name).is_file():
                absent += 1
            pairs.append((name, str(run_dir / name)))
    refused = {where for name, where in pairs if is_refused(name, Path(where))}
    return index_usable(pairs, refused), absent, len(refused)


def is_refused(name: str, path: Path) -> bool:
    """Whether a stored pb or floor body is a refusal: an errorno other than "gone"."""
    pb = PB_RE.fullmatch(name) is not None
    if not (pb or FLOOR_RE.fullmatch(name)) or not path.is_file():
        return False
    try:
        if pb:
            app_api.parse_pb(path.read_bytes())
        else:
            app_api.parse_floor(path.read_bytes())
    except app_api.ApiError as exc:
        return exc.code not in app_api.GONE_CODES
    return False


def parse_pb_file(path: str) -> app_api.PbPage | None:
    """A held pb page, or None for a thread that answered "gone"."""
    try:
        return app_api.parse_pb(Path(path).read_bytes())
    except app_api.ApiError as exc:
        if exc.code not in app_api.GONE_CODES:
            raise
        return None


def source_threads(data: Path) -> dict[str, dict[int, int]]:
    """tid -> total_page of every opened thread of each source run, from its page 1."""
    out: dict[str, dict[int, int]] = {}
    for key in SOURCES:
        run = RawStore(data).finished_run(PLATFORM, key)
        out[key] = {}
        for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
            page = parse_pb_file(str(run.path / json.loads(line)["file"]))
            if page is not None:
                out[key][page.tid] = max(page.page.total_page, 1)
    return out


def tier1(data: Path) -> tuple[int, list[int]] | None:
    path = data / "crawl_queue" / "tier1.txt"
    if not path.is_file():
        return None
    got = parse_approval(path.read_text(encoding="utf-8"))
    return None if got is None else (got[1], got[2])


def tier_tids(data: Path, tier: int) -> tuple[list[int], int]:
    """A tier's thread ids and its request cap."""
    if tier == 1:
        got = tier1(data)
        if got is None:
            raise SystemExit("tier 1 has no approved queue file")
        return got[1], got[0]
    src = source_threads(data)
    giants = sorted(src["survival"], key=lambda t: src["survival"][t], reverse=True)[:GIANTS]
    if tier == 3:
        return sorted(giants), TIER_CAPS[3]
    rest = (set(src["survival"]) | set(src["feixueba_threads"])) - set(giants)
    return sorted(rest), TIER_CAPS[2]


def load_state(held: Held, tids: list[int]) -> State:
    st = State(tids)
    wanted = set(tids)
    st.totals = dict.fromkeys(tids)
    for (tid, pn), where in sorted(held.pages.items()):
        if tid not in wanted:
            continue
        page = parse_pb_file(where)
        if page is None:
            st.gone.add(tid)
            continue
        if pn == 1:
            st.totals[tid] = max(page.page.total_page, 1)
        st.floors.update((tid, p.pid) for p in page.posts if p.sub_posts)
    for (tid, pid, pn), where in held.floors.items():
        if tid in wanted:
            st.comments[(tid, pid)][pn] = floor_more(Path(where).read_bytes(), pn)
    return st


def floor_more(body: bytes, pn: int) -> bool | None:
    """Whether comment page pn is followed by another; None for a floor that is gone."""
    try:
        got = app_api.parse_floor(body)
    except app_api.ApiError as exc:
        if exc.code not in app_api.GONE_CODES:
            raise
        return None
    return has_next_comment_page(pn, got.page.total_page, len(got.comments), COMMENT_PAGE)


def tier_runs(data: Path, tier: int) -> list[RawRun]:
    base = data / "raw" / PLATFORM / f"crawlall_t{tier}"
    root = data / "raw"
    return [RawRun(root, p) for p in sorted(base.iterdir()) if p.is_dir()] if base.is_dir() else []


def used(data: Path, tier: int) -> int:
    return sum(len(r) for r in tier_runs(data, tier))


def counts(held: Held, st: State) -> dict[str, int]:
    wanted = set(st.tids)
    pending = [f for f in st.floors if f[0] not in st.gone and next_comment_page(st.comments[f])]
    return {
        "threads": len(st.tids),
        "gone": len(st.gone),
        "page1_missing": sum(t is None for t in st.totals.values()),
        "pages_total": sum(t or 0 for tid, t in st.totals.items() if tid not in st.gone),
        "pages_held": sum(1 for tid, _ in held.pages if tid in wanted),
        "pages_missing": sum(1 for _ in missing_pages(st.totals, set(held.pages), st.gone)),
        "floors_with_comments": len(st.floors),
        "comment_pages_held": sum(1 for tid, _, _ in held.floors if tid in wanted),
        "floors_pending": len(pending),
    }


def cmd_plan(data: Path, tier: int) -> int:
    tids, cap = tier_tids(data, tier)
    held, absent, refused = have_index(data)
    st = load_state(held, tids)
    c = counts(held, st)
    print(f"tier {tier}: cap {cap}, used {used(data, tier)}")
    for k, v in c.items():
        print(f"  {k}: {v}")
    if tier == 3:
        print("  giants: " + ", ".join(f"{t} ({st.totals[t]} pages)" for t in tids))
    print(f"  manifest files absent on disk: {absent}")
    print(f"  stored refusals (not held, fetched again): {refused}")
    return 1 if absent else 0


def stop(run: RawRun, exc: Exception) -> int:
    record = {"at": datetime.now(UTC).isoformat(), "error": f"{type(exc).__name__}: {exc}"}
    with (run.path / "refused.jsonl").open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(record) + "\n")
    print(f"STOP {type(exc).__name__}: {exc}", flush=True)
    return EXIT_REFUSED


def cmd_run(data: Path, tier: int, cap: int) -> int:
    """One chunk: runs until `cap` requests are used, opening a new run after each retry."""
    failed: tuple[str, int] | None = None  # the request that failed last, and how often
    spent = 0
    while True:
        result = run_once(data, tier, cap - spent)
        if not isinstance(result, Retry):
            return result
        spent += result.requests
        failures = failed[1] + 1 if failed and failed[0] == result.name else 1
        failed = (result.name, failures)
        wait = retry_wait(result.code, failures)
        if wait is None:
            print(f"STOP: {result.name} failed {failures} times in a row, retries used up")
            return EXIT_REFUSED
        if spent >= cap:
            print(f"chunk cap reached after a retried errorno {result.code} on {result.name}")
            return 0
        print(f"RETRY {failures} of {result.name} (errorno {result.code}) in {wait} s", flush=True)
        time.sleep(wait)


def close(run: RawRun) -> None:
    run.finish({"requests": len(run)}, datetime.now(UTC))
    digest = hashlib.sha256((run.path / MANIFEST).read_bytes()).hexdigest()
    print(f"finished run {run.id}: {len(run)} requests, manifest sha256 {digest}", flush=True)


def run_once(data: Path, tier: int, cap: int) -> int | Retry:
    tids, tier_cap = tier_tids(data, tier)
    held, absent, _ = have_index(data)
    if absent:
        print(f"stop: {absent} manifest files absent on disk")
        return 1
    st = load_state(held, tids)
    budget = min(cap, tier_cap - used(data, tier))
    print(f"tier {tier}: budget {budget} (chunk cap {cap}, tier cap {tier_cap})", flush=True)
    if budget <= 0:
        print("TIER CAP REACHED before the run")
        return EXIT_TIER_CAP
    run = RawStore(data).open_run(PLATFORM, f"crawlall_t{tier}", now=datetime.now(UTC))
    fetcher = Fetcher(RateLimiter())
    ctx = CrawlContext(run, fetcher)
    out: Counter[str] = Counter()
    have = set(held.pages)
    asking = ""  # the file name of the request in flight

    def spend(name: str) -> bool:
        """Whether one more request fits the budget."""
        nonlocal asking
        if out["requests"] >= budget:
            return False
        out["requests"] += 1
        asking = name
        if out["requests"] % 200 == 0:
            print(f"{out['requests']:6}/{budget} {dict(out)}", flush=True)
        return True

    try:
        work = deque(missing_pages(st.totals, have, st.gone))
        while work:
            tid, pn = work.popleft()
            if tid in st.gone:
                continue
            if not spend(name := f"pb_{tid}_pn{pn}.bin"):
                break
            item = ctx.post(
                app_api.PB_URL,
                content=app_api.multipart(app_api.pb_body(tid, pn, RN_PB)),
                kind="pb",
                name=name,
                headers=app_api.HEADERS,
            )
            have.add((tid, pn))
            try:
                page = app_api.parse_pb(item.body)
            except app_api.ApiError as exc:
                if exc.code not in app_api.GONE_CODES:
                    raise
                st.gone.add(tid)
                out[f"gone_thread_{exc.code}"] += 1
                continue
            out["pages"] += 1
            st.floors.update((tid, p.pid) for p in page.posts if p.sub_posts)
            if pn == 1 and st.totals.get(tid) is None:
                st.totals[tid] = max(page.page.total_page, 1)
                work = deque(missing_pages(st.totals, have, st.gone))
        for tid, pid in sorted(st.floors):
            if tid in st.gone or out["requests"] >= budget:
                continue
            seen = st.comments[(tid, pid)]
            while (cpn := next_comment_page(seen)) is not None and spend(
                name := f"floor_{tid}_{pid}_pn{cpn}.bin"
            ):
                item = ctx.post(
                    app_api.FLOOR_URL,
                    content=app_api.multipart(app_api.floor_body(tid, pid, cpn)),
                    kind="floor",
                    name=name,
                    headers=app_api.HEADERS,
                )
                seen[cpn] = floor_more(item.body, cpn)
                out["comment_pages" if seen[cpn] is not None else "gone_floor"] += 1
    except app_api.ApiError as exc:
        print(f"run {run.id}: {dict(out)}")
        if retry_wait(exc.code, 1) is None:
            return stop(run, exc)
        record = {"at": datetime.now(UTC).isoformat(), "file": asking, "error": str(exc)}
        with (run.path / "retried.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(record) + "\n")
        close(run)
        return Retry(asking, exc.code, out["requests"])
    except (FetchError, NotFound, ParseError) as exc:
        print(f"run {run.id}: {dict(out)}")
        return stop(run, exc)
    finally:
        fetcher.close()
    print(f"run {run.id}: {ctx.counts} {dict(out)}")
    left = counts(Held(dict.fromkeys(have, ""), held.floors), st)
    done = not left["pages_missing"] and not left["floors_pending"]
    print(
        "TIER DONE"
        if done
        else f"left: {left['pages_missing']} pages, "
        f"{left['floors_pending']} floors with comments pending (not counting new floor pages)"
    )
    if not done and used(data, tier) >= tier_cap:
        print("TIER CAP REACHED with work left")
        return EXIT_TIER_CAP
    return 0


def cmd_finish(data: Path, tier: int) -> int:
    runs = [r for r in tier_runs(data, tier) if not r.finished]
    if not runs:
        print(f"tier {tier}: no unfinished run")
        return 1
    close(runs[-1])
    return 0


def cmd_summary(data: Path) -> int:
    lines: list[str] = []
    for tier in (1, 2, 3):
        runs = tier_runs(data, tier)
        if not runs:
            continue
        refused, retried = (
            sum(
                len((r.path / log).read_text(encoding="utf-8").splitlines())
                for r in runs
                if (r.path / log).is_file()
            )
            for log in ("refused.jsonl", "retried.jsonl")
        )
        lines.append(
            f"tier {tier}: {len(runs)} runs, {used(data, tier)} requests, "
            f"{refused} refusals, {retried} retried"
        )
        for r in runs[-3:]:
            state = "finished" if (r.path / FINISHED).exists() else "open"
            lines.append(f"  run {r.id}: {len(r)} requests, {state}")
    try:
        t1 = tier1(data)
    except (ValueError, RunNotFound) as exc:
        t1 = None
        lines.append(f"tier-1 queue unreadable: {exc}")
    lines.append(f"tier-1 queue: {'approved, cap ' + str(t1[0]) if t1 else 'none approved'}")
    print("\n".join(lines[:30]))
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("cmd", choices=["plan", "run", "finish", "summary"])
    p.add_argument("--tier", type=int, choices=[1, 2, 3])
    p.add_argument("--cap", type=int)
    p.add_argument("--data", type=Path, default=DEFAULT_DATA)
    a = p.parse_args()
    if a.cmd == "summary":
        return cmd_summary(a.data)
    if a.tier is None:
        p.error(f"{a.cmd} needs --tier")
    if a.cmd == "plan":
        return cmd_plan(a.data, a.tier)
    if a.cmd == "finish":
        return cmd_finish(a.data, a.tier)
    if a.cap is None or a.cap <= 0:
        p.error("run needs --cap K > 0")
    return cmd_run(a.data, a.tier, a.cap)


if __name__ == "__main__":
    sys.exit(main())
