"""Weibo buildComments: post codes, the page parser, and the crawl with its stop rules."""

from __future__ import annotations

import base64
import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from echotrace.fetch.context import CrawlContext
from echotrace.fetch.http import USER_AGENT, Fetcher
from echotrace.fetch.store import RawStore
from echotrace.sources.base import ParseError, RawItem, Refused
from echotrace.sources.weibo import (
    CREATED_AT_FORMAT,
    FLOW_TIME,
    OverBudget,
    PostRef,
    UnsanitizedHar,
    comments_url,
    crawl_post,
    har_items,
    id_time,
    mid_to_id,
    parse_page,
    parse_post_url,
    replies_url,
    request_headers,
)

FIXTURE = Path(__file__).parents[1] / "fixtures" / "weibo" / "build_comments_page.json"
REF = PostRef(uid=1232114604, post_id=4516020251243528)
COOKIE = "SUB=secret-test-cookie-value; XSRF-TOKEN=abc"
NOW = datetime(2026, 12, 11, tzinfo=UTC)


def _item(body: bytes, url: str | None = None) -> RawItem:
    return RawItem(
        url=url or comments_url(REF, flow=0, max_id=0),
        kind="comments",
        body=body,
        content_type="application/json",
        fetched_at=NOW,
        raw_path="weibo/x/y.json",
    )


# --- post codes ---


def test_mid_to_id_matches_the_pair_seen_in_the_browser() -> None:
    # weibo.com/1232114604/J6IL75duU requested buildComments?id=4516020251243528
    # (Yuhan's DevTools screenshot, 2026-12-11).
    assert mid_to_id("J6IL75duU") == 4516020251243528


def test_mid_to_id_pads_inner_groups_to_seven_digits() -> None:
    # "0001" is 1 in base62; as an inner group it must stay 7 digits wide.
    assert mid_to_id("10001") == 1 * 10**7 + 1


def test_id_time_gives_the_created_at_shown_with_the_id() -> None:
    # Post IBXegpoJc (uid 5851174514): id 4490458166053258, created_at
    # "Sun Apr 05 21:08:38 +0800 2020" in post_yuxiaomeng.har (2026-12-13).
    seen = datetime.strptime("Sun Apr 05 21:08:38 +0800 2020", CREATED_AT_FORMAT)
    got = id_time(4490458166053258)
    assert got == seen
    assert got.utcoffset() == timedelta(hours=8)


def test_id_time_refuses_a_number_that_is_not_an_id() -> None:
    with pytest.raises(ValueError):
        id_time(12345)


def test_parse_post_url_takes_code_or_number_and_ignores_the_query() -> None:
    assert parse_post_url("https://weibo.com/1232114604/J6IL75duU?ua=x") == REF
    assert parse_post_url("https://www.weibo.com/1232114604/4516020251243528") == REF
    with pytest.raises(ValueError):
        parse_post_url("https://m.weibo.cn/detail/4516020251243528")


# --- parser ---


def test_parse_page_reads_comments_inline_replies_and_cursor() -> None:
    page = parse_page(_item(FIXTURE.read_bytes()))
    assert page.max_id == 140493499659237
    assert page.total_number == 230
    first, second = page.comments
    assert first.created_at == datetime(
        2020, 6, 15, 10, 26, 24, tzinfo=timezone(timedelta(hours=8))
    )
    assert first.text_raw == "placeholder comment t0"
    assert first.user_id == 9001
    assert first.like_counts == 207
    assert first.reply_total == 6
    assert first.more_replies  # 6 replies, 1 shown inline
    assert first.region == "\u6765\u81ea\u4e0a\u6d77"
    assert [r.root_id for r in first.inline] == [first.id]
    assert first.inline[0].id != first.id
    assert not second.more_replies  # its max_id is 0: everything is inline
    assert second.region is None


@pytest.mark.parametrize(
    "body",
    [
        b"<!DOCTYPE html><html><title>Sina Visitor System</title></html>",
        json.dumps({"ok": -100, "url": "https://passport.weibo.com/"}).encode(),
        json.dumps({"ok": 0, "msg": "x"}).encode(),
        b"[]",
    ],
)
def test_parse_page_treats_anything_but_ok_1_as_a_refusal(body: bytes) -> None:
    with pytest.raises(Refused):
        parse_page(_item(body))


def test_parse_page_rejects_an_ok_page_without_comments() -> None:
    with pytest.raises(ParseError):
        parse_page(_item(json.dumps({"ok": 1}).encode()))


# --- crawl ---


def test_request_headers_carry_the_page_xhr_headers_and_the_cookie_xsrf_token() -> None:
    headers = request_headers(COOKIE, REF)
    assert headers["X-Requested-With"] == "XMLHttpRequest"
    assert headers["X-XSRF-TOKEN"] == "abc"
    assert headers["Referer"] == "https://weibo.com/1232114604/4516020251243528"
    assert "User-Agent" not in headers  # the Fetcher's own agent is sent
    assert "X-XSRF-TOKEN" not in request_headers("SUB=x", REF)


def _comment(cid: int, *, more: bool) -> dict[str, Any]:
    return {
        "created_at": "Mon Jun 15 10:26:24 +0800 2020",
        "id": cid,
        "rootid": cid,
        "text_raw": f"c{cid}",
        "user": {"id": 1},
        "like_counts": 0,
        "total_number": 5 if more else 0,
        "max_id": 77 if more else 0,
        "comments": [],
    }


def _page(rows: list[dict[str, Any]], max_id: int) -> httpx.Response:
    return httpx.Response(200, json={"ok": 1, "data": rows, "max_id": max_id, "total_number": 9})


def _server(pages: dict[tuple[str, str], httpx.Response], seen: list[httpx.Request]):  # type: ignore[no-untyped-def]
    """Answers by (id, max_id), as buildComments does."""

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        q = parse_qs(urlsplit(str(request.url)).query)
        return pages[(q["id"][0], q.get("max_id", ["0"])[0])]

    return handler


def _ctx(tmp_path: Path, make_fetcher: Callable[..., Fetcher], handler: Any) -> CrawlContext:
    run = RawStore(tmp_path).open_run("weibo", "test", now=NOW)
    return CrawlContext(run, make_fetcher(handler, 5.0), now=lambda: NOW)


def _normal_post() -> dict[tuple[str, str], httpx.Response]:
    post = str(REF.post_id)
    return {
        (post, "0"): _page([_comment(11, more=True), _comment(12, more=False)], 500),
        ("11", "0"): _page([_comment(21, more=False)], 600),
        ("11", "600"): _page([_comment(22, more=False)], 0),
        (post, "500"): _page([_comment(13, more=False)], 0),
    }


def test_crawl_post_follows_both_cursors_and_sends_cookie_and_our_agent(
    tmp_path: Path, make_fetcher: Callable[..., Fetcher]
) -> None:
    seen: list[httpx.Request] = []
    ctx = _ctx(tmp_path, make_fetcher, _server(_normal_post(), seen))
    result = crawl_post(
        ctx, REF, cookie=COOKIE, flow=FLOW_TIME, max_pages=10, max_reply_pages=10, budget=50
    )
    assert result.complete
    assert (result.pages, result.comments) == (2, 3)
    assert (result.reply_pages, result.replies, result.capped_threads) == (2, 2, 0)
    assert len(seen) == 4  # comment 12 has no more replies, so no reply call for it
    for request in seen:
        assert request.headers["Cookie"] == COOKIE
        assert request.headers["User-Agent"] == USER_AGENT
        assert request.headers["X-XSRF-TOKEN"] == "abc"
    top = [parse_qs(urlsplit(str(r.url)).query) for r in seen if r.url.params["fetch_level"] == "0"]
    assert [q["flow"] for q in top] == [["1"], ["1"]]


def test_the_cookie_is_never_written_to_the_run(
    tmp_path: Path, make_fetcher: Callable[..., Fetcher]
) -> None:
    ctx = _ctx(tmp_path, make_fetcher, _server(_normal_post(), []))
    crawl_post(ctx, REF, cookie=COOKIE, flow=0, max_pages=10, max_reply_pages=10, budget=50)
    files = [p for p in tmp_path.rglob("*") if p.is_file()]
    assert files
    for path in files:
        assert b"secret-test-cookie-value" not in path.read_bytes(), path


def test_a_resumed_crawl_replays_and_sends_nothing(
    tmp_path: Path, make_fetcher: Callable[..., Fetcher]
) -> None:
    seen: list[httpx.Request] = []
    ctx = _ctx(tmp_path, make_fetcher, _server(_normal_post(), seen))
    crawl_post(ctx, REF, cookie=COOKIE, flow=0, max_pages=10, max_reply_pages=10, budget=50)
    again = CrawlContext(ctx.run, make_fetcher(_server(_normal_post(), seen), 5.0), now=lambda: NOW)
    result = crawl_post(
        again, REF, cookie=COOKIE, flow=0, max_pages=10, max_reply_pages=10, budget=0
    )
    assert result.complete
    assert len(seen) == 4


def test_budget_stops_the_crawl(tmp_path: Path, make_fetcher: Callable[..., Fetcher]) -> None:
    seen: list[httpx.Request] = []
    ctx = _ctx(tmp_path, make_fetcher, _server(_normal_post(), seen))
    with pytest.raises(OverBudget):
        crawl_post(ctx, REF, cookie=COOKIE, flow=0, max_pages=10, max_reply_pages=10, budget=2)
    assert len(seen) == 2


def test_page_caps_leave_the_post_incomplete(
    tmp_path: Path, make_fetcher: Callable[..., Fetcher]
) -> None:
    ctx = _ctx(tmp_path, make_fetcher, _server(_normal_post(), []))
    result = crawl_post(ctx, REF, cookie=COOKIE, flow=0, max_pages=1, max_reply_pages=1, budget=50)
    assert not result.complete
    assert result.capped_threads == 1


def test_a_repeating_cursor_stops_the_crawl(
    tmp_path: Path, make_fetcher: Callable[..., Fetcher]
) -> None:
    post = str(REF.post_id)
    pages = {
        (post, "0"): _page([_comment(11, more=False)], 500),
        (post, "500"): _page([_comment(12, more=False)], 500),
    }
    ctx = _ctx(tmp_path, make_fetcher, _server(pages, []))
    with pytest.raises(ParseError, match="repeats"):
        crawl_post(ctx, REF, cookie=COOKIE, flow=0, max_pages=10, max_reply_pages=10, budget=50)


def test_a_login_redirect_stops_the_crawl(
    tmp_path: Path, make_fetcher: Callable[..., Fetcher]
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "weibo.com":
            return httpx.Response(302, headers={"Location": "https://passport.weibo.com/visitor"})
        return httpx.Response(200, text="<html>Sina Visitor System</html>")

    ctx = _ctx(tmp_path, make_fetcher, handler)
    with pytest.raises(Refused):
        crawl_post(ctx, REF, cookie=COOKIE, flow=0, max_pages=10, max_reply_pages=10, budget=50)


def test_parse_page_rejects_a_response_from_another_host() -> None:
    url = "https://m.weibo.cn/comments/hotflow?id=1"
    with pytest.raises(ParseError, match="not a weibo.com response"):
        parse_page(_item(FIXTURE.read_bytes(), url))


# --- HAR import -------------------------------------------------------------------


def _entry(url: str, body: bytes, *, b64: bool = False, status: int = 200) -> dict[str, Any]:
    text = base64.b64encode(body).decode() if b64 else body.decode()
    content: dict[str, Any] = {"mimeType": "application/json", "text": text}
    if b64:
        content["encoding"] = "base64"
    return {
        "startedDateTime": "2026-12-11T12:16:05.262Z",
        "request": {"url": url, "headers": [{"name": "accept", "value": "*/*"}], "cookies": []},
        "response": {"status": status, "headers": [], "cookies": [], "content": content},
    }


def _har(*entries: dict[str, Any]) -> dict[str, Any]:
    return {"log": {"entries": list(entries)}}


def test_har_keeps_only_build_comments_and_decodes_both_encodings() -> None:
    body = FIXTURE.read_bytes()
    top = comments_url(REF, flow=0, max_id=0)
    replies = replies_url(REF, 5, max_id=0)
    har = _har(
        _entry("https://weibo.com/ajax/statuses/show?id=1", b"{}"),
        _entry(top, body, b64=True),
        _entry("https://weibo.com.example.org/ajax/statuses/buildComments?id=1", body),
        _entry("https://s.weibo.com/ajax/statuses/buildComments?id=1", body),
        _entry(replies, body),
        _entry(top, b"", status=0),
    )
    got = har_items(har, "weibo/x.har")
    assert [i.url for i in got.items] == [top, replies]
    assert [i.kind for i in got.items] == ["comments", "replies"]
    assert got.skipped == 1
    assert got.items[0].body == body == got.items[1].body
    assert got.items[1].raw_path == "weibo/x.har#entry4"
    assert len(parse_page(got.items[0]).comments) == 2


@pytest.mark.parametrize(
    ("side", "field", "value"),
    [
        ("request", "headers", [{"name": "Cookie", "value": "SUB=x"}]),
        ("response", "headers", [{"name": "set-cookie", "value": "SUB=x"}]),
        ("request", "cookies", [{"name": "SUB", "value": "x"}]),
        ("response", "cookies", [{"name": "SUB", "value": "x"}]),
    ],
)
def test_har_with_a_cookie_is_refused(side: str, field: str, value: object) -> None:
    clean = _entry("https://weibo.com/ajax/log/rum", b"{}")
    dirty = _entry("https://weibo.com/ajax/log/rum", b"{}")
    dirty[side][field] = value
    with pytest.raises(UnsanitizedHar):
        har_items(_har(clean, dirty), "weibo/x.har")
