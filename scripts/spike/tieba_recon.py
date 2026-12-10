"""Throwaway spike (phase0-plan Batch B): what does anonymous access return?

One request per call, through the real fetch layer (3 s floor, no cookies,
own user agent, retries) into one raw run under data/raw/spike/recon/.
URLs are chosen by hand between calls, so the budget (about 30 requests)
is spent where the previous answer points. Findings go to docs/SOURCES.md.

Run from backend/ so the echotrace package is importable:

    uv run python -I ../scripts/spike/tieba_recon.py get KIND NAME URL
    uv run python -I ../scripts/spike/tieba_recon.py batch FILE   # KIND NAME URL per line
    uv run python -I ../scripts/spike/tieba_recon.py status
    uv run python -I ../scripts/spike/tieba_recon.py finish

URLs are given percent-encoded, so this file stays ASCII.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

from echotrace.fetch.context import CrawlContext
from echotrace.fetch.http import Fetcher, FetchError, NotFound
from echotrace.fetch.limiter import RateLimiter
from echotrace.fetch.store import MANIFEST, RawRun, RawStore

DATA = Path(__file__).resolve().parents[2] / "data"
PLATFORM, KEY = "spike", "recon"
BUDGET = 40  # hard stop; the plan says about 30
TITLE_RE = re.compile(rb"<title[^>]*>(.*?)</title>", re.S | re.I)
# Signals worth seeing at a glance; the bytes are untrusted and only matched, never run.
MARKERS = (
    b"wappass.baidu.com",
    b"captcha",
    b"\xe5\xae\x89\xe5\x85\xa8\xe9\xaa\x8c\xe8\xaf\x81",  # anquan yanzheng (security check)
    b"passport",
    b"login",
)


def open_run() -> RawRun:
    return RawStore(DATA).open_run(PLATFORM, KEY, now=datetime.now(UTC))


def cmd_get(requests: list[tuple[str, str, str]]) -> int:
    """Fetch (kind, name, url) in order through one fetcher, so the 3 s floor
    holds between them. Stops at the first refusal."""
    run = open_run()
    fetcher = Fetcher(RateLimiter())
    ctx = CrawlContext(run, fetcher)
    try:
        for kind, name, url in requests:
            if len(run) >= BUDGET:
                print(f"stop: budget of {BUDGET} requests used in run {run.id}")
                return 2
            code = _get_one(ctx, run, kind, name, url)
            if code == 3:
                return 3
    finally:
        fetcher.close()
    return 0


def _get_one(ctx: CrawlContext, run: RawRun, kind: str, name: str, url: str) -> int:
    try:
        item = ctx.get(url, kind=kind, name=name)
    except NotFound as exc:
        print(f"NOT FOUND {exc}")
        return 1
    except FetchError as exc:
        # The manifest records responses only; a refusal is logged next to it.
        record = {"url": url, "at": datetime.now(UTC).isoformat(), "error": str(exc)}
        with (run.path / "refused.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(record) + "\n")
        print(f"STOP {exc}")
        return 3
    final = _final_url(run, url)
    body = item.body
    title = TITLE_RE.search(body)
    print(f"--- {name}  (run {run.id}, {len(run)} requests)")
    print(f"url      {url}")
    if final != url:
        print(f"final    {final}  (host {urlsplit(final).hostname})")
    print(f"type     {item.content_type}")
    print(f"bytes    {len(body)}  sha256 {hashlib.sha256(body).hexdigest()[:16]}")
    if title:
        text = title.group(1).decode(_charset(item.content_type), "replace").strip()
        print(f"title    {text[:120]}")
    hits = [m.decode("utf-8") for m in MARKERS if m in body]
    print(f"markers  {hits or '-'}")
    return 0


def _charset(content_type: str | None) -> str:
    m = re.search(r"charset=([\w-]+)", content_type or "", re.I)
    return m.group(1) if m else "utf-8"


def _final_url(run: RawRun, url: str) -> str:
    for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        if d["url"] == url:
            return str(d["final_url"])
    return url


def cmd_status() -> int:
    run = open_run()
    print(f"run {run.id}: {len(run)} requests, finished={run.finished}")
    return 0


def cmd_finish() -> int:
    run = open_run()
    run.finish({"requests": len(run)}, datetime.now(UTC))
    digest = hashlib.sha256((run.path / MANIFEST).read_bytes()).hexdigest()
    print(f"finished run {run.id}: {len(run)} requests, manifest sha256 {digest}")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("get")
    g.add_argument("kind")
    g.add_argument("name")
    g.add_argument("url")
    b = sub.add_parser("batch", help="one request per line: KIND NAME URL")
    b.add_argument("file", type=Path)
    sub.add_parser("status")
    sub.add_parser("finish")
    a = p.parse_args()
    if a.cmd == "get":
        return cmd_get([(a.kind, a.name, a.url)])
    if a.cmd == "batch":
        lines = a.file.read_text(encoding="utf-8").splitlines()
        reqs = [tuple(ln.split()) for ln in lines if ln.strip() and not ln.startswith("#")]
        return cmd_get([(r[0], r[1], r[2]) for r in reqs])
    if a.cmd == "status":
        return cmd_status()
    return cmd_finish()


if __name__ == "__main__":
    sys.exit(main())
