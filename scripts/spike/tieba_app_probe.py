"""Tieba app API probe (decision D1 in docs/SOURCES.md): at most 5 requests.

Asks the app API that aiotieba uses (tiebac.baidu.com, protobuf over POST) for a
forum's thread list and a thread's posts, anonymously, under our own user agent,
through the polite Fetcher (3 s floor, no cookies, stop at the first refusal).
Answers one question: are dated 2006-2012 threads reachable this way?

The request declares the Android client type (_client_type=2), as aiotieba does;
that is recorded in design-draft 10.1. No login, sign, device id or cookie is sent.

Field numbers come from aiotieba 4.9.0's generated descriptors (Unlicense), read
as data. Requests are hand-encoded (a few varint and string fields); responses are
decoded by wire type and field number only, like `protoc --decode_raw`.

Run from backend/:
    uv run python -I ../scripts/spike/tieba_app_probe.py frs FORUM PN [--rn N]
    uv run python -I ../scripts/spike/tieba_app_probe.py pb TID [--pn N]
    uv run python -I ../scripts/spike/tieba_app_probe.py show NAME
    uv run python -I ../scripts/spike/tieba_app_probe.py finish
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from echotrace.fetch.context import CrawlContext
from echotrace.fetch.http import Fetcher, FetchError, NotFound
from echotrace.fetch.limiter import RateLimiter
from echotrace.fetch.store import MANIFEST, RawRun, RawStore

DATA = Path(__file__).resolve().parents[2] / "data"
PLATFORM, KEY = "spike", "app_probe"
BUDGET = 5  # D1: at most 5 requests, stop at the first refusal
HOST = "tiebac.baidu.com"
FRS_URL = f"http://{HOST}/c/f/frs/page?cmd=301001"
PB_URL = f"http://{HOST}/c/f/pb/page?cmd=302001"
CLIENT_TYPE, CLIENT_VERSION = 2, "12.64.1.1"  # aiotieba LEGACY_VERSION, used for these two calls
SORT_CREATE = 1  # aiotieba ThreadSortType.CREATE: newest created first
BOUNDARY = "-*endfield-"

# --- protobuf wire format (https://protobuf.dev/programming-guides/encoding/) ---


def _varint(n: int) -> bytes:
    if n < 0:
        n += 1 << 64
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def f_int(field: int, value: int) -> bytes:
    return _varint(field << 3) + _varint(value)


def f_bytes(field: int, value: bytes) -> bytes:
    return _varint(field << 3 | 2) + _varint(len(value)) + value


Fields = dict[int, list[object]]


def decode(buf: bytes) -> Fields:
    """One message level: field number -> values (int for varint/fixed, bytes for
    length-delimited). Raises ValueError if buf is not a well-formed message."""
    out: Fields = defaultdict(list)
    i = 0
    while i < len(buf):
        key, i = _read_varint(buf, i)
        field, wire = key >> 3, key & 7
        if field == 0:
            raise ValueError("field 0")
        if wire == 0:
            v, i = _read_varint(buf, i)
            out[field].append(v)
        elif wire == 1:
            out[field].append(int.from_bytes(buf[i : i + 8], "little"))
            i += 8
        elif wire == 2:
            n, i = _read_varint(buf, i)
            if i + n > len(buf):
                raise ValueError("length past end")
            out[field].append(buf[i : i + n])
            i += n
        elif wire == 5:
            out[field].append(int.from_bytes(buf[i : i + 4], "little"))
            i += 4
        else:
            raise ValueError(f"wire type {wire}")
    if i != len(buf):
        raise ValueError("trailing bytes")
    return out


def _read_varint(buf: bytes, i: int) -> tuple[int, int]:
    shift = n = 0
    while True:
        if i >= len(buf):
            raise ValueError("varint past end")
        b = buf[i]
        i += 1
        n |= (b & 0x7F) << shift
        if not b & 0x80:
            return n, i
        shift += 7


def sub(msg: Fields, field: int) -> Fields:
    vals = msg.get(field) or [b""]
    v = vals[0]
    return decode(v) if isinstance(v, bytes) else defaultdict(list)


def num(msg: Fields, field: int) -> int | None:
    vals = msg.get(field)
    return vals[0] if vals and isinstance(vals[0], int) else None


def text(msg: Fields, field: int) -> str:
    vals = msg.get(field)
    return vals[0].decode("utf-8", "replace") if vals and isinstance(vals[0], bytes) else ""


def when(ts: int | None) -> str:
    return "-" if not ts else datetime.fromtimestamp(ts, UTC).strftime("%Y-%m-%d %H:%M")


# --- requests ---


def common() -> bytes:
    return f_int(1, CLIENT_TYPE) + f_bytes(2, CLIENT_VERSION.encode())


def frs_body(forum: str, pn: int, rn: int) -> bytes:
    # FrsPageReqIdl.data: 1 kw, 2 rn, 3 rn_need, 4 is_good, 15 pn, 39 common, 47 sort_type.
    # Canonical form (field order, zero fields left out), so the bytes equal what
    # protobuf's serializer gives for the same message.
    data = (
        f_bytes(1, forum.encode("utf-8"))
        + f_int(2, rn)
        + f_int(3, rn + 5)
        + (f_int(15, pn) if pn != 1 else b"")  # the app sends page 1 as pn 0
        + f_bytes(39, common())
        + f_int(47, SORT_CREATE)
    )
    return f_bytes(1, data)


def pb_body(tid: int, pn: int, rn: int) -> bytes:
    # PbPageReqIdl.data: 4 kz (tid), 5 lz, 6 r (sort), 13 rn, 18 pn, 25 common; canonical
    # form as above (lz and r are 0: all floors, oldest first).
    data = f_int(4, tid) + f_int(13, rn) + f_int(18, pn) + f_bytes(25, common())
    return f_bytes(1, data)


def multipart(proto: bytes) -> bytes:
    # The app's form: one part named "data", filename "file", no part content type.
    return (
        (
            f'--{BOUNDARY}\r\nContent-Disposition: form-data; name="data"; filename="file"\r\n\r\n'
        ).encode()
        + proto
        + f"\r\n--{BOUNDARY}--\r\n".encode()
    )


HEADERS = {
    "Content-Type": f"multipart/form-data; boundary={BOUNDARY}",
    "x_bd_data_type": "protobuf",
}

# --- summaries (field numbers: FrsPageResIdl, PbPageResIdl, ThreadInfo, Post, Page) ---


def show_error(res: Fields) -> bool:
    err = sub(res, 1)
    code = num(err, 1)
    if code:
        print(f"error    {code} {text(err, 2)}")
        return True
    return False


def show_frs(body: bytes) -> None:
    res = decode(body)
    if show_error(res):
        return
    data = sub(res, 2)
    forum, page = sub(data, 2), sub(data, 4)
    print(f"forum    id {num(forum, 1)} name {text(forum, 2)}")
    print(f"counts   threads {num(forum, 10)} posts {num(forum, 11)} members {num(forum, 9)}")
    print(
        f"page     size {num(page, 1)} current {num(page, 3)} total_count {num(page, 4)}"
        f" total_page {num(page, 5)} has_more {num(page, 6)}"
    )
    threads = [decode(t) for t in data.get(7, []) if isinstance(t, bytes)]
    print(f"threads  {len(threads)}")
    for t in threads:
        top = " top" if num(t, 9) else ""
        print(
            f"  tid {num(t, 1)}  created {when(num(t, 45))}  last {when(num(t, 7))}"
            f"  replies {num(t, 4)}{top}  {text(t, 3)[:40]}"
        )


def show_pb(body: bytes) -> None:
    res = decode(body)
    if show_error(res):
        return
    data = sub(res, 2)
    thread, page = sub(data, 8), sub(data, 3)
    print(f"thread   tid {num(thread, 1)} created {when(num(thread, 45))}  {text(thread, 3)[:60]}")
    print(f"page     current {num(page, 3)} total_page {num(page, 5)} has_more {num(page, 6)}")
    posts = [decode(p) for p in data.get(6, []) if isinstance(p, bytes)]
    print(f"posts    {len(posts)}")
    for p in posts:
        print(f"  floor {num(p, 3)}  time {when(num(p, 4))}  sub_posts {num(p, 13)}")


# --- run ---


def open_run() -> RawRun:
    return RawStore(DATA).open_run(PLATFORM, KEY, now=datetime.now(UTC))


def fetch(kind: str, name: str, url: str, proto: bytes) -> int:
    run = open_run()
    if len(run) >= BUDGET:
        print(f"stop: budget of {BUDGET} requests used in run {run.id}")
        return 2
    fetcher = Fetcher(RateLimiter())
    try:
        item = CrawlContext(run, fetcher).post(
            url, content=multipart(proto), kind=kind, name=name, headers=HEADERS
        )
    except (FetchError, NotFound) as exc:
        record = {"url": url, "name": name, "at": datetime.now(UTC).isoformat(), "error": str(exc)}
        with (run.path / "refused.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(record) + "\n")
        print(f"STOP {exc}")
        return 3
    finally:
        fetcher.close()
    print(f"--- {name}  (run {run.id}, {len(run)} of {BUDGET} requests)")
    print(f"type     {item.content_type}")
    print(f"bytes    {len(item.body)}  sha256 {hashlib.sha256(item.body).hexdigest()[:16]}")
    summarise(kind, item.body)
    return 0


def summarise(kind: str, body: bytes) -> None:
    try:
        (show_frs if kind == "frs" else show_pb)(body)
    except ValueError as exc:
        print(f"not protobuf ({exc}); first bytes {body[:80]!r}")


def cmd_show(name: str) -> int:
    run = open_run()
    for line in (run.path / MANIFEST).read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        if d.get("file") == name:
            summarise(d["kind"], (run.path / name).read_bytes())
            return 0
    print(f"{name} is not in run {run.id}")
    return 1


def cmd_finish() -> int:
    run = open_run()
    run.finish({"requests": len(run)}, datetime.now(UTC))
    digest = hashlib.sha256((run.path / MANIFEST).read_bytes()).hexdigest()
    print(f"finished run {run.id}: {len(run)} requests, manifest sha256 {digest}")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    cmd = p.add_subparsers(dest="cmd", required=True)
    frs = cmd.add_parser("frs")
    frs.add_argument("forum")
    frs.add_argument("pn", type=int)
    frs.add_argument("--rn", type=int, default=30)
    pb = cmd.add_parser("pb")
    pb.add_argument("tid", type=int)
    pb.add_argument("--pn", type=int, default=1)
    show = cmd.add_parser("show")
    show.add_argument("name")
    cmd.add_parser("finish")
    a = p.parse_args()
    if a.cmd == "frs":
        name = f"frs_{hashlib.sha1(a.forum.encode()).hexdigest()[:8]}_pn{a.pn}_rn{a.rn}.bin"
        return fetch("frs", name, FRS_URL, frs_body(a.forum, a.pn, a.rn))
    if a.cmd == "pb":
        return fetch("pb", f"pb_{a.tid}_pn{a.pn}.bin", PB_URL, pb_body(a.tid, a.pn, 30))
    if a.cmd == "show":
        return cmd_show(a.name)
    return cmd_finish()


if __name__ == "__main__":
    sys.exit(main())
