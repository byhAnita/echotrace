"""Batch C step 1: fetch the Wayback snapshots of each forum's list page.

Input: the CDX answers saved by the Batch B recon run (no CDX request is repeated).
Output: one raw run under data/raw/wayback/list_pages/, one file per snapshot.
Budget: 110 requests (the plan says about 100); a refusal or error stops the run.

Run from backend/:
    uv run python -I ../scripts/phase0/wayback_frame.py plan
    uv run python -I ../scripts/phase0/wayback_frame.py fetch
    uv run python -I ../scripts/phase0/wayback_frame.py finish
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from echotrace.fetch.context import CrawlContext
from echotrace.fetch.http import Fetcher, FetchError, NotFound
from echotrace.fetch.limiter import RateLimiter
from echotrace.fetch.store import MANIFEST, RawRun, RawStore
from echotrace.sources.wayback import Snapshot, snapshots

DATA = Path(__file__).resolve().parents[2] / "data"
RECON = DATA / "raw" / "spike" / "recon" / "20261210T021257Z"
PLATFORM, KEY = "wayback", "list_pages"
BUDGET = 110
# forum key -> the saved CDX prefix answers for its list URL (GBK and UTF-8 forms)
CDX = {
    "xufei": ["cdx_pfx_xufei_gbk.json", "cdx_pfx_xufei_utf8.json"],
    "lina": ["cdx_pfx_lina_gbk.json"],
    "chaonv": ["cdx_pfx_chaonv_gbk.json"],
}


def planned() -> list[tuple[str, Snapshot]]:
    out = []
    for forum, files in CDX.items():
        snaps: dict[str, Snapshot] = {}
        for f in files:
            for s in snapshots((RECON / f).read_bytes()):
                snaps.setdefault(s.timestamp, s)
        out += [(forum, s) for s in sorted(snaps.values())]
    return out


def open_run() -> RawRun:
    return RawStore(DATA).open_run(PLATFORM, KEY, now=datetime.now(UTC))


def cmd_plan() -> int:
    plan = planned()
    by: dict[tuple[str, int], int] = {}
    for forum, s in plan:
        by[(forum, s.year)] = by.get((forum, s.year), 0) + 1
    for (forum, year), n in sorted(by.items()):
        print(f"{forum:7} {year} {n}")
    print(f"total {len(plan)} snapshots (budget {BUDGET})")
    return 0 if len(plan) <= BUDGET else 1


def cmd_fetch() -> int:
    plan = planned()
    if len(plan) > BUDGET:
        print(f"stop: {len(plan)} snapshots exceed the budget of {BUDGET}")
        return 1
    run = open_run()
    fetcher = Fetcher(RateLimiter())
    ctx = CrawlContext(run, fetcher)
    try:
        for i, (forum, s) in enumerate(plan, 1):
            name = f"{forum}_{s.timestamp}.html"
            try:
                item = ctx.get(s.raw_url, kind="list_snapshot", name=name)
            except NotFound as exc:
                print(f"{i:3}/{len(plan)} {name} not found ({exc.status})")
                continue
            print(f"{i:3}/{len(plan)} {name} {len(item.body)} bytes")
    except FetchError as exc:
        record = {"at": datetime.now(UTC).isoformat(), "error": str(exc)}
        with (run.path / "refused.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(record) + "\n")
        print(f"STOP {exc}")
        return 3
    finally:
        fetcher.close()
    print(f"run {run.id}: {ctx.counts}")
    return 0


def cmd_finish() -> int:
    run = open_run()
    run.finish({"requests": len(run)}, datetime.now(UTC))
    digest = hashlib.sha256((run.path / MANIFEST).read_bytes()).hexdigest()
    print(f"finished run {run.id}: {len(run)} requests, manifest sha256 {digest}")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("cmd", choices=["plan", "fetch", "finish"])
    a = p.parse_args()
    return {"plan": cmd_plan, "fetch": cmd_fetch, "finish": cmd_finish}[a.cmd]()


if __name__ == "__main__":
    sys.exit(main())
