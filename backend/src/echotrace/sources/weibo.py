"""Weibo post comments through weibo.com's own JSON endpoint.

Design-draft 10.1; decision D4 in docs/SOURCES.md.

The endpoint is the one the weibo.com page itself calls when a post is opened:
ajax/statuses/buildComments. One call returns up to `count` comments and a `max_id`
cursor for the next page; max_id 0 means the end. With fetch_level=0 it lists the
post's top-level comments (each with a few inline replies), with fetch_level=1 and
a comment id it lists the replies under that comment.

It needs a logged-in cookie. Yuhan decided on 2026-12-11 to lend one from an account
she does not use (docs/leads.md); the cookie is sent as a request header, never
stored, logged or put in a replay key. Our own user agent is sent, as everywhere.
Field names were read from a response Yuhan saved from her browser (2026-12-11).
"""

from __future__ import annotations

import base64
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta, timezone
from urllib.parse import parse_qs, urlencode, urlsplit

from echotrace.fetch.context import CrawlContext
from echotrace.sources.base import ParseError, RawItem, Refused

HOST = "weibo.com"
BUILD_COMMENTS = f"https://{HOST}/ajax/statuses/buildComments"
FLOW_HOT, FLOW_TIME = 0, 1  # the page's two sort tabs: by heat, by time
PAGE_COUNT = 20  # what the page asks for after its first call
CREATED_AT_FORMAT = "%a %b %d %H:%M:%S %z %Y"  # e.g. "Mon Jun 15 10:26:24 +0800 2020"

ID_EPOCH_OFFSET = 515483463  # seconds; unix time = (id >> 22) + this (see id_time)
BEIJING = timezone(timedelta(hours=8))

_BASE62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def mid_to_id(mid: str) -> int:
    """The numeric post id behind a post URL's base62 code (weibo.com/<uid>/<mid>).
    Read from the right, each group of 4 characters is one base62 number, which is
    7 decimal digits of the id (zero-padded, except the leftmost group)."""
    if not mid or any(ch not in _BASE62 for ch in mid):
        raise ValueError(f"{mid!r} is not a Weibo post code")
    digits: list[str] = []
    end = len(mid)
    while end > 0:
        start = max(0, end - 4)
        value = 0
        for ch in mid[start:end]:
            value = value * 62 + _BASE62.index(ch)
        digits.insert(0, str(value) if start == 0 else f"{value:07d}")
        end = start
    return int("".join(digits))


def id_time(numeric_id: int) -> datetime:
    """When a post or comment was created, read from its numeric id alone (Beijing time).
    The id's bits above the lowest 22 count seconds from an epoch. Checked on 2026-12-13
    against 4,533 posts and comments in our HARs: always within 2 s of `created_at`."""
    if numeric_id < 1 << 22:
        raise ValueError(f"{numeric_id} is too small to be a Weibo id")
    seconds = (numeric_id >> 22) + ID_EPOCH_OFFSET
    return datetime.fromtimestamp(seconds, UTC).astimezone(BEIJING)


@dataclass(frozen=True)
class PostRef:
    uid: int
    post_id: int


def parse_post_url(url: str) -> PostRef:
    """https://weibo.com/<uid>/<code>[?...] -> uid and numeric post id."""
    parts = urlsplit(url)
    if parts.hostname not in (HOST, f"www.{HOST}"):
        raise ValueError(f"{url!r} is not a weibo.com post URL")
    segments = [s for s in parts.path.split("/") if s]
    if len(segments) != 2 or not segments[0].isdigit():
        raise ValueError(f"{url!r} is not a weibo.com/<uid>/<code> post URL")
    code = segments[1]
    post_id = int(code) if code.isdigit() else mid_to_id(code)
    return PostRef(uid=int(segments[0]), post_id=post_id)


def comments_url(ref: PostRef, *, flow: int, max_id: int) -> str:
    """One page of a post's top-level comments; max_id 0 asks for the first page."""
    if flow not in (FLOW_HOT, FLOW_TIME):
        raise ValueError(f"flow must be {FLOW_HOT} or {FLOW_TIME}")
    params: dict[str, int | str] = {
        "flow": flow,
        "is_reload": 1,
        "id": ref.post_id,
        "is_show_bulletin": 2,
        "is_mix": 0,
    }
    if max_id:
        params["max_id"] = max_id
    params |= {"count": PAGE_COUNT, "uid": ref.uid, "fetch_level": 0, "locale": "zh-CN"}
    return f"{BUILD_COMMENTS}?{urlencode(params)}"


def replies_url(ref: PostRef, comment_id: int, *, max_id: int) -> str:
    """One page of the replies under one top-level comment."""
    params: dict[str, int | str] = {
        "flow": FLOW_HOT,
        "is_reload": 1,
        "id": comment_id,
        "is_show_bulletin": 2,
        "is_mix": 1,
        "fetch_level": 1,
        "max_id": max_id,
        "count": PAGE_COUNT,
        "uid": ref.uid,
        "locale": "zh-CN",
    }
    return f"{BUILD_COMMENTS}?{urlencode(params)}"


@dataclass(frozen=True)
class Comment:
    id: int
    root_id: int  # the top-level comment this belongs to; its own id if top-level
    created_at: datetime
    text_raw: str
    user_id: int
    like_counts: int
    reply_total: int  # replies under it as the server counts them; 0 for a reply
    more_replies: bool  # the server holds replies beyond the inline ones
    region: str | None  # "source", the poster's IP region; Weibo shows it since 2022
    inline: tuple[Comment, ...]  # the replies shown under it on the page


@dataclass(frozen=True)
class Page:
    comments: tuple[Comment, ...]
    max_id: int  # cursor for the next page; 0 when this is the last
    total_number: int | None


def parse_page(item: RawItem) -> Page:
    """A buildComments response. Anything but JSON with ok == 1 is a refusal
    (a login page, a bot check, an expired cookie): the crawl must stop."""
    host = urlsplit(item.url).hostname
    if host != HOST:
        raise ParseError(f"{item.url}: not a {HOST} response")
    try:
        data = json.loads(item.body)
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise Refused(f"{item.url}: not JSON (login page or bot check?)") from None
    if not isinstance(data, dict) or data.get("ok") != 1:
        ok = data.get("ok") if isinstance(data, dict) else None
        raise Refused(f"{item.url}: ok={ok!r}, not 1")
    rows = data.get("data")
    if not isinstance(rows, list):
        raise ParseError(f"{item.url}: no comment list")
    try:
        comments = tuple(_comment(row) for row in rows)
        max_id = int(data.get("max_id") or 0)
    except (KeyError, TypeError, ValueError) as exc:
        raise ParseError(f"{item.url}: unexpected comment shape ({exc!r})") from None
    total = data.get("total_number")
    return Page(comments, max_id, int(total) if isinstance(total, int) else None)


def _comment(row: Mapping[str, object]) -> Comment:
    user = row["user"]
    if not isinstance(user, Mapping):
        raise TypeError("user is not an object")
    kids = row.get("comments") or []
    if not isinstance(kids, list):
        raise TypeError("comments is not a list")
    region = row.get("source")
    return Comment(
        id=int(str(row["id"])),
        root_id=int(str(row.get("rootid") or row["id"])),
        created_at=datetime.strptime(str(row["created_at"]), CREATED_AT_FORMAT),
        text_raw=str(row["text_raw"]),
        user_id=int(str(user["id"])),
        like_counts=int(str(row.get("like_counts") or 0)),
        reply_total=int(str(row.get("total_number") or 0)),
        more_replies=bool(row.get("max_id")),
        region=str(region) if region else None,
        inline=tuple(_comment(kid) for kid in kids),
    )


def request_headers(cookie: str, ref: PostRef) -> dict[str, str]:
    """What the post page's own script sends with buildComments, besides its user agent.
    Without these the endpoint answered 403 with the same cookie (2026-12-11, docs/SOURCES.md);
    the XSRF token is the cookie's own XSRF-TOKEN value."""
    headers = {
        "Cookie": cookie,
        "Accept": "application/json, text/plain, */*",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": f"https://{HOST}/{ref.uid}/{ref.post_id}",
    }
    for part in cookie.split(";"):
        name, _, value = part.strip().partition("=")
        if name == "XSRF-TOKEN" and value:
            headers["X-XSRF-TOKEN"] = value
    return headers


class OverBudget(RuntimeError):
    """The run reached its request cap before the post was complete."""


@dataclass
class PostCrawl:
    pages: int = 0
    reply_pages: int = 0
    comments: int = 0  # top-level comments read
    replies: int = 0  # replies read through reply pages
    capped_threads: int = 0  # comments whose replies hit max_reply_pages
    complete: bool = False  # the top-level cursor reached 0


def crawl_post(
    ctx: CrawlContext,
    ref: PostRef,
    *,
    cookie: str,
    flow: int,
    max_pages: int,
    max_reply_pages: int,
    budget: int,
) -> PostCrawl:
    """Every page of a post's top-level comments, and the reply pages of each comment
    that has more replies than it shows inline, within the caps. `budget` caps the
    requests this run fetches (replays are free). Raises Refused, ParseError,
    FetchError or OverBudget; the saved responses stay and a rerun resumes."""
    headers = request_headers(cookie, ref)
    result = PostCrawl()

    def fetch(url: str, kind: str, name: str) -> Page:
        if url not in ctx.run and ctx.counts["fetched"] >= budget:
            raise OverBudget(f"request budget {budget} reached")
        return parse_page(ctx.get(url, kind=kind, name=name, headers=headers))

    max_id = 0
    seen: set[int] = set()
    for n in range(1, max_pages + 1):
        page = fetch(
            comments_url(ref, flow=flow, max_id=max_id), "comments", f"c-f{flow}-p{n:04d}.json"
        )
        result.pages += 1
        result.comments += len(page.comments)
        for c in page.comments:
            if c.more_replies:
                _crawl_replies(fetch, ref, c.id, max_reply_pages, result)
        if page.max_id == 0:
            result.complete = True
            break
        if page.max_id in seen:
            raise ParseError(f"post {ref.post_id}: cursor {page.max_id} repeats")
        seen.add(page.max_id)
        max_id = page.max_id
    return result


def _crawl_replies(
    fetch: Callable[[str, str, str], Page],
    ref: PostRef,
    comment_id: int,
    max_pages: int,
    result: PostCrawl,
) -> None:
    max_id = 0
    seen: set[int] = set()
    for n in range(1, max_pages + 1):
        url = replies_url(ref, comment_id, max_id=max_id)
        page = fetch(url, "replies", f"r-{comment_id}-p{n:03d}.json")
        result.reply_pages += 1
        result.replies += len(page.comments)
        if page.max_id == 0:
            return
        if page.max_id in seen:
            raise ParseError(f"comment {comment_id}: cursor {page.max_id} repeats")
        seen.add(page.max_id)
        max_id = page.max_id
    result.capped_threads += 1


# --- Responses Yuhan saves from her browser (option A, 2026-12-11) ---------------

_SECRET_HEADERS = frozenset({"cookie", "set-cookie", "authorization"})


class UnsanitizedHar(ValueError):
    """The HAR still holds a cookie: it must not be read, copied or kept."""


@dataclass(frozen=True)
class HarImport:
    items: tuple[RawItem, ...]  # buildComments responses, in the order the browser made them
    skipped: int  # buildComments entries that were not a 200 with a body


def har_items(har: object, source: str) -> HarImport:
    """The buildComments responses in a HAR file exported from the browser's DevTools.

    Only a sanitized export is accepted ("Export HAR (sanitized)" leaves cookies out):
    any cookie anywhere in the file raises UnsanitizedHar before anything is read.
    `source` is the HAR's path relative to data/raw/; each item points into it.
    Kind is "comments" for top-level pages (fetch_level 0), "replies" otherwise,
    as in a crawl run, so the same parser and summary apply.
    """
    if not isinstance(har, Mapping):
        raise ParseError(f"{source}: not a HAR object")
    log = har.get("log")
    entries = log.get("entries") if isinstance(log, Mapping) else None
    if not isinstance(entries, list):
        raise ParseError(f"{source}: no log.entries")
    for n, entry in enumerate(entries):
        for side in ("request", "response"):
            part = entry.get(side) if isinstance(entry, Mapping) else None
            if not isinstance(part, Mapping):
                raise ParseError(f"{source}: entry {n} has no {side}")
            headers = part.get("headers") or []
            names = {str(h.get("name", "")).lower() for h in headers if isinstance(h, Mapping)}
            if names & _SECRET_HEADERS or part.get("cookies"):
                raise UnsanitizedHar(
                    f"{source}: entry {n} carries a cookie; "
                    "export again with 'Export HAR (sanitized)'"
                )
    items: list[RawItem] = []
    skipped = 0
    for n, entry in enumerate(entries):
        url = str(entry["request"].get("url", ""))
        parts = urlsplit(url)
        if f"{parts.scheme}://{parts.hostname}{parts.path}" != BUILD_COMMENTS:
            continue
        response = entry["response"]
        content = response.get("content") or {}
        text = content.get("text")
        if response.get("status") != 200 or not isinstance(text, str):
            skipped += 1
            continue
        body = base64.b64decode(text) if content.get("encoding") == "base64" else text.encode()
        level = parse_qs(parts.query).get("fetch_level", ["0"])[0]
        items.append(
            RawItem(
                url=url,
                kind="comments" if level == "0" else "replies",
                body=body,
                content_type=content.get("mimeType"),
                fetched_at=datetime.fromisoformat(str(entry["startedDateTime"])),
                raw_path=f"{source}#entry{n}",
            )
        )
    return HarImport(tuple(items), skipped)
